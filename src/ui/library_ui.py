# simple tkinter UI (allowed by the spec sheet), follows the screens of SPEC_SHEET.pdf; it only talks to the service layer
#   main screen      -> the main window (books + buttons)
#   reserve screen   -> "Borrow / Reserve" (asks Lend [Y/N]; a book that is not available is reserved instead)
#   returning screen -> "Return"
#   reporting screen -> "Reporting" (own window)
import tkinter as tk
from tkinter import ttk, messagebox

from services.library_services import LIB_SERVICE_LAYER, LIB_ERROR


class LIB_UI_LAYER():
    def __init__(self, services: LIB_SERVICE_LAYER):
        self.__SERVICES: LIB_SERVICE_LAYER = services

    def render(self):
        self.__ROOT = root = tk.Tk()
        root.title("Library")
        self.__HEADER = tk.StringVar()
        ttk.Label(root, textvariable=self.__HEADER, font=("TkDefaultFont", 12, "bold")).pack(padx=10, pady=(10, 4), anchor="w")

        # the 5 books and their state: borrowed, held for the first reserving visitor, or available
        columns = {"id": ("No", 40), "title": ("Book", 190), "author": ("Author", 150),
                   "status": ("Status", 270), "queue": ("Reserved by (first out first)", 220)}
        self.__TREE = ttk.Treeview(root, columns=list(columns), show="headings", height=5, selectmode="browse")
        for key, (text, width) in columns.items():
            self.__TREE.heading(key, text=text)
            self.__TREE.column(key, width=width)
        self.__TREE.pack(padx=10, pady=4, fill="x")

        bar = ttk.Frame(root)
        bar.pack(padx=10, pady=8, fill="x")
        ttk.Label(bar, text="User:").pack(side="left")
        self.__VISITORS = self.__SERVICES.get_all_visitors()
        self.__USER = ttk.Combobox(bar, values=[f"{v.visitor_id}. {v.name}" for v in self.__VISITORS],
                                   state="readonly", width=24)
        self.__USER.current(0)
        self.__USER.pack(side="left", padx=(4, 12))
        for text, action in (("Borrow / Reserve", self.__borrow_or_reserve), ("Return", self.__return),
                             ("Reporting", self.__report)):
            ttk.Button(bar, text=text, command=lambda a=action: self.__safe(a)).pack(side="left", padx=2)

        bar2 = ttk.Frame(root)
        bar2.pack(padx=10, pady=(0, 10), fill="x")
        ttk.Label(bar2, text="Advance days:").pack(side="left")
        self.__DAYS = ttk.Spinbox(bar2, from_=1, to=30, width=4)
        self.__DAYS.set(1)
        self.__DAYS.pack(side="left", padx=4)
        ttk.Button(bar2, text="Go", command=lambda: self.__safe(self.__advance)).pack(side="left")
        ttk.Button(bar2, text="Exit", command=root.destroy).pack(side="right")

        self.__refresh()
        root.mainloop()

    # ---- helpers
    def __safe(self, action):
        try: action()
        except LIB_ERROR as e: messagebox.showwarning("Library", str(e))
        except ValueError: messagebox.showwarning("Library", "Please type a number.")

    def __refresh(self):
        self.__HEADER.set(f"Hi, today is {self.__SERVICES.get_current_date():%A %d %B %Y}")
        self.__TREE.delete(*self.__TREE.get_children())
        for s in self.__SERVICES.get_book_statuses():
            if s.borrower:     status = f"Borrowed by {s.borrower}, due {s.due_date}"
            elif s.hold_until: status = f"Held for {s.queue[0]} until {s.hold_until}"
            else:              status = "Available"
            self.__TREE.insert("", "end", iid=str(s.book_id),
                               values=(s.book_id, s.title, s.author, status, ", ".join(s.queue)))

    def __selected_book(self):
        selection = self.__TREE.selection()
        if not selection: raise LIB_ERROR("Please select a book first.")
        return self.__SERVICES.get_book(int(selection[0]))

    def __selected_visitor(self):
        index = self.__USER.current()
        if index < 0: raise LIB_ERROR("Please select a user first.")
        return self.__VISITORS[index]

    # ---- screens
    def __borrow_or_reserve(self):
        book, visitor = self.__selected_book(), self.__selected_visitor()
        if self.__SERVICES.can_book(book.book_id, visitor.visitor_id):
            if messagebox.askyesno("Lend Book", f"Hi {visitor.name},\nLend '{book.title}'?"):
                self.__SERVICES.borrow_a_book(book.book_id, visitor.visitor_id)
                messagebox.showinfo("Lend Book", f"'{book.title}' is yours, {visitor.name}.")
        elif messagebox.askyesno("Book not available",
                                 f"Book is not available.\nIt will be booked for you {visitor.name},\n"
                                 "Email will be sent if it is returned.\n\nLend [Y/N]?"):
            self.__SERVICES.reserve_a_book(book.book_id, visitor.visitor_id)
            messagebox.showinfo("Reserved", f"'{book.title}' is reserved for {visitor.name}.")
        self.__refresh()

    def __return(self):
        book = self.__selected_book()
        if messagebox.askyesno("Returning", f"Return '{book.title}'?"):
            loan = self.__SERVICES.return_a_book(book.book_id)
            messagebox.showinfo("Returning", f"Hi {self.__SERVICES.get_visitor(loan.visitor_id).name}\nReturning 1 books")
        self.__refresh()

    def __advance(self):
        self.__SERVICES.advance_days(int(self.__DAYS.get()))
        self.__refresh()

    def __report(self):
        window = tk.Toplevel(self.__ROOT)
        window.title("Reporting")
        columns = {"no": ("No", 40), "user": ("User", 180), "lending": ("Lending", 80),
                   "booking": ("Booking", 80), "returning": ("Returning", 80)}
        tree = ttk.Treeview(window, columns=list(columns), show="headings", height=3)
        for key, (text, width) in columns.items():
            tree.heading(key, text=text)
            tree.column(key, width=width)
        for i, r in enumerate(self.__SERVICES.report(), start=1):
            tree.insert("", "end", values=(i, r.visitor_name, r.lending, r.booking, r.returning))
        tree.pack(padx=10, pady=10)
        ttk.Button(window, text="Exit", command=window.destroy).pack(pady=(0, 10))