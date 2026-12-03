# LIB_REPOSITORY_LAYER is an interface, the instance will be either a real or mockup implementation
from datetime import timedelta
from pathlib import Path

from repository.dto import BookDTO, VisitorDTO, LinkDTO, ReportRowDTO, BookStatusDTO, BookReturnedEvent, ReservationDTO
from repository.library_repository import LIB_REPOSITORY_LAYER
from services.observer import Subject, EmailObserver


class LIB_ERROR(Exception):
    """A broken library rule, the message is meant to be shown to the user."""


class LIB_SERVICE_LAYER(Subject):
    def __init__(self,
        repository: LIB_REPOSITORY_LAYER,
        email_data_dir_path: Path,
        borrow_period: int,
        reserve_period: int
    ):
        super().__init__()
        self.__REPOSITORY: LIB_REPOSITORY_LAYER = repository
        self.__EMAIL_DATA_DIR: Path = email_data_dir_path
        self.__borrow_period: int = borrow_period    # in days
        self.__reserve_period: int = reserve_period  # in days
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

    def get_current_date(self):
        return self.__REPOSITORY.get_current_date()

    # every book with its borrower and its OWN reservation queue (the queue is stored in one table for all books)
    def get_book_statuses(self) -> list[BookStatusDTO]:
        names = {v.visitor_id: v.name for v in self.__REPOSITORY.get_visitors()}
        loans = {l.book_id: l for l in self.__REPOSITORY.get_borrowed_books()}
        statuses = []
        for b in self.__REPOSITORY.get_books():
            loan, queue = loans.get(b.book_id), self.__queue_of(b.book_id)
            hold = queue[0].hold_start if queue and not loan else None
            statuses.append(BookStatusDTO(
                b.book_id, b.title, b.author,
                names[loan.visitor_id] if loan else None,
                loan.due_date if loan else None,
                tuple(names[r.visitor_id] for r in queue),
                hold + timedelta(days=self.__reserve_period - 1) if hold else None))
        return statuses

    # ---- rules
    # a book can be borrowed when nobody holds it and nobody else is first out in its reservation queue
    def can_book(self, book_id: int, visitor_id: int) -> bool:
        if self.__loan_of(book_id):
            return False
        queue = self.__queue_of(book_id)
        return not queue or queue[0].visitor_id == visitor_id

    # available books can be directly borrowed, for borrow_period days
    def borrow_a_book(self, book_id: int, visitor_id: int) -> LinkDTO:
        self.get_book(book_id), self.get_visitor(visitor_id)
        if not self.can_book(book_id, visitor_id):
            self.__fail("Book is not available.")
        today = self.__REPOSITORY.get_current_date()
        self.__REPOSITORY.remove_reservation(book_id, visitor_id)  # no-op unless this visitor reserved it
        self.__REPOSITORY.add_a_borrowed_book(book_id, visitor_id, today, today + timedelta(days=self.__borrow_period))
        return LinkDTO(book_id, visitor_id)

    # books that are not available can be reserved (FIFO queue per book)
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

    # when a reserved book is returned, that same day the first out visitor gets the exclusive right to borrow it
    # (day 1 of the reserve period) and is emailed through the observer
    def return_a_book(self, book_id: int):
        book = self.get_book(book_id)
        loan = self.__loan_of(book_id) or self.__fail("Book is not being lent.")
        self.__REPOSITORY.add_a_returned_book(loan, self.__REPOSITORY.get_current_date())  # log first: it copies the loan
        self.__REPOSITORY.remove_a_borrowed_book(book_id)
        queue = self.__queue_of(book_id)
        if queue:
            self.__open_hold(book, queue[0])
        else:
            self.notify(BookReturnedEvent(book, None))
        return loan

    # simulate time: day by day, so exclusive holds expire (and pass to the next visitor) on the right day
    # a hold that is not used within reserve_period days is deleted; the next first out visitor gets the next hold,
    # when nobody is left in the queue the book is free to be borrowed by anyone
    def advance_days(self, days: int = 1) -> None:
        if days < 1:
            self.__fail("Days must be a positive number.")
        for _ in range(days):
            today = self.__REPOSITORY.get_current_date() + timedelta(days=1)
            self.__REPOSITORY.set_current_date(today)
            borrowed = {l.book_id for l in self.__REPOSITORY.get_borrowed_books()}
            for book in self.__REPOSITORY.get_books():
                queue = self.__queue_of(book.book_id)
                if book.book_id in borrowed or not queue or queue[0].hold_start is None:
                    continue
                if today >= queue[0].hold_start + timedelta(days=self.__reserve_period):
                    self.__REPOSITORY.remove_reservation(book.book_id, queue[0].visitor_id)
                    if len(queue) > 1:
                        self.__open_hold(book, queue[1])

    def report(self) -> list[ReportRowDTO]:
        loans = self.__REPOSITORY.get_borrowed_books()
        reservations = self.__REPOSITORY.get_reservations()
        returns = self.__REPOSITORY.get_returned_books()

        count = lambda links, v: sum(1 for l in links if l.visitor_id == v.visitor_id)

        return [ReportRowDTO(v.name, count(loans, v), count(reservations, v), count(returns, v))
                for v in self.__REPOSITORY.get_visitors()]

    # ---- helpers
    def __open_hold(self, book: BookDTO, reservation: ReservationDTO) -> None:
        self.__REPOSITORY.set_reservation_hold(book.book_id, reservation.visitor_id, self.__REPOSITORY.get_current_date())
        self.notify(BookReturnedEvent(book, self.get_visitor(reservation.visitor_id)))

    def __loan_of(self, book_id: int):
        return next((l for l in self.__REPOSITORY.get_borrowed_books() if l.book_id == book_id), None)

    def __queue_of(self, book_id: int) -> list[ReservationDTO]:
        return [r for r in self.__REPOSITORY.get_reservations() if r.book_id == book_id]

    @staticmethod
    def __fail(message: str):
        raise LIB_ERROR(message)
