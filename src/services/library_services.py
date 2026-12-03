# LIB_REPOSITORY_LAYER is an interface, the instance will be either a real or mockup implementation
from pathlib import Path

from repository.dto import BookDTO, VisitorDTO, LinkDTO, ReportRowDTO, BookReturnedEvent
from repository.library_repository import LIB_REPOSITORY_LAYER
from services.observer import Subject, EmailObserver


class LIB_ERROR(Exception):
    """A broken library rule, the message is meant to be shown to the user."""


class LIB_SERVICE_LAYER(Subject):
    def __init__(self, repository: LIB_REPOSITORY_LAYER, email_data_dir_path: Path):
        super().__init__()
        self.__REPOSITORY: LIB_REPOSITORY_LAYER = repository
        self.__EMAIL_DATA_DIR: Path = email_data_dir_path
        self.attach(EmailObserver(self.__EMAIL_DATA_DIR))

    # ---- lookups
    def get_books(self) -> list[BookDTO]:
        return self.__REPOSITORY.get_books()

    def get_book(self, book_id: int) -> BookDTO:
        return next((b for b in self.__REPOSITORY.get_books() if b.book_id == book_id), None) or self.__fail("Book not found.")

    def get_visitor(self, visitor_id: int) -> VisitorDTO:
        return next((v for v in self.__REPOSITORY.get_visitors() if v.visitor_id == visitor_id), None) or self.__fail("User not found.")

    def get_visitors(self) -> list[VisitorDTO]:
        return self.__REPOSITORY.get_visitors()

    # ---- rules
    # a book can be booked when nobody holds it and nobody else is first in its reservation queue
    def can_book(self, book_id: int, visitor_id: int) -> bool:
        if self.__loan_of(book_id):
            return False
        queue = self.__queue_of(book_id)
        return not queue or queue[0].visitor_id == visitor_id

    def book_a_book(self, book_id: int, visitor_id: int) -> LinkDTO:
        self.get_book(book_id), self.get_visitor(visitor_id)
        if not self.can_book(book_id, visitor_id):
            self.__fail("Book is not available.")
        self.__REPOSITORY.remove_reservation(book_id, visitor_id)  # no-op unless this visitor reserved it
        self.__REPOSITORY.add_loan(book_id, visitor_id)
        return LinkDTO(book_id, visitor_id)

    def reserve_a_book(self, book_id: int, visitor_id: int) -> LinkDTO:
        self.get_book(book_id), self.get_visitor(visitor_id)
        if self.can_book(book_id, visitor_id):
            self.__fail("Book is available, just lend it.")
        loan = self.__loan_of(book_id)
        if loan and loan.visitor_id == visitor_id:
            self.__fail("You are already lending this book.")
        if any(r.visitor_id == visitor_id for r in self.__queue_of(book_id)):
            self.__fail("You already reserved this book.")
        self.__REPOSITORY.add_reservation(book_id, visitor_id)
        return LinkDTO(book_id, visitor_id)

    def return_a_book(self, book_id: int) -> LinkDTO:
        book = self.get_book(book_id)
        loan = self.__loan_of(book_id) or self.__fail("Book is not being lent.")
        self.__REPOSITORY.remove_loan(book_id)
        self.__REPOSITORY.add_return(book_id, loan.visitor_id)
        queue = self.__queue_of(book_id)
        self.notify(BookReturnedEvent(book, self.get_visitor(queue[0].visitor_id) if queue else None))
        return loan

    def report(self) -> list[ReportRowDTO]:
        loans, reservations, returns = (self.__REPOSITORY.get_loans(), self.__REPOSITORY.get_reservations(),
                                        self.__REPOSITORY.get_returns())
        count = lambda links, v: sum(1 for l in links if l.visitor_id == v.visitor_id)
        return [ReportRowDTO(v.name, count(loans, v), count(reservations, v), count(returns, v))
                for v in self.__REPOSITORY.get_visitors()]

    # ---- helpers
    def __loan_of(self, book_id: int) -> LinkDTO | None:
        return next((l for l in self.__REPOSITORY.get_loans() if l.book_id == book_id), None)

    def __queue_of(self, book_id: int) -> list[LinkDTO]:
        return [r for r in self.__REPOSITORY.get_reservations() if r.book_id == book_id]

    @staticmethod
    def __fail(message: str):
        raise LIB_ERROR(message)