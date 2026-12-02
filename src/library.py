from pathlib import Path

from services.cli_arg_parser import ExecMode, parse_cli_arguments
from services.library_services import LIB_SERVICE_LAYER
from ui.library_ui import LIB_UI_LAYER

# resolved by relative path from this program's path
BASE_DIR = Path(__file__).resolve().parent
EMAIL_DATA_DIRECTORY_PATH = BASE_DIR / "data"

if __name__ == "__main__":
    lib_repo = None
    match parse_cli_arguments():
        case ExecMode.INITIALIZE_CLEAN_DB:
            from repository.mysql_repo import MYSQL_REPOSITORY
            lib_repo = MYSQL_REPOSITORY(use_existing_db=False)
        case ExecMode.USE_EXISTING_DB:
            from repository.mysql_repo import MYSQL_REPOSITORY
            lib_repo = MYSQL_REPOSITORY(use_existing_db=True)
        case ExecMode.USE_MOCKUP_DB:
            from repository.mockup_repo import MOCKUP_REPOSITORY
            lib_repo = MOCKUP_REPOSITORY()

    lib_service = LIB_SERVICE_LAYER(
        repository=lib_repo,
        email_data_dir_path=EMAIL_DATA_DIRECTORY_PATH
    )

    lib_ui = LIB_UI_LAYER(
        services=lib_service
    )

    lib_ui.render()