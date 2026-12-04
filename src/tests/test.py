# run from the project root with: pytest (uses MOCKUP_REPOSITORY only, never a real database)
from datetime import timedelta
from pathlib import Path

import pytest

from repository.dto import LinkDTO, LoanDTO

from repository.mockup_repo import MOCKUP_REPOSITORY
from services.library_services import LIB_SERVICE_LAYER, LIB_ERROR

# predefined data: books 1..5, visitors 1=Neil Yapson 2=Joshua Christoper 3=Stephen Matthews
BOOK, NEIL, JOSHUA, STEPHEN = 1, 1, 2, 3
BORROW_PERIOD, RESERVE_PERIOD = 7, 2


@pytest.fixture
def repo() -> MOCKUP_REPOSITORY:
    return MOCKUP_REPOSITORY()


@pytest.fixture
def service(repo: MOCKUP_REPOSITORY, tmp_path: Path) -> LIB_SERVICE_LAYER:
    return LIB_SERVICE_LAYER(repository=repo, email_data_dir_path=tmp_path,
                             borrow_period=BORROW_PERIOD, reserve_period=RESERVE_PERIOD)


def test_user_reserve_a_book(service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY) -> None:
    service.borrow_a_book(BOOK, NEIL)  # book is now lent out
    assert not service.can_book(BOOK, JOSHUA)
    service.reserve_a_book(BOOK, JOSHUA)  # so Joshua reserves it
    assert [(r.book_id, r.visitor_id) for r in repo.get_all_reservations()] == [(BOOK, JOSHUA)]
    # same visitor cannot queue twice
    with pytest.raises(LIB_ERROR): service.reserve_a_book(BOOK, JOSHUA)


# the spec sheet names this test test_user_book_a_book (rubric 8b), "book" = "borrow" here
def test_user_book_a_book(service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY) -> None:
    today = service.get_current_date()
    service.borrow_a_book(BOOK, NEIL)
    loan, = repo.get_all_borrowed_books()
    assert (loan.book_id, loan.visitor_id, loan.borrow_date, loan.due_date) == (BOOK, NEIL, today, today + timedelta(days=BORROW_PERIOD))
    # one copy only
    with pytest.raises(LIB_ERROR): service.borrow_a_book(BOOK, JOSHUA)


def test_user_return_a_book(
    service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY, tmp_path: Path
) -> None:
    service.borrow_a_book(BOOK, NEIL)
    service.reserve_a_book(BOOK, JOSHUA)
    service.return_a_book(BOOK)
    assert repo.get_all_borrowed_books() == []
    assert len(repo.get_all_returned_books()) == 1
    # observer: the first visitor in the queue is "emailed"
    email = tmp_path / "email_Joshua Christoper_email.txt"
    assert email.read_text() == ("Hi Joshua Christoper, your books_reserved Rainbow Truppe is available, "
                                 "please pick it up at your library.")
    # the book is held for Joshua: others cannot lend it, Joshua can
    assert not service.can_book(BOOK, STEPHEN)
    service.borrow_a_book(BOOK, JOSHUA)
    assert repo.get_all_reservations() == []


def test_unused_hold_passes_to_next_visitor_then_to_anyone(
    service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY, tmp_path: Path
) -> None:
    service.borrow_a_book(BOOK, NEIL)
    service.reserve_a_book(BOOK, JOSHUA)
    service.reserve_a_book(BOOK, STEPHEN)  # queue is per book: Joshua first, Stephen second
    service.return_a_book(BOOK)            # day 1 of Joshua's hold
    service.advance_days(1)                # day 2, still Joshua only
    assert service.can_book(BOOK, JOSHUA) and not service.can_book(BOOK, STEPHEN)
    service.advance_days(1)                # reserve period over: Joshua's reservation is deleted, Stephen is next
    assert not service.can_book(BOOK, JOSHUA) and service.can_book(BOOK, STEPHEN)
    assert (tmp_path / "email_Stephen Matthews_email.txt").exists()
    service.advance_days(RESERVE_PERIOD)   # Stephen did not borrow either: nobody left, free for anyone
    assert repo.get_all_reservations() == [] and service.can_book(BOOK, NEIL)
    with pytest.raises(LIB_ERROR): service.advance_days(0)


def test_repository_single_record_lookups(repo: MOCKUP_REPOSITORY) -> None:
    # Individual lookups return the matching DTO, or None when no record exists.
    assert repo.get_book(BOOK) is not None
    assert repo.get_book(999) is None
    assert repo.get_visitor(NEIL) is not None
    assert repo.get_visitor(999) is None
    assert repo.get_borrowed_book(BOOK) is None
    assert repo.get_reservation(BOOK, JOSHUA) is None
    assert repo.get_returned_book(BOOK) is None

    today = repo.get_current_date()
    due_date = today + timedelta(days=BORROW_PERIOD)
    loan = LoanDTO(BOOK, NEIL, today, due_date)
    repo.add_borrowed_book(BOOK, NEIL, today, due_date)
    assert repo.get_borrowed_book(BOOK) == loan

    repo.add_reservation(BOOK, JOSHUA)
    reservation = repo.get_reservation(BOOK, JOSHUA)
    assert reservation is not None
    assert (reservation.book_id, reservation.visitor_id) == (BOOK, JOSHUA)

    repo.add_a_returned_book(loan, today)
    assert repo.get_returned_book(BOOK) == LinkDTO(BOOK, NEIL)

    # When a book has multiple return records, the single-record lookup returns the latest one.
    later_loan = LoanDTO(BOOK, JOSHUA, today, due_date)
    repo.add_a_returned_book(later_loan, today)
    assert repo.get_returned_book(BOOK) == LinkDTO(BOOK, JOSHUA)