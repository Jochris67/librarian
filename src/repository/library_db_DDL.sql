-- THIS SHOULD BE THE STRUCTURE OF THE LIBRARY DATABASE, executed by repository/mysql_repo.py

-- Trigger these DDLs only when the DB has not exist yet OR when its dbInit/clean_db mode

DROP DATABASE IF EXISTS library_db;
CREATE DATABASE library_db;
USE library_db;

-- For simplicity since this is not a database course, 
-- the db structure is centered on functional library book lending, but here the act is revered to as BORROW
-- no need for proper 3NF or complete database structure, simple, logical, robust demo


-- FIXED 5 distinct books READ ONLY
-- 1 books : 1 currently_borrrowed_books
-- each book can only exist one at a time in currently_borrowed_books
CREATE TABLE books (
    book_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(100) NOT NULL,
    author VARCHAR(100) NOT NULL,
    description VARCHAR(500) NOT NULL
) ENGINE=InnoDB;


-- FIXED 3 visitor identities READ ONLY
-- 1 visitor : M currently_borrowed_books 
-- each visitor can borrow any number of books at a time
CREATE TABLE visitor (
    visitor_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
) ENGINE=InnoDB;


-- list of books currently borrowed,
-- 1 currently_borrowed_books : 1 books
-- at most 5 distinct books could be currently borrowed
-- when books are borrowed they're inserted to this list
-- when books are returned they're deleted from this list
CREATE TABLE currently_borrowed_books (
    borrow_log_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    book_id INT UNSIGNED NOT NULL UNIQUE,
    visitor_id INT UNSIGNED NOT NULL,
    borrow_date DATE NOT NULL, -- the simulated current date, given by python (never CURDATE())
    due_date DATE NOT NULL, -- python side: borrow_date + borrow_period
    CONSTRAINT fk_borrowed_book FOREIGN KEY (book_id) REFERENCES books(book_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_borrower_visitor FOREIGN KEY (visitor_id) REFERENCES visitor(visitor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;


-- FIFO queue of book reservations made by visitors
-- When a book is still currently borrowed, other first in visitors that want to borrow it can reserve the book indefinitely .
-- When that book is returned, the first out visitor that reserved that book gets an email notification and can borrow it within the same day the book is returned.
-- The next day if that visitor had not borrowed their reserved book, that reservation is forcefully deleted and next first out visitor gets an email notification
-- and can borrow it within the same day the book reservation is deleted. If there is no visitor that reserved it then the book is free to be borrowed by anyone.
-- NOTE one visitor CANT reserve the same book more than once
CREATE TABLE book_reservations_queue (
    reservations_order INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    book_id INT UNSIGNED NOT NULL,
    visitor_id INT UNSIGNED NOT NULL,
    hold_start_date DATE NULL, -- set (by python) on the day this visitor became first out with exclusive access to the book, else NULL
    UNIQUE (book_id, visitor_id),
    CONSTRAINT fk_reserved_book FOREIGN KEY (book_id) REFERENCES books(book_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_reserving_visitor FOREIGN KEY (visitor_id) REFERENCES visitor(visitor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;


-- append-only log of returned books, only used by the "Returning" column of the reporting screen
CREATE TABLE returned_books_log (
    return_log_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    book_id INT UNSIGNED NOT NULL,
    visitor_id INT UNSIGNED NOT NULL,
    borrow_date DATE NOT NULL,  -- copied from the currently_borrowed_books entry
    due_date DATE NOT NULL,     -- copied from the currently_borrowed_books entry
    return_date DATE NOT NULL,  -- the simulated current date, given by python
    CONSTRAINT fk_returned_book FOREIGN KEY (book_id) REFERENCES books(book_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT fk_returning_visitor FOREIGN KEY (visitor_id) REFERENCES visitor(visitor_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
) ENGINE=InnoDB;

-- the simulated "today" of the app, one row only, python advances it on command
CREATE TABLE simulation_clock (
    clock_id TINYINT UNSIGNED PRIMARY KEY,
    sim_date DATE NOT NULL
) ENGINE=InnoDB;

-- seed data
INSERT INTO simulation_clock (clock_id, sim_date) VALUES (1, CURDATE());

INSERT INTO books (title, author, description) VALUES
    ("Rainbow Truppe", "Andrea Hirata", "A troupe of kids and their school."),
    ("Clean Code", "Robert C. Martin", "A handbook of agile software craftsmanship."),
    ("Design Patterns", "Erich Gamma et al.", "Elements of reusable object-oriented software."),
    ("The Pragmatic Programmer", "Hunt & Thomas", "From journeyman to master."),
    ("Refactoring", "Martin Fowler", "Improving the design of existing code.");

INSERT INTO visitor (name) VALUES
    ("Neil Yapson"),
    ("Joshua Chrispoter"),
    ("Stephen Matthews"),
    ("Sangar"),
    ("Jemot");