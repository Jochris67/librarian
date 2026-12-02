# exact replacement of the real repo, uses dictionaries/lists/local python objects instead of touching mySQL databases
from repository.dto import BookDTO, VisitorDTO, LinkDTO
from repository.library_repository import LIB_REPOSITORY_LAYER
from repository.seed_data import BOOKS, VISITORS


class MOCKUP_REPOSITORY(LIB_REPOSITORY_LAYER):
    def __init__(self):
        self.__BOOKS = [BookDTO(i, t, a) for i, (t, a, _) in enumerate(BOOKS, start=1)]
        self.__VISITORS = [VisitorDTO(i, n) for i, n in enumerate(VISITORS, start=1)]
        self.__LOANS: list[LinkDTO] = []
        self.__RESERVATIONS: list[LinkDTO] = []
        self.__RETURNS: list[LinkDTO] = []

    def get_books(self): return list(self.__BOOKS)
    def get_visitors(self): return list(self.__VISITORS)

    def get_loans(self): return list(self.__LOANS)
    def add_loan(self, book_id, visitor_id): self.__LOANS.append(LinkDTO(book_id, visitor_id))
    def remove_loan(self, book_id): self.__LOANS = [l for l in self.__LOANS if l.book_id != book_id]

    def get_reservations(self): return list(self.__RESERVATIONS)
    def add_reservation(self, book_id, visitor_id): self.__RESERVATIONS.append(LinkDTO(book_id, visitor_id))
    def remove_reservation(self, book_id, visitor_id):
        self.__RESERVATIONS = [r for r in self.__RESERVATIONS if r != LinkDTO(book_id, visitor_id)]

    def get_returns(self): return list(self.__RETURNS)
    def add_return(self, book_id, visitor_id): self.__RETURNS.append(LinkDTO(book_id, visitor_id))
