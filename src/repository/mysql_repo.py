# the real repository that uses connection to a simple local mySQL database
from pathlib import Path
import mysql.connector as sql

from repository.dto import BookDTO, VisitorDTO, LinkDTO
from repository import db_config as cfg
from repository.library_repository import LIB_REPOSITORY_LAYER
from repository.seed_data import BOOKS, VISITORS


DDL_PATH = Path(__file__).resolve().parent / "library_db_DDL.sql"


class MYSQL_REPOSITORY(LIB_REPOSITORY_LAYER):
    # use_existing_db=False (dbInit=True): drop + recreate + seed. True (dbInit=False): keep old data,
    # only (re)create when the database does not exist yet.
    def __init__(self, use_existing_db: bool):
        self.__CONN = sql.connect(host=cfg.DB_HOST, port=cfg.DB_PORT, user=cfg.DB_USER,
                                  password=cfg.DB_PASSWORD, autocommit=True)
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

    def __db_exists(self) -> bool:
        return bool(self.__run("SHOW DATABASES LIKE %s", (cfg.DB_NAME,)))

    def __create_db(self):
        lines = [l for l in DDL_PATH.read_text(encoding="utf-8").splitlines() if not l.strip().startswith("--")]
        for statement in "\n".join(lines).split(";"):
            if statement.strip():
                self.__run(statement)
        for title, author, description in BOOKS:
            self.__run("INSERT INTO books (title, author, description) VALUES (%s, %s, %s)", (title, author, description))
        for name in VISITORS:
            self.__run("INSERT INTO visitor (name) VALUES (%s)", (name,))

    def get_books(self):
        return [BookDTO(*r) for r in self.__run("SELECT book_id, title, author FROM books ORDER BY book_id")]

    def get_visitors(self):
        return [VisitorDTO(*r) for r in self.__run("SELECT visitor_id, name FROM visitor ORDER BY visitor_id")]

    def get_loans(self):
        return [LinkDTO(*r) for r in self.__run("SELECT book_id, visitor_id FROM currently_borrowed_books")]

    def add_loan(self, book_id, visitor_id):
        self.__run("INSERT INTO currently_borrowed_books (book_id, visitor_id, borrow_date, due_date) "
                   "VALUES (%s, %s, CURDATE(), DATE_ADD(CURDATE(), INTERVAL 14 DAY))", (book_id, visitor_id))

    def remove_loan(self, book_id):
        self.__run("DELETE FROM currently_borrowed_books WHERE book_id = %s", (book_id,))

    def get_reservations(self):
        return [LinkDTO(*r) for r in self.__run(
            "SELECT book_id, visitor_id FROM book_reservations_queue ORDER BY reservations_order")]

    def add_reservation(self, book_id, visitor_id):
        self.__run("INSERT INTO book_reservations_queue (book_id, visitor_id) VALUES (%s, %s)", (book_id, visitor_id))

    def remove_reservation(self, book_id, visitor_id):
        self.__run("DELETE FROM book_reservations_queue WHERE book_id = %s AND visitor_id = %s", (book_id, visitor_id))

    def get_returns(self):
        return [LinkDTO(*r) for r in self.__run("SELECT book_id, visitor_id FROM returned_books_log")]

    def add_return(self, book_id, visitor_id):
        self.__run("INSERT INTO returned_books_log (book_id, visitor_id, return_date) VALUES (%s, %s, CURDATE())",
                   (book_id, visitor_id))
