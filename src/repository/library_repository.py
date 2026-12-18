# an interface for all repository functions, mysql and mockup implementation will use this interface
from abc import ABC, abstractmethod
from datetime import date

from repository.dto import BookDTO, VisitorDTO, LinkDTO, LoanDTO, ReservationDTO
from services.cli_arg_parser import ExecMode


class LIB_REPOSITORY_LAYER(ABC):
    @abstractmethod
    def get_all_books(self) -> list[BookDTO]: pass
    @abstractmethod
    def get_book(self, book_id: int) -> BookDTO | None: pass


    @abstractmethod
    def get_all_visitors(self) -> list[VisitorDTO]: pass
    @abstractmethod
    def get_visitor(self, visitor_id: int) -> VisitorDTO | None: pass


    @abstractmethod
    def get_current_date(self) -> date: pass
    @abstractmethod
    def set_current_date(self, new_date: date) -> None: pass


    @abstractmethod
    def get_all_borrowed_books(self) -> list[LoanDTO]: pass
    @abstractmethod
    def get_borrowed_book(self, book_id: int) -> LoanDTO | None: pass
    @abstractmethod
    def add_borrowed_book(self, book_id: int, visitor_id: int, borrow_date: date, due_date: date) -> None: pass
    @abstractmethod
    def remove_borrowed_book(self, book_id: int) -> None: pass


    @abstractmethod
    def get_all_reservations(self) -> list[ReservationDTO]: pass
    @abstractmethod
    def get_reservation(self, book_id: int, visitor_id: int) -> ReservationDTO | None: pass
    @abstractmethod
    def add_reservation(self, book_id: int, visitor_id: int) -> None: pass
    @abstractmethod
    def set_reservation_hold(self, book_id: int, visitor_id: int, hold_start: date) -> None: pass
    @abstractmethod
    def remove_reservation(self, book_id: int, visitor_id: int) -> None: pass


    @abstractmethod
    def get_all_returned_books(self) -> list[LinkDTO]: pass
    @abstractmethod
    def get_returned_book(self, book_id: int) -> LinkDTO | None: pass
    @abstractmethod
    def add_a_returned_book(self, loan: LoanDTO, return_date: date) -> None: pass


def create_repository(mode: ExecMode) -> LIB_REPOSITORY_LAYER:
    """Construct the selected repository at the application composition point."""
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