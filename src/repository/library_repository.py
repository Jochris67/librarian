# an interface for all repository functions, mysql and mockup implementation will use this interface
# the repository only stores/reads data (CRUD), all library rules live in the service layer
from abc import ABC, abstractmethod
from datetime import date

from repository.dto import BookDTO, VisitorDTO, LinkDTO, LoanDTO, ReservationDTO
from services.cli_arg_parser import ExecMode


class LIB_REPOSITORY_LAYER(ABC):
    @abstractmethod
    def get_books(self) -> list[BookDTO]: ...
    @abstractmethod
    def get_visitors(self) -> list[VisitorDTO]: ...

    # the simulated "today" of the app, kept here so it survives restarts with dbInit=False
    @abstractmethod
    def get_current_date(self) -> date: ...
    @abstractmethod
    def set_current_date(self, new_date: date) -> None: ...

    @abstractmethod
    def get_borrowed_books(self) -> list[LoanDTO]: ...
    @abstractmethod
    def add_a_borrowed_book(self, book_id: int, visitor_id: int, borrow_date: date, due_date: date) -> None: ...
    @abstractmethod
    def remove_a_borrowed_book(self, book_id: int) -> None: ...

    @abstractmethod
    def get_reservations(self) -> list[ReservationDTO]: ...  # FIFO order over ALL books, filter per book in the service
    @abstractmethod
    def add_reservation(self, book_id: int, visitor_id: int) -> None: ...
    @abstractmethod
    def set_reservation_hold(self, book_id: int, visitor_id: int, hold_start: date) -> None: ...
    @abstractmethod
    def remove_reservation(self, book_id: int, visitor_id: int) -> None: ...

    @abstractmethod
    def get_returned_books(self) -> list[LinkDTO]: ...
    @abstractmethod
    def add_a_returned_book(self, loan: LoanDTO, return_date: date) -> None: ...


# repository object factory to route the proper repos according to exec modes
def create_repository(mode: ExecMode) -> LIB_REPOSITORY_LAYER:
    match mode:
        case ExecMode.INITIALIZE_CLEAN_DB:
            from repository.mysql_repo import MYSQL_REPOSITORY
            return MYSQL_REPOSITORY(use_existing_db=False)
        case ExecMode.USE_EXISTING_DB:
            from repository.mysql_repo import MYSQL_REPOSITORY
            return MYSQL_REPOSITORY(use_existing_db=True)
        case ExecMode.USE_MOCKUP_DB:
            from repository.mockup_repo import MOCKUP_REPOSITORY
            return MOCKUP_REPOSITORY()
    raise ValueError(f"Unknown exec mode: {mode}")
