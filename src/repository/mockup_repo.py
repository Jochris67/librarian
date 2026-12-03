# exact replacement of the real repo, uses dictionaries/lists/local python objects instead of touching mySQL databases
from dataclasses import replace
from datetime import date

from repository.dto import BookDTO, VisitorDTO, LinkDTO, LoanDTO, ReservationDTO
from repository.library_repository import LIB_REPOSITORY_LAYER

# predefined data
BOOKS = [
    ("Rainbow Truppe", "Andrea Hirata"),
    ("Clean Code", "Robert C. Martin"),
    ("Design Patterns", "Erich Gamma et al."),
    ("The Pragmatic Programmer", "Hunt & Thomas"),
    ("Refactoring", "Martin Fowler"),
]
VISITORS = ["Neil Yapson", "Joshua Christoper", "Stephen Matthews"]


class MOCKUP_REPOSITORY(LIB_REPOSITORY_LAYER):
    def __init__(self):
        self.__BOOKS = [BookDTO(i, t, a) for i, (t, a) in enumerate(BOOKS, start=1)]
        self.__VISITORS = [VisitorDTO(i, n) for i, n in enumerate(VISITORS, start=1)]
        self.__TODAY: date = date.today()
        self.__LOANS: list[LoanDTO] = []
        self.__RESERVATIONS: list[ReservationDTO] = []
        self.__RETURNS: list[LinkDTO] = []

    def get_books(self): return list(self.__BOOKS)
    def get_visitors(self): return list(self.__VISITORS)

    def get_current_date(self): return self.__TODAY
    def set_current_date(self, new_date): self.__TODAY = new_date

    def get_borrowed_books(self): return list(self.__LOANS)
    def add_a_borrowed_book(self, book_id, visitor_id, borrow_date, due_date):
        self.__LOANS.append(LoanDTO(book_id, visitor_id, borrow_date, due_date))
    def remove_a_borrowed_book(self, book_id): self.__LOANS = [l for l in self.__LOANS if l.book_id != book_id]

    def get_reservations(self): return list(self.__RESERVATIONS)
    def add_reservation(self, book_id, visitor_id):
        self.__RESERVATIONS.append(ReservationDTO(book_id, visitor_id, None))
    def set_reservation_hold(self, book_id, visitor_id, hold_start):
        self.__RESERVATIONS = [replace(r, hold_start=hold_start) if (r.book_id, r.visitor_id) == (book_id, visitor_id) else r
                               for r in self.__RESERVATIONS]
    def remove_reservation(self, book_id, visitor_id):
        self.__RESERVATIONS = [r for r in self.__RESERVATIONS if (r.book_id, r.visitor_id) != (book_id, visitor_id)]

    def get_returned_books(self): return list(self.__RETURNS)
    def add_a_returned_book(self, loan, return_date): self.__RETURNS.append(LinkDTO(loan.book_id, loan.visitor_id))
