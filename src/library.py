from pathlib import Path

from repository.library_repository import create_repository
from services.cli_arg_parser import parse_cli_arguments
from services.library_services import LIB_SERVICE_LAYER
from ui.library_ui import LIB_UI_LAYER

# set default borrow period in days for service layer
DEFAULT_BORROW_PERIOD = 7
# set default reserve period in days for service layer
# note this should be the days a reserving visitor have exclusive access to borrow their reserved book
# so starting from the day the book is returned, thats day 1 of this reserve period, after these days the book is set to be free to be borrowed by anyone
DEFAULT_RESERVE_PERIOD = 2

# resolved by relative path from this program's path
BASE_DIR = Path(__file__).resolve().parent.parent # outside of src
EMAIL_DATA_DIRECTORY_PATH = BASE_DIR / "email_data"
ADMIN_DATA_DIRECTORY_PATH = BASE_DIR / "admin_data" # NEW PATH FOR ADMIN DATA

if __name__ == "__main__":
    exec_mode = parse_cli_arguments()
    
    lib_repository = create_repository(exec_mode)

    lib_service = LIB_SERVICE_LAYER(
        repository=lib_repository,
        email_data_dir_path=EMAIL_DATA_DIRECTORY_PATH,
        admin_data_dir_path=ADMIN_DATA_DIRECTORY_PATH,
        borrow_period=DEFAULT_BORROW_PERIOD,
        reserve_period=DEFAULT_RESERVE_PERIOD
    )

    lib_ui = LIB_UI_LAYER(
        services=lib_service
    )

    lib_ui.render()