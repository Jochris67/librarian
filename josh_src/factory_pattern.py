#Factory Pattern (memisahkan logika pembuatan objek dari logika penggunaan objek)

from abc import ABC, abstractmethod

class Nontification(ABC):
    
    @abstractmethod
    def send(self, message):
        pass
    
class Email(Nontification):
    
    def send(self, message):
        print(f"Email: {message}")
        
class Whatsapp(Nontification):
    
    def send(self, message):
        print(f"Whatsapp: {message}")
        
class NontificationFactory:
    
    def nontification_type(self, type):
        if type == "email":
            return Email()
        
        if type == "whatsapp":
            return Whatsapp()
        
if __name__ == "__main__":
    nontifiaction_email = NontificationFactory().nontification_type("email")
    nontifiaction_email.send("Halo kamu perlu beli buku lagi")
    nontifiaction_whatsapp = NontificationFactory().nontification_type("whatsapp")
    nontifiaction_whatsapp.send("Halo kamu lagi ngapain bro?")