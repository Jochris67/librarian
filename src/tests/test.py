# run from the project root with: pytest (uses MOCKUP_REPOSITORY only, never a real database)
import pytest
from datetime import timedelta

from repository.mockup_repo import MOCKUP_REPOSITORY
from services.library_services import LIB_SERVICE_LAYER, LIB_ERROR

# predefined data: books 1..5, visitors 1=Neil Yapson 2=Joshua Christoper 3=Stephen Matthews
BOOK, NEIL, JOSHUA, STEPHEN = 1, 1, 2, 3
BORROW_PERIOD, RESERVE_PERIOD = 7, 2


@pytest.fixture
def repo():
    return MOCKUP_REPOSITORY()


@pytest.fixture
def service(repo, tmp_path):
    return LIB_SERVICE_LAYER(repository=repo, email_data_dir_path=tmp_path,
                             borrow_period=BORROW_PERIOD, reserve_period=RESERVE_PERIOD)


def test_user_reserve_a_book(service, repo):
    service.borrow_a_book(BOOK, NEIL)  # book is now lent out
    assert not service.can_book(BOOK, JOSHUA)
    service.reserve_a_book(BOOK, JOSHUA)  # so Joshua reserves it
    assert [(r.book_id, r.visitor_id) for r in repo.get_reservations()] == [(BOOK, JOSHUA)]
    # same visitor cannot queue twice
    with pytest.raises(LIB_ERROR): service.reserve_a_book(BOOK, JOSHUA)


# the spec sheet names this test test_user_book_a_book (rubric 8b), "book" = "borrow" here
def test_user_book_a_book(service, repo):
    today = service.get_current_date()
    service.borrow_a_book(BOOK, NEIL)
    loan, = repo.get_borrowed_books()
    assert (loan.book_id, loan.visitor_id, loan.borrow_date, loan.due_date) == (BOOK, NEIL, today, today + timedelta(days=BORROW_PERIOD))
    # one copy only
    with pytest.raises(LIB_ERROR): service.borrow_a_book(BOOK, JOSHUA)


def test_user_return_a_book(service, repo, tmp_path):
    service.borrow_a_book(BOOK, NEIL)
    service.reserve_a_book(BOOK, JOSHUA)
    service.return_a_book(BOOK)
    assert repo.get_borrowed_books() == []
    assert len(repo.get_returned_books()) == 1
    # observer: the first visitor in the queue is "emailed"
    email = tmp_path / "email_Joshua Christoper_email.txt"
    assert email.read_text() == ("Hi Joshua Christoper, your booking Rainbow Truppe is available, "
                                 "please pick it up at your library.")
    # the book is held for Joshua: others cannot lend it, Joshua can
    assert not service.can_book(BOOK, STEPHEN)
    service.borrow_a_book(BOOK, JOSHUA)
    assert repo.get_reservations() == []


def test_unused_hold_passes_to_next_visitor_then_to_anyone(service, repo, tmp_path):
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
    assert repo.get_reservations() == [] and service.can_book(BOOK, NEIL)
    with pytest.raises(LIB_ERROR): service.advance_days(0)
