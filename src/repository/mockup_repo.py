# exact replacement of the real repo, uses dictionaries/lists/local python objects instead of touching mySQL databases
from repository.library_repository import LIB_REPOSITORY_LAYER


class MOCKUP_REPOSITORY(LIB_REPOSITORY_LAYER):
    def __init__(self):
        pass