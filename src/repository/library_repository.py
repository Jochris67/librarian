# an interface for all repository functions, mysql and mockup implementation will use this interface
from abc import abstractmethod


class LIB_REPOSITORY_LAYER():
    @abstractmethod
    def foo(self): pass