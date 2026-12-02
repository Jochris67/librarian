import sys

import repository
import services
import ui

from services.cli_arg_parser import ExecMode, parse_cli_arguments


if __name__ == "__main__":
    lib_repo = None
    match parse_cli_arguments():
        case ExecMode.INITIALIZE_CLEAN_DB:
            from repository.mysql_repo import MYSQL_REPOSITORY
            lib_repo = MYSQL_REPOSITORY(use_existing_db=False)
        case ExecMode.USE_EXISTING_DB:
            from repository.mockup_repo import MOCKUP_REPOSITORY
            lib_repo = MYSQL_REPOSITORY(use_existing_db=True)
        case ExecMode.USE_MOCKUP_DB:
            lib_repo = MOCKUP_REPOSITORY()