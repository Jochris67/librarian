# the real repository that uses connection to a simple local mySQL database
import re
from datetime import date
from pathlib import Path
import mysql.connector as sql

from repository.dto import BookDTO, VisitorDTO, LinkDTO, LoanDTO, ReservationDTO
from repository import db_config as cfg
from repository.library_repository import LIB_REPOSITORY_LAYER


DDL_PATH = Path(__file__).resolve().parent / "library_db_DDL.sql"


class MYSQL_REPOSITORY(LIB_REPOSITORY_LAYER):
    # use_existing_db=False (dbInit=True): drop + recreate + seed. 
    # use_existing_db=True (dbInit=False): keep old data.
    # only (re)create when the database does not exist yet.
    def __init__(self, use_existing_db: bool):
        self.__CONN = sql.connect(
            host=cfg.DB_HOST, port=cfg.DB_PORT, user=cfg.DB_USER, password=cfg.DB_PASSWORD, autocommit=True
        )

        if not use_existing_db or not self.__db_exists(): self.__create_db()
        
        self.__CONN.database = cfg.DB_NAME


    def __run(self, query: str, params: tuple = ()) -> list[tuple]:
        cur = self.__CONN.cursor()
        try:
            cur.execute(query, params)
            return cur.fetchall() if cur.with_rows else []
        finally:
            cur.close()


    def __db_exists(self) -> bool:
        return bool(self.__run("SHOW DATABASES LIKE %s", (cfg.DB_NAME,)))


    def __create_db(self):
        script = re.sub(r"--[^\n]*", "", DDL_PATH.read_text(encoding="utf-8"))  # drop full-line and trailing comments
        for statement in script.split(";"):
            if statement.strip():
                self.__run(statement)


    def get_books(self):
        return [BookDTO(*r) for r in self.__run("SELECT book_id, title, author FROM books ORDER BY book_id")]


    def get_visitors(self):
        return [VisitorDTO(*r) for r in self.__run("SELECT visitor_id, name FROM visitor ORDER BY visitor_id")]


    def get_current_date(self) -> date:
        return self.__run("SELECT sim_date FROM simulation_clock WHERE clock_id = 1")[0][0]


    def set_current_date(self, new_date: date):
        self.__run("UPDATE simulation_clock SET sim_date = %s WHERE clock_id = 1", (new_date,))


    def get_borrowed_books(self):
        return [LoanDTO(*r) for r in self.__run(
            "SELECT book_id, visitor_id, borrow_date, due_date FROM currently_borrowed_books")]


    def add_a_borrowed_book(self, book_id, visitor_id, borrow_date, due_date):
        self.__run("INSERT INTO currently_borrowed_books (book_id, visitor_id, borrow_date, due_date) "
                   "VALUES (%s, %s, %s, %s)", (book_id, visitor_id, borrow_date, due_date))


    def remove_a_borrowed_book(self, book_id):
        self.__run("DELETE FROM currently_borrowed_books WHERE book_id = %s", (book_id,))


    def get_reservations(self):
        return [ReservationDTO(*r) for r in self.__run(
            "SELECT book_id, visitor_id, hold_start_date FROM book_reservations_queue ORDER BY reservations_order")]


    def add_reservation(self, book_id, visitor_id):
        self.__run("INSERT INTO book_reservations_queue (book_id, visitor_id) VALUES (%s, %s)", (book_id, visitor_id))


    def set_reservation_hold(self, book_id, visitor_id, hold_start):
        self.__run("UPDATE book_reservations_queue SET hold_start_date = %s WHERE book_id = %s AND visitor_id = %s",
                   (hold_start, book_id, visitor_id))


    def remove_reservation(self, book_id, visitor_id):
        self.__run("DELETE FROM book_reservations_queue WHERE book_id = %s AND visitor_id = %s", (book_id, visitor_id))


    def get_returned_books(self):
        return [LinkDTO(*r) for r in self.__run("SELECT book_id, visitor_id FROM returned_books_log")]


    def add_a_returned_book(self, loan, return_date):
        self.__run("INSERT INTO returned_books_log (book_id, visitor_id, borrow_date, due_date, return_date) "
                   "VALUES (%s, %s, %s, %s, %s)",
                   (loan.book_id, loan.visitor_id, loan.borrow_date, loan.due_date, return_date))