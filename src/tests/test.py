# run from the project root with: pytest (uses MOCKUP_REPOSITORY only)
import pytest

from repository.mockup_repo import MOCKUP_REPOSITORY
from services.library_services import LIB_SERVICE_LAYER, LIB_ERROR

# predefined data: books 1..5, visitors 1=Snoopy 2=Charlie 3=WalYoyo
BOOK, SNOOPY, CHARLIE, WALYOYO = 1, 1, 2, 3


@pytest.fixture
def repo():
    return MOCKUP_REPOSITORY()


@pytest.fixture
def service(repo, tmp_path):
    return LIB_SERVICE_LAYER(repository=repo, email_data_dir_path=tmp_path)


def test_user_reserve_a_book(service, repo):
    service.book_a_book(BOOK, SNOOPY) # book is now lent out
    assert not service.can_book(BOOK, CHARLIE)
    service.reserve_a_book(BOOK, CHARLIE) # so Charlie reserves it
    assert [(r.book_id, r.visitor_id) for r in repo.get_reservations()] == [(BOOK, CHARLIE)]
     # same visitor cannot queue twice
    with pytest.raises(LIB_ERROR): service.reserve_a_book(BOOK, CHARLIE)


def test_user_book_a_book(service, repo):
    service.book_a_book(BOOK, SNOOPY)
    assert [(l.book_id, l.visitor_id) for l in repo.get_loans()] == [(BOOK, SNOOPY)]
    # one copy only
    with pytest.raises(LIB_ERROR): service.book_a_book(BOOK, CHARLIE)


def test_user_return_a_book(service, repo, tmp_path):
    service.book_a_book(BOOK, SNOOPY)
    service.reserve_a_book(BOOK, CHARLIE)
    service.return_a_book(BOOK)
    assert repo.get_loans() == []
    assert len(repo.get_returns()) == 1
    # observer: the first visitor in the queue is "emailed"
    email = tmp_path / "email_Charlie_email.txt"
    assert email.read_text() == ("Hi Charlie, your booking Rainbow Truppe is available, "
                                 "please pick it up at your library.")
    # the book is held for Charlie: others cannot lend it, Charlie can
    assert not service.can_book(BOOK, WALYOYO)
    service.book_a_book(BOOK, CHARLIE)
    assert repo.get_reservations() == []
