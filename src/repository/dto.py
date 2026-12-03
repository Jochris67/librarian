# Immutable DTOs returned by the repository/service layers
from dataclasses import dataclass


@dataclass(frozen=True)
class BookDTO:
    book_id: int
    title: str
    author: str


@dataclass(frozen=True)
class VisitorDTO:
    visitor_id: int
    name: str


# one (book, visitor) link: used for current loans, queued reservations and the returned-books log
@dataclass(frozen=True)
class LinkDTO:
    book_id: int
    visitor_id: int


@dataclass(frozen=True)
class ReportRowDTO:
    visitor_name: str
    lending: int
    booking: int
    returning: int


# event published by the service when a book is returned; reserved_by is the next visitor in the FIFO queue (if any)
@dataclass(frozen=True)
class BookReturnedEvent:
    book: BookDTO
    reserved_by: VisitorDTO | None
