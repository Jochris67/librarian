from datetime import date, timedelta
from pathlib import Path
from typing import NoReturn

from repository.dto import *
from repository.library_repository import LIB_REPOSITORY_LAYER
from services.observer import (
    Subject, 
    EmailBookReturnedObserver, 
    EmailBookOverdueObserver, 
    AdminBestSellerObserver
)


class LIB_ERROR(Exception):
    """A broken library rule; the message is meant to be shown to the user."""


class LIB_SERVICE_LAYER():
    def __init__(
        self,
        repository: LIB_REPOSITORY_LAYER,
        email_data_dir_path: Path,
        admin_data_dir_path: Path,
        borrow_period: int,
        reserve_period: int,
        best_seller_threshold: int,
    ) -> None:
        super().__init__()
        self.__REPOSITORY: LIB_REPOSITORY_LAYER = repository
        self.__EMAIL_DATA_DIR: Path = email_data_dir_path
        self.__ADMIN_DATA_DIR: Path = admin_data_dir_path
        self.__BORROW_PERIOD: int = borrow_period  # in days
        self.__RESERVE_PERIOD: int = reserve_period  # in days
        self.__BEST_SELLER_THRESHOLD: int = best_seller_threshold

        self.__EMAIL_SUBJECT = Subject()
        self.__EMAIL_SUBJECT.subscribe(EmailBookReturnedObserver(self.__EMAIL_DATA_DIR))
        self.__EMAIL_SUBJECT.subscribe(EmailBookOverdueObserver(self.__EMAIL_DATA_DIR))

        self.__ADMIN_SUBJECT = Subject()
        self.__ADMIN_SUBJECT.subscribe(AdminBestSellerObserver(self.__ADMIN_DATA_DIR))

    # ---- lookups
    def get_all_books(self) -> list[BookDTO]:
        return self.__REPOSITORY.get_all_books()

    def get_book(self, book_id: int) -> BookDTO:
        book = self.__REPOSITORY.get_book(book_id)
        if book is None: self.__fail("Book not found.")
        return book

    def get_all_visitors(self) -> list[VisitorDTO]:
        return self.__REPOSITORY.get_all_visitors()

    def get_visitor(self, visitor_id: int) -> VisitorDTO:
        visitor = self.__REPOSITORY.get_visitor(visitor_id)
        if visitor is None: self.__fail("Visitor not found.")
        return visitor

    def get_current_date(self) -> date:
        return self.__REPOSITORY.get_current_date()

    # Every book with its borrower and its OWN reservation queue.
    # The repository stores one globally ordered queue; the service filters by book.
    def get_book_statuses(self) -> list[BookStatusDTO]:
        visitor_names: dict[int, str] = {
            visitor.visitor_id: visitor.name
            for visitor in self.__REPOSITORY.get_all_visitors()
        }
        loans_by_book: dict[int, LoanDTO] = {
            loan.book_id: loan
            for loan in self.__REPOSITORY.get_all_borrowed_books()
        }
        statuses: list[BookStatusDTO] = []

        for book in self.__REPOSITORY.get_all_books():
            loan = loans_by_book.get(book.book_id)
            queue = self.__queue_of(book.book_id)
            hold_start = queue[0].hold_start if (queue and (loan is None)) else None
            statuses.append(
                BookStatusDTO(
                    book_id=book.book_id,
                    title=book.title,
                    author=book.author,
                    borrower=visitor_names[loan.visitor_id] if loan else None,
                    due_date=loan.due_date if loan else None,
                    queue=tuple(visitor_names[item.visitor_id] for item in queue),
                    hold_until=hold_start + timedelta(days=self.__RESERVE_PERIOD - 1) if hold_start else None
                )
            )
        return statuses

    # ---- rules
    # A book can be borrowed when nobody holds it and nobody else is first in its queue.
    def can_book(self, book_id: int, visitor_id: int) -> bool:
        if self.__loan_of(book_id) is not None: return False

        queue = self.__queue_of(book_id)

        return (not queue) or (queue[0].visitor_id == visitor_id)

    # Available books can be directly borrowed for BORROW_PERIOD days.
    def borrow_a_book(self, book_id: int, visitor_id: int) -> LinkDTO:

        if not self.can_book(book_id, visitor_id): self.__fail("Book is not available.")

        today = self.__REPOSITORY.get_current_date()
        self.__REPOSITORY.remove_reservation(book_id, visitor_id)
        self.__REPOSITORY.add_borrowed_book(
            book_id,
            visitor_id,
            today,
            today + timedelta(days=self.__BORROW_PERIOD)
        )
        return LinkDTO(book_id, visitor_id)

    # Books that are not available can be reserved (FIFO queue per book).
    def reserve_a_book(self, book_id: int, visitor_id: int) -> LinkDTO:
        self.get_book(book_id)
        self.get_visitor(visitor_id)

        if self.can_book(book_id, visitor_id): self.__fail("Book is already available.")

        loan = self.__loan_of(book_id)
        if loan is not None and loan.visitor_id == visitor_id:
            self.__fail("You are already borrowing this book.")

        if self.__REPOSITORY.get_reservation(book_id, visitor_id) is not None:
            self.__fail("You already reserved this book.")

        self.__REPOSITORY.add_reservation(book_id, visitor_id)
        reserved_count = len(self.__queue_of(book_id))
        if reserved_count > self.__BEST_SELLER_THRESHOLD:
            self.__ADMIN_SUBJECT.notify(
                BookBestSellerEvent(
                    book=self.get_book(book_id), 
                    reserved_count=reserved_count, 
                    event_date=self.__REPOSITORY.get_current_date()
                )
            )
        return LinkDTO(book_id, visitor_id)

    # When a reserved book is returned, the first visitor in its queue gets
    # exclusive access on that same day (day 1 of the reserve period) and is emailed.
    def return_a_book(self, book_id: int) -> LoanDTO:
        book = self.get_book(book_id)
        loan = self.__loan_of(book_id)
        if loan is None:
            self.__fail("Book is not being lent.")

        self.__REPOSITORY.add_a_returned_book(loan, self.__REPOSITORY.get_current_date())
        self.__REPOSITORY.remove_borrowed_book(book_id)
        queue = self.__queue_of(book_id)

        # if someone has reservations for this book, hold the book for them.
        if queue: self.__open_hold(book, queue[0])

        return loan

    # Simulate time day by day so exclusive holds expire on the correct date.
    def advance_days(self, days: int = 1) -> None:
        if days < 1:
            self.__fail("Days must be a positive number.")

        loans = self.__REPOSITORY.get_all_borrowed_books()

        borrowed_book_ids = {loan.book_id for loan in loans}
        
        for _ in range(days):
            today = self.__REPOSITORY.get_current_date() + timedelta(days=1)
            self.__REPOSITORY.set_current_date(today)

            # check for overdue books
            for loan in loans:
                if today > loan.due_date:
                    self.__EMAIL_SUBJECT.notify(
                        BorrowOverdueEvent(
                            book=self.get_book(loan.book_id),
                            borrower=self.get_visitor(loan.visitor_id),
                            overdue_days=(today - loan.due_date).days,
                            event_date=today
                        )
                    )


            # check for reservations
            for book in self.__REPOSITORY.get_all_books():
                queue = self.__queue_of(book.book_id)
                if (book.book_id in borrowed_book_ids) or (not queue) or (queue[0].hold_start is None): continue

                if today >= queue[0].hold_start + timedelta(days=self.__RESERVE_PERIOD):
                    self.__REPOSITORY.remove_reservation(book.book_id, queue[0].visitor_id)

                    if len(queue) > 1: self.__open_hold(book, queue[1])

    def generate_report(self) -> list[ReportRowDTO]:
        loans = self.__REPOSITORY.get_all_borrowed_books()
        reservations = self.__REPOSITORY.get_all_reservations()
        returns = self.__REPOSITORY.get_all_returned_books()

        return [
            ReportRowDTO(
                visitor_name=visitor.name,
                books_borrowed=self.__count_activity(loans, visitor.visitor_id),
                books_reserved=self.__count_activity(reservations, visitor.visitor_id),
                books_returned=self.__count_activity(returns, visitor.visitor_id),
            )
            for visitor in self.__REPOSITORY.get_all_visitors()
        ]

    # ---- helpers
    def __open_hold(self, book: BookDTO, reservation: ReservationDTO) -> None:
        self.__REPOSITORY.set_reservation_hold(
            book.book_id,
            reservation.visitor_id,
            self.__REPOSITORY.get_current_date()
        )

        self.__EMAIL_SUBJECT.notify(
            BookReturnedEvent(
                book=book, 
                reserved_by=self.get_visitor(reservation.visitor_id),
                event_date=self.__REPOSITORY.get_current_date())
        )

    def __loan_of(self, book_id: int) -> LoanDTO | None:
        return self.__REPOSITORY.get_borrowed_book(book_id)

    def __queue_of(self, book_id: int) -> list[ReservationDTO]:
        return [
            reservation
            for reservation in self.__REPOSITORY.get_all_reservations()
            if reservation.book_id == book_id
        ]

    @staticmethod
    def __count_activity(
        records: list[LoanDTO] | list[ReservationDTO] | list[LinkDTO],
        visitor_id: int,
    ) -> int:
        return sum(1 for record in records if record.visitor_id == visitor_id)
    
    @staticmethod
    def __fail(message: str) -> NoReturn:
        raise LIB_ERROR(message)