#Factory Pattern (memisahkan logika pembuatan objek dari logika penggunaan objek)

from abc import ABC, abstractmethod

class NotificationFactory(ABC):
    
    @abstractmethod
    def send(self, message):
        pass
    
class Email(NotificationFactory):
    
    def send(self, message):
        print(f"Email: {message}")
        
class Whatsapp(NotificationFactory):
    
    def send(self, message):
        print(f"Whatsapp: {message}")
        
class NotificationFactory:
    
    def NotificationFactory_type(self, type):
        if type == "email":
            return Email()
        
        if type == "whatsapp":
            return Whatsapp()
        
if __name__ == "__main__":
    nontifiaction_email = NotificationFactory().NotificationFactory_type("email")
    nontifiaction_email.send("Halo kamu perlu beli buku lagi")
    nontifiaction_whatsapp = NotificationFactory().NotificationFactory_type("whatsapp")
    nontifiaction_whatsapp.send("Halo kamu lagi ngapain bro?")