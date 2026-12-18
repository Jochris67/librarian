# Observer pattern: the service (subject) publishes events, observers react without the service knowing what they do
from abc import ABC, abstractmethod
from pathlib import Path

from repository.dto import BookReturnedEvent, BorrowOverdueEvent, BookBestSellerEvent


class Observer(ABC):
    @abstractmethod
    def update(self, event: BookReturnedEvent) -> None: ...


class Subject:
    def __init__(self):
        self.__OBSERVERS: list[Observer] = []

    def subscribe(self, observer: Observer) -> None:
        self.__OBSERVERS.append(observer)

    def notify(self, event) -> None:
        for observer in self.__OBSERVERS:
            observer.update(event)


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
        (self.__EMAIL_DATA_DIR / f"email_{name}_book_available.txt").write_text(
            f"[{date}] Hi {name}, your reservation for {book_title} is available, please pick it up at the library.",
            encoding="utf-8"
        )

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
            encoding="utf-8"
        )


class AdminBestSellerObserver(Observer):
    def __init__(self, admin_data_dir_path: Path):
        self.__ADMIN_DATA_DIR = admin_data_dir_path
        self.__ADMIN_DATA_DIR.mkdir(parents=True, exist_ok=True)

    def update(self, event:BookBestSellerEvent):
        if not isinstance(event, BookBestSellerEvent): return
        if event.book is None: return
        title = event.book.title
        (self.__ADMIN_DATA_DIR / f"admin_{title}_best_seller.txt").write_text(
            f"[{event.event_date}] Book {title} is a best seller, it is reserved by {event.reserved_count} visitors at the same time.",
            encoding="utf-8"
        )