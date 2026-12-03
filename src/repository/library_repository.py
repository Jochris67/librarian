# an interface for all repository functions, mysql and mockup implementation will use this interface
# the repository only stores/reads data (CRUD), all library rules live in the service layer
from abc import ABC, abstractmethod
from repository.dto import BookDTO, VisitorDTO, LinkDTO


class LIB_REPOSITORY_LAYER(ABC):
    @abstractmethod
    def get_books(self) -> list[BookDTO]: ...
    @abstractmethod
    def get_visitors(self) -> list[VisitorDTO]: ...

    @abstractmethod
    def get_loans(self) -> list[LinkDTO]: ...
    @abstractmethod
    def add_loan(self, book_id: int, visitor_id: int) -> None: ...
    @abstractmethod
    def remove_loan(self, book_id: int) -> None: ...

    @abstractmethod
    def get_reservations(self) -> list[LinkDTO]: ...  # FIFO order
    @abstractmethod
    def add_reservation(self, book_id: int, visitor_id: int) -> None: ...
    @abstractmethod
    def remove_reservation(self, book_id: int, visitor_id: int) -> None: ...

    @abstractmethod
    def get_returns(self) -> list[LinkDTO]: ...
    @abstractmethod
    def add_return(self, book_id: int, visitor_id: int) -> None: ...
