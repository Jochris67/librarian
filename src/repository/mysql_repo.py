# the real repository that uses connection to a simple local mySQL database
import mysql.connector as sql
from repository.library_repository import LIB_REPOSITORY_LAYER


class MYSQL_REPOSITORY(LIB_REPOSITORY_LAYER):
    def __init__(self, use_existing_db:bool):
        pass