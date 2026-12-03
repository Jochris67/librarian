# The real repository uses a connection to a local MySQL database.
import re
from datetime import date
from pathlib import Path
from typing import Any

import mysql.connector as sql

from repository import db_config as cfg
from repository.dto import BookDTO, VisitorDTO, LinkDTO, LoanDTO, ReservationDTO
from repository.library_repository import LIB_REPOSITORY_LAYER


DDL_PATH = Path(__file__).resolve().parent / "library_db_DDL.sql"


class MYSQL_REPOSITORY(LIB_REPOSITORY_LAYER):
    # use_existing_db=False (dbInit=True): drop + recreate + seed. 
    # use_existing_db=True (dbInit=False): keep old data.
    # only (re)create when the database does not exist yet.
    def __init__(self, use_existing_db: bool) -> None:
            self.__CONN = sql.connect(
                host=cfg.DB_HOST,
                port=cfg.DB_PORT,
                user=cfg.DB_USER,
                password=cfg.DB_PASSWORD,
                autocommit=True,
            )
    
            if not use_existing_db or not self.__db_exists():
                self.__create_db()
    
            self.__CONN.database = cfg.DB_NAME


    def __run(self, query: str, params: tuple = ()) -> list[tuple]:
        cur = self.__CONN.cursor()
        try:
            cur.execute(query, params)
            return cur.fetchall() if cur.with_rows else []
        finally:
            cur.close()


    def __run_one(self, query: str, params: tuple = ()) -> list[tuple] | None:
            cur = self.__CONN.cursor()
            try:
                cur.execute(query, params)
                return cur.fetchone() if cur.with_rows else None
            finally:
                cur.close()


    def __db_exists(self) -> bool:
        return bool(self.__run("SHOW DATABASES LIKE %s", (cfg.DB_NAME,)))


    def __create_db(self) -> None:
        script = re.sub( # remove full-line and trailing SQL comments
            r"--[^\n]*", "", DDL_PATH.read_text(encoding="utf-8")
        ) 
        for statement in script.split(";"):
            if statement.strip():
                self.__run(statement)


    def get_all_books(self) -> list[BookDTO]:
        rows = self.__run(
            "SELECT book_id, title, author FROM books ORDER BY book_id"
        )
        return [BookDTO(*row) for row in rows]

    def get_book(self, book_id: int) -> BookDTO | None:
        row = self.__run_one(
            "SELECT book_id, title, author FROM books WHERE book_id = %s",
            (book_id,)
        )
        return BookDTO(*row) if row is not None else None


    def get_all_visitors(self) -> list[VisitorDTO]:
        rows = self.__run("SELECT visitor_id, name FROM visitor ORDER BY visitor_id")
        return [VisitorDTO(*row) for row in rows]

    def get_visitor(self, visitor_id: int) -> VisitorDTO | None:
        row = self.__run_one(
            "SELECT visitor_id, name FROM visitor WHERE visitor_id = %s",
            (visitor_id,)
        )
        return VisitorDTO(*row) if row is not None else None


    def get_current_date(self) -> date:
        row = self.__run_one(
            "SELECT sim_date FROM simulation_clock WHERE clock_id = 1"
        )
        if row is None:
            raise RuntimeError("The simulation clock is missing from the database.")
        return row[0]

    def set_current_date(self, new_date: date) -> None:
        self.__run(
            "UPDATE simulation_clock SET sim_date = %s WHERE clock_id = 1",
            (new_date,)
        )

    # ---- current loans
    def get_all_borrowed_books(self) -> list[LoanDTO]:
        rows = self.__run(
            "SELECT book_id, visitor_id, borrow_date, due_date "
            "FROM currently_borrowed_books ORDER BY borrow_log_id"
        )
        return [LoanDTO(*row) for row in rows]

    def get_borrowed_book(self, book_id: int) -> LoanDTO | None:
        row = self.__run_one(
            "SELECT book_id, visitor_id, borrow_date, due_date "
            "FROM currently_borrowed_books WHERE book_id = %s",
            (book_id,)
        )
        return LoanDTO(*row) if row is not None else None

    def add_borrowed_book(self, book_id: int, visitor_id: int, borrow_date: date, due_date: date) -> None:
        self.__run(
            "INSERT INTO currently_borrowed_books "
            "(book_id, visitor_id, borrow_date, due_date) VALUES (%s, %s, %s, %s)",
            (book_id, visitor_id, borrow_date, due_date)
        )

    def remove_borrowed_book(self, book_id: int) -> None:
        self.__run(
            "DELETE FROM currently_borrowed_books WHERE book_id = %s",
            (book_id,)
        )

    # ---- reservation queue
    def get_all_reservations(self) -> list[ReservationDTO]:
        rows = self.__run(
            "SELECT book_id, visitor_id, hold_start_date "
            "FROM book_reservations_queue ORDER BY reservations_order"
        )
        return [ReservationDTO(*row) for row in rows]

    def get_reservation(self, book_id: int, visitor_id: int) -> ReservationDTO | None:
        row = self.__run_one(
            "SELECT book_id, visitor_id, hold_start_date "
            "FROM book_reservations_queue WHERE book_id = %s AND visitor_id = %s",
            (book_id, visitor_id)
        )
        return ReservationDTO(*row) if row is not None else None

    def add_reservation(self, book_id: int, visitor_id: int) -> None:
        self.__run(
            "INSERT INTO book_reservations_queue (book_id, visitor_id) VALUES (%s, %s)",
            (book_id, visitor_id)
        )

    def set_reservation_hold(self, book_id: int, visitor_id: int, hold_start: date) -> None:
        self.__run(
            "UPDATE book_reservations_queue SET hold_start_date = %s "
            "WHERE book_id = %s AND visitor_id = %s",
            (hold_start, book_id, visitor_id)
        )

    def remove_reservation(self, book_id: int, visitor_id: int) -> None:
        self.__run(
            "DELETE FROM book_reservations_queue WHERE book_id = %s AND visitor_id = %s",
            (book_id, visitor_id)
        )

    # ---- append-only return log
    def get_all_returned_books(self) -> list[LinkDTO]:
        rows = self.__run(
            "SELECT book_id, visitor_id FROM returned_books_log ORDER BY return_log_id"
        )
        return [LinkDTO(*row) for row in rows]

    def get_returned_book(self, book_id: int) -> LinkDTO | None:
        # A book can appear more than once in this append-only log; return its latest record.
        row = self.__run_one(
            "SELECT book_id, visitor_id FROM returned_books_log "
            "WHERE book_id = %s ORDER BY return_log_id DESC LIMIT 1",
            (book_id,),
        )
        return LinkDTO(*row) if row is not None else None

    def add_a_returned_book(self, loan: LoanDTO, return_date: date) -> None:
        self.__run(
            "INSERT INTO returned_books_log "
            "(book_id, visitor_id, borrow_date, due_date, return_date) "
            "VALUES (%s, %s, %s, %s, %s)",
            (loan.book_id, loan.visitor_id, loan.borrow_date, loan.due_date, return_date),
        )
