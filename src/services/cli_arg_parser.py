import argparse
from enum import Enum, auto


class ExecMode(Enum):
    INITIALIZE_CLEAN_DB = auto()
    USE_EXISTING_DB = auto()
    USE_MOCKUP_DB = auto()


def parse_cli_arguments() -> ExecMode:
    def parse_strict_bool(value: str) -> bool:
        if value == "True": return True
        if value == "False": return False
        raise argparse.ArgumentTypeError( f"Invalid value '{value}'. Must be strictly 'True' or 'False'.")

    parser = argparse.ArgumentParser(
        description="Library management application",
        allow_abbrev=False,  # Disables partial flag matching like --dbI or --use-mock
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Valid mutually exclusive execution modes:\n"
            "  python library.py --dbInit=True      Initialize a clean database\n"
            "  python library.py --dbInit=False     Connect to an existing database\n"
            "  python library.py --use-mockup-db    Run with in-memory Python mock objects\n"
        ),
    )

    # Enforce Exactly only 1 of the 2 flags are required in one command line argument
    group = parser.add_mutually_exclusive_group(required=True)

    group.add_argument(
        "--dbInit", # by standards -- is for complete flag names, - for abbreviations not supported
        type=parse_strict_bool,
        dest="dbInit",
        metavar="{True,False}",
        help="True to initialize a clean database, False to use an existing database.",
    )

    group.add_argument(
        "--use-mockup-db",
        action="store_true",
        dest="use_mockup_db",
        help="Use mock database setup with Python objects.",
    )

    args = parser.parse_args()

    if args.dbInit is True and args.use_mockup_db is False:  return ExecMode.INITIALIZE_CLEAN_DB
    if args.dbInit is False and args.use_mockup_db is False: return ExecMode.USE_EXISTING_DB
    if args.dbInit is None and args.use_mockup_db is True:   return ExecMode.USE_MOCKUP_DB

    # Explicit Failure
    raise RuntimeError(f"Invalid arguments: dbInit={args.dbInit}, use_mockup_db={args.use_mockup_db}")