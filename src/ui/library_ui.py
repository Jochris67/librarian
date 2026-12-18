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
        columns = {
            "id": ("No", 30), 
            "title": ("Book Title", 160), 
            "author": ("Author", 110),
            "status": ("Status", 300), 
            "queue": ("Reservation Queue", 300)
        }
        self.__TREE = ttk.Treeview(root, columns=list(columns), show="headings", height=5, selectmode="browse")
        for key, (text, width) in columns.items():
            self.__TREE.heading(key, text=text)
            self.__TREE.column(key, width=width)
        self.__TREE.pack(padx=10, pady=4, fill="x")

        bar = ttk.Frame(root)
        bar.pack(padx=10, pady=8, fill="x")
        ttk.Label(bar, text="Visitor:").pack(side="left")
        self.__VISITORS = self.__SERVICES.get_all_visitors()
        self.__VISITOR = ttk.Combobox(
            bar, 
            values=[f"{v.visitor_id}. {v.name}" for v in self.__VISITORS],
            state="readonly", width=24
        )
        self.__VISITOR.current(0)
        self.__VISITOR.pack(side="left", padx=(4, 12))

        for text, action in (
            ("Borrow / Reserve", self.__borrow_or_reserve), 
            ("Return", self.__return),
            ("Visitor Reports", self.__report)
        ): ttk.Button(bar, text=text, command=lambda a=action: self.__safe(a)).pack(side="left", padx=2)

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

            self.__TREE.insert(
                "", 
                "end", 
                iid=str(s.book_id),
                values=(s.book_id, s.title, s.author, status, ", ".join(s.queue))
            )

    def __selected_book(self):
        selection = self.__TREE.selection()
        if not selection: raise LIB_ERROR("Please select a book first.")
        return self.__SERVICES.get_book(int(selection[0]))

    def __selected_visitor(self):
        index = self.__VISITOR.current()
        if index < 0: raise LIB_ERROR("Please select a visitor first.")
        return self.__VISITORS[index]

    # ---- screens
    def __borrow_or_reserve(self):
        book, visitor = self.__selected_book(), self.__selected_visitor()
        if self.__SERVICES.can_book(book.book_id, visitor.visitor_id):
            if messagebox.askyesno(
                "Borrow Book", f"Hi {visitor.name},\nborrow '{book.title}'?"
            ):
                self.__SERVICES.borrow_a_book(book.book_id, visitor.visitor_id)
                messagebox.showinfo("Borrow Book", f"'{book.title}' is yours, {visitor.name}.")
        
        elif messagebox.askyesno(
            "Book not available", 
            f"Book is not available.\nIt will be reserved for you {visitor.name},\n"
            "Email will be sent if it is returned.\n\nReserve ?"
        ):
            self.__SERVICES.reserve_a_book(book.book_id, visitor.visitor_id)
            messagebox.showinfo("Reserved", f"'{book.title}' is reserved for {visitor.name}.")
        self.__refresh()

    def __return(self):
        book = self.__selected_book()
        if messagebox.askyesno("Returning", f"Return '{book.title}'?"):
            loan = self.__SERVICES.return_a_book(book.book_id)
            messagebox.showinfo("Returning", f"Hi {self.__SERVICES.get_visitor(loan.visitor_id).name}\nReturning 1 book")
        self.__refresh()

    def __advance(self):
        self.__SERVICES.advance_days(int(self.__DAYS.get()))
        self.__refresh()

    def __report(self):
        window = tk.Toplevel(self.__ROOT)
        window.title("Visitor Reports")
        columns = {
            "no": ("No", 30), 
            "visitor": ("Visitor", 180), 
            "books_borrowed": ("Books Borrowed", 100),
            "books_reserved": ("Books Reserved", 100), 
            "books_returned": ("Books Returned", 100)
        }
        tree = ttk.Treeview(window, columns=list(columns), show="headings", height=3)
        for key, (text, width) in columns.items():
            tree.heading(key, text=text)
            tree.column(key, width=width)
        for i, r in enumerate(self.__SERVICES.generate_report(), start=1):
            tree.insert(
                "", 
                "end", 
                values=(i, r.visitor_name, r.books_borrowed, r.books_reserved, r.books_returned))
        tree.pack(padx=10, pady=10)
        ttk.Button(window, text="Exit", command=window.destroy).pack(pady=(0, 10))