# LIB_REPOSITORY_LAYER is an interface, the instance will be either a real or mockup implementation
from repository.library_repository import LIB_REPOSITORY_LAYER
from pathlib import Path


class LIB_SERVICE_LAYER():
    def __init__(self, repository:LIB_REPOSITORY_LAYER, email_data_dir_path:Path):
        self.__REPOSITORY:LIB_SERVICE_LAYER = repository
        self.__EMAIL_DATA_DIR:Path = email_data_dir_path