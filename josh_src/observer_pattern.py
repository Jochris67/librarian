#Obeserver Pattern (ketika suatu objek mengalami perubahan, seluruh objek yang berlangganan akan mendapatkan notifikasi secara otomatis.)

from abc import ABC, abstractmethod

class Observer(ABC):

    @abstractmethod
    def update(self, message):
        pass
    
class Subscriber(Observer):

    def __init__(self, name):
        self.name = name

    def update(self, message):
        print(f"{self.name} menerima: {message}")
        
class Subject:

    def __init__(self):
        self.observers = []

    def subscribe(self, observer):
        self.observers.append(observer)

    def unsubscribe(self, observer):
        self.observers.remove(observer)

    def notify(self, message):
        for observer in self.observers:
            observer.update(message)
            
if __name__ == "__main__":

    subject = Subject()

    subscriber1 = Subscriber("Andi")
    subscriber2 = Subscriber("Budi")
    subscriber3 = Subscriber("Citra")

    subject.subscribe(subscriber1)
    subject.subscribe(subscriber2)
    subject.subscribe(subscriber3)

    subject.notify("Berita baru diterbitkan!")

    subject.unsubscribe(subscriber2)

    subject.notify("Berita kedua diterbitkan!")