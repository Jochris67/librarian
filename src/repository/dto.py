# Immutable DTOs returned by the repository/service layers
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class BookDTO:
    book_id: int
    title: str
    author: str


@dataclass(frozen=True)
class VisitorDTO:
    visitor_id: int
    name: str


# one (book, visitor) link: used for the returned-books log
@dataclass(frozen=True)
class LinkDTO:
    book_id: int
    visitor_id: int


# a book currently borrowed
@dataclass(frozen=True)
class LoanDTO:
    book_id: int
    visitor_id: int
    borrow_date: date
    due_date: date


# a visitor waiting in the FIFO queue of a book; hold_start is set (to a date) while this visitor has the exclusive right to borrow it
@dataclass(frozen=True)
class ReservationDTO:
    book_id: int
    visitor_id: int
    hold_start: date | None


# everything the UI needs to show about one book
@dataclass(frozen=True)
class BookStatusDTO:
    book_id: int
    title: str
    author: str
    borrower: str | None        # name of the current borrower
    due_date: date | None
    queue: tuple[str, ...]      # names of the reserving visitors, first out first
    hold_until: date | None     # last day the first in queue has exclusive access (book returned, waiting for pickup)


@dataclass(frozen=True)
class ReportRowDTO:
    visitor_name: str
    books_borrowed: int
    books_reserved: int
    books_returned: int


# Event published by the service when a book becomes available for the next visitor in its queue (or is simply returned)
class BookReturnedEvent:
    book: BookDTO
    reserved_by: VisitorDTO
    event_date: date # new field, email must contain the date the event is released

# NEW FEATURE Event published by the service when a visitor is overdue to return a book 
@dataclass(frozen=True)
class BorrowOverdueEvent:
    book: BookDTO
    borrower: VisitorDTO
    overdue_days: int
    event_date: date

# NEW FEATURE Event published by the service when 
@dataclass(frozen=True)
class BookBestSellerEvent:
    book: BookDTO