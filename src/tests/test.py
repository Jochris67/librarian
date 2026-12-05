from datetime import timedelta
from pathlib import Path

import pytest

from repository.dto import LinkDTO
from repository.mockup_repo import MOCKUP_REPOSITORY
from services.library_services import LIB_SERVICE_LAYER

# ID data yang sudah tersedia di MOCKUP_REPOSITORY
BOOK = 1
NEIL = 1
JOSHUA = 2
STEPHEN = 3
BORROW_PERIOD = 7
RESERVE_PERIOD = 2
BEST_SELLER_THRESHOLD = 1


@pytest.fixture
def repo() -> MOCKUP_REPOSITORY:
    return MOCKUP_REPOSITORY()


@pytest.fixture
def service(repo: MOCKUP_REPOSITORY, tmp_path: Path) -> LIB_SERVICE_LAYER:
    return LIB_SERVICE_LAYER(
        repository=repo,
        email_data_dir_path=tmp_path,
        admin_data_dir_path=tmp_path / "admin",
        borrow_period=BORROW_PERIOD,
        reserve_period=RESERVE_PERIOD,
        best_seller_threshold=BEST_SELLER_THRESHOLD,
    )


def test_user_reserve_a_book(service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY) -> None:
    service.borrow_a_book(BOOK, NEIL)  # Buku sedang dipinjam Neil.
    service.reserve_a_book(BOOK, JOSHUA)  # Joshua membuat reservasi.

    reservations = repo.get_all_reservations()
    assert [(r.book_id, r.visitor_id) for r in reservations] == [(BOOK, JOSHUA)]


def test_user_borrow_a_book(service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY) -> None:
    today = service.get_current_date()
    service.borrow_a_book(BOOK, NEIL)

    loan = repo.get_borrowed_book(BOOK)
    assert loan is not None
    assert loan.book_id == BOOK
    assert loan.visitor_id == NEIL
    assert loan.borrow_date == today
    assert loan.due_date == today + timedelta(days=BORROW_PERIOD)


def test_user_return_a_book(
    service: LIB_SERVICE_LAYER, repo: MOCKUP_REPOSITORY, tmp_path: Path
) -> None:
    service.borrow_a_book(BOOK, NEIL)
    service.reserve_a_book(BOOK, JOSHUA)
    service.return_a_book(BOOK)

    # Buku sudah tidak tercatat sebagai pinjaman dan masuk riwayat pengembalian.
    assert repo.get_borrowed_book(BOOK) is None
    assert repo.get_returned_book(BOOK) == LinkDTO(BOOK, NEIL)

    # Setelah dikembalikan, buku tersedia khusus untuk Joshua yang sudah reservasi.
    assert service.can_book(BOOK, JOSHUA)
    assert not service.can_book(BOOK, STEPHEN)

    # Joshua menerima notifikasi bahwa buku sudah tersedia.
    email = tmp_path / "email_Joshua Christoper_book_available.txt"
    assert email.exists()
