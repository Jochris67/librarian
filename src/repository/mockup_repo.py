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
        self.__BOOKS = [BookDTO(book_id, title, author) for book_id, (title, author) in enumerate(BOOKS, start=1)]
        self.__VISITORS = [VisitorDTO(visitor_id, visitor_name) for visitor_id, visitor_name in enumerate(VISITORS, start=1)]
        self.__TODAY: date = date.today()
        self.__LOANS: list[LoanDTO] = []
        self.__RESERVATIONS: list[ReservationDTO] = []
        self.__RETURNS: list[LinkDTO] = []


    def get_all_books(self) -> list[BookDTO]:
        return list(self.__BOOKS)

    def get_book(self, book_id: int) -> BookDTO | None:
        return next((book for book in self.__BOOKS if book.book_id == book_id), None)

    def get_all_visitors(self) -> list[VisitorDTO]:
        return list(self.__VISITORS)

    def get_visitor(self, visitor_id: int) -> VisitorDTO | None:
        return next((visitor for visitor in self.__VISITORS if visitor.visitor_id == visitor_id), None)


    def get_current_date(self) -> date:
        return self.__TODAY

    def set_current_date(self, new_date: date) -> None:
        self.__TODAY = new_date


    def get_all_borrowed_books(self) -> list[LoanDTO]:
        return list(self.__LOANS)

    def get_borrowed_book(self, book_id: int) -> LoanDTO | None:
        return next((loan for loan in self.__LOANS if loan.book_id == book_id), None)

    def add_borrowed_book(
        self, book_id: int, visitor_id: int, borrow_date: date, due_date: date
    ) -> None:
        self.__LOANS.append(LoanDTO(book_id, visitor_id, borrow_date, due_date))

    def remove_borrowed_book(self, book_id: int) -> None:
        self.__LOANS = [loan for loan in self.__LOANS if loan.book_id != book_id]


    def get_all_reservations(self) -> list[ReservationDTO]:
        return list(self.__RESERVATIONS)

    def get_reservation(self, book_id: int, visitor_id: int) -> ReservationDTO | None:
        return next(
            (
                reservation
                for reservation in self.__RESERVATIONS
                if (reservation.book_id, reservation.visitor_id) == (book_id, visitor_id)
            ),
            None,
        )

    def add_reservation(self, book_id: int, visitor_id: int) -> None:
        self.__RESERVATIONS.append(ReservationDTO(book_id, visitor_id, None))

    def set_reservation_hold(self, book_id: int, visitor_id: int, hold_start: date) -> None:
        self.__RESERVATIONS = [
            replace(reservation, hold_start=hold_start)
            if (reservation.book_id, reservation.visitor_id) == (book_id, visitor_id)
            else reservation
            for reservation in self.__RESERVATIONS
        ]

    def remove_reservation(self, book_id: int, visitor_id: int) -> None:
        self.__RESERVATIONS = [
            reservation
            for reservation in self.__RESERVATIONS
            if (reservation.book_id, reservation.visitor_id) != (book_id, visitor_id)
        ]

    # ---- append-only return log
    def get_all_returned_books(self) -> list[LinkDTO]:
        return list(self.__RETURNS)

    def get_returned_book(self, book_id: int) -> LinkDTO | None:
        return next(
            (record for record in reversed(self.__RETURNS) if record.book_id == book_id),
            None,
        )

    def add_a_returned_book(self, loan: LoanDTO, return_date: date) -> None:
        self.__RETURNS.append(LinkDTO(loan.book_id, loan.visitor_id))