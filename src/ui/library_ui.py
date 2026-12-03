# text-only UI, follows the screens of SPEC_SHEET.pdf; it only talks to the service layer
from services.library_services import LIB_SERVICE_LAYER, LIB_ERROR


class LIB_UI_LAYER():
    def __init__(self, services: LIB_SERVICE_LAYER):
        self.__SERVICES: LIB_SERVICE_LAYER = services

    def render(self):
        screens = {"1": self.__reserve_screen, "2": self.__return_screen, "3": self.__report_screen}
        while True:
            print("\nHi\n\n1. Reserve\n2. Returned\n3. Reporting\n4. Exit")
            choice = input("1,2,3,4? : ").strip()

            if choice == "4": return

            try: screens.get(choice, lambda: print("Please type 1, 2, 3 or 4."))()

            except LIB_ERROR as e: print(f"\n{e}")
            except ValueError: print("\nPlease type a number.")

    @staticmethod
    def __yes(prompt: str) -> bool:
        return input(f"{prompt} [Y/N]: ").strip().lower() == "y"

    def __reserve_screen(self):
        print("\nHi\nLend Book Screen\n")
        for b in self.__SERVICES.get_books():
            print(f"  {b.book_id}. {b.title} - {b.author}")
        book = self.__SERVICES.get_book(int(input("Book Id : ")))
        print(f"Book Name : {book.title}")
        if not self.__yes("SEARCH"):
            return
        for v in self.__SERVICES.get_visitors():
            print(f"  {v.visitor_id}. {v.name}")
        visitor = self.__SERVICES.get_visitor(int(input("User Id : ")))
        print(f"User name : {visitor.name}")
        if self.__SERVICES.can_book(book.book_id, visitor.visitor_id):
            if self.__yes("Lend"):
                self.__SERVICES.book_a_book(book.book_id, visitor.visitor_id)
                print(f"\n{book.title} is yours, {visitor.name}.")
        else:
            print(f"\nBook is not available.\nIt will be booked for you {visitor.name},\n"
                  "Email will be sent if it is returned")
            if self.__yes("Lend"):
                self.__SERVICES.reserve_a_book(book.book_id, visitor.visitor_id)
                print("\nReserved.")

    def __return_screen(self):
        print("\nHi\nReturning Screen\n")
        book_id = int(input("Book Id : "))
        if self.__yes("Return it"):
            loan = self.__SERVICES.return_a_book(book_id)
            print(f"\nHi {self.__SERVICES.get_visitor(loan.visitor_id).name}\nReturning 1 books")

    def __report_screen(self):
        print(f"\nHi,\n{'No':<4}{'User':<12}{'Lending':>8}{'Booking':>8}{'Returning':>10}")
        for i, r in enumerate(self.__SERVICES.report(), start=1):
            print(f"{i:<4}{r.visitor_name:<12}{r.lending:>8}{r.booking:>8}{r.returning:>10}")

        while not self.__yes("\nExit"): pass