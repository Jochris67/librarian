# local mySQL connection settings, override with environment variables if needed
import os

# DB_HOST = os.getenv("LIB_DB_HOST", "localhost")
# DB_PORT = int(os.getenv("LIB_DB_PORT", "3306"))
# DB_USER = os.getenv("LIB_DB_USER", "root")
# DB_PASSWORD = os.getenv("LIB_DB_PASSWORD", "PasswordBaru123!")
# DB_NAME = "library_db"  # must match the name used in library_db_DDL.sql

DB_HOST = "localhost"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME = "library_db"  # must match the name used in library_db_DDL.sql