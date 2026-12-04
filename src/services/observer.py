# Observer pattern: the service (subject) publishes events, observers react without the service knowing what they do
from abc import ABC, abstractmethod
from pathlib import Path

from repository.dto import BookReturnedEvent, BorrowOverdueEvent, BookBestSellerEvent


class Subject:
    def __init__(self):
        self.__OBSERVERS: list[Observer] = []

    def attach(self, observer: Observer) -> None:
        self.__OBSERVERS.append(observer)

    def notify(self, event) -> None:
        for observer in self.__OBSERVERS:
            observer.update(event)


class Observer(ABC):
    @abstractmethod
    def update(self, event: BookReturnedEvent) -> None: ...


# the one free feature built on the observer: "email" (a text file) to the next visitor who reserved the returned book
class EmailBookReturnedObserver(Observer):
    def __init__(self, email_data_dir_path: Path):
        self.__EMAIL_DATA_DIR = email_data_dir_path
        self.__EMAIL_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def update(self, event: BookReturnedEvent) -> None:
        if not isinstance(event, BookReturnedEvent): return
        if event.reserved_by is None: return
        
        name = event.reserved_by.name
        book_title = event.book.title
        date = event.event_date
        (self.__EMAIL_DATA_DIR / f"email_{name}_book_returned.txt").write_text(
            f"[{date}] Hi {name}, your book {book_title} is available, please pick it up at the library.",
            encoding="utf-8")

# NEW FEATURE Event published by the service when a visitor is overdue,
class EmailBookOverdueObserver(Observer):
    def __init__(self, email_data_dir_path: Path):
        self.__EMAIL_DATA_DIR = email_data_dir_path
        self.__EMAIL_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def update(self, event: BorrowOverdueEvent) -> None:
        if not isinstance(event, BorrowOverdueEvent): return
        if event.borrower is None: return

        name = event.borrower.name
        book_title = event.book.title
        overdue_days = event.overdue_days
        date = event.event_date

        (self.__EMAIL_DATA_DIR / f"email_{name}_borrow_overdue.txt").write_text(
            f"[{date}] Hi {name}, your book {book_title} is overdue by {overdue_days} days, please return it to the library.",
            encoding="utf-8")


# NEW FEATURE Event published by the service for admin when a book is reserved by more than 5 visitors at one time 
class AdminBestSellerObserver(Observer):
    def __init__(self, admin_data_dir_path: Path):
        self.__ADMIN_DATA_DIR = admin_data_dir_path
        self.__ADMIN_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def update(self, event:BookBestSellerEvent):
        if not isinstance(event, BookBestSellerEvent): return
        if event.book is None: return
        