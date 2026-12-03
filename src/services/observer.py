# Observer pattern: the service (subject) publishes events, observers react without the service knowing what they do
from abc import ABC, abstractmethod
from pathlib import Path

from repository.dto import BookReturnedEvent


class Observer(ABC):
    @abstractmethod
    def update(self, event: BookReturnedEvent) -> None: ...


class Subject:
    def __init__(self):
        self.__OBSERVERS: list[Observer] = []

    def attach(self, observer: Observer) -> None:
        self.__OBSERVERS.append(observer)

    def notify(self, event: BookReturnedEvent) -> None:
        for observer in self.__OBSERVERS:
            observer.update(event)


# the one free feature built on the observer: "email" (a text file) to the next visitor who reserved the returned book
class EmailObserver(Observer):
    def __init__(self, email_data_dir_path: Path):
        self.__EMAIL_DATA_DIR = email_data_dir_path

    def update(self, event: BookReturnedEvent) -> None:
        if event.reserved_by is None:
            return
        self.__EMAIL_DATA_DIR.mkdir(parents=True, exist_ok=True)
        name = event.reserved_by.name
        (self.__EMAIL_DATA_DIR / f"email_{name}_email.txt").write_text(
            f"Hi {name}, your booking {event.book.title} is available, please pick it up at your library.",
            encoding="utf-8")
