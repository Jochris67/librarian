-- THIS SHOULD BE THE STRUCTURE OF THE LIBRARY DATABASE

-- Trigger these DDLs only when the DB has not exist yet OR when its dbInit/clean_db mode

DROP DATABASE IF EXISTS library_db;
CREATE DATABASE library_db;
USE library_db;

-- For simplicity since this is not a database course, 
-- the db structure is centered on 

CREATE TABLE book_titles (
        id_title INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100) NOT NULL,
        author VARCHAR(100) NOT NULL,
        description VARCHAR(500) NOT NULL
    ) ENGINE=InnoDB;

CREATE TABLE Tipe (
        id_tipe INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        nama_tipe VARCHAR(100) NOT NULL UNIQUE
    ) ENGINE=InnoDB;

CREATE TABLE Lokasi (
        id_lokasi INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        nama_lokasi VARCHAR(120) NOT NULL,
        alamat VARCHAR(255) NOT NULL,
        kota VARCHAR(100) NOT NULL
    ) ENGINE=InnoDB;

CREATE TABLE Sertifikat (
        id_sertifikat INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        id_orang INT UNSIGNED NOT NULL UNIQUE,
        id_tipe INT UNSIGNED NOT NULL,
        tanggal_terbit DATE NOT NULL,
        CONSTRAINT fk_sertifikat_orang FOREIGN KEY (id_orang) REFERENCES Orang(id_orang)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_sertifikat_tipe FOREIGN KEY (id_tipe) REFERENCES Tipe(id_tipe)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;

CREATE TABLE Travel_Log (
        id_travel INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
        id_orang INT UNSIGNED NOT NULL,
        id_lokasi INT UNSIGNED NOT NULL,
        waktu_keberangkatan DATETIME NOT NULL,
        waktu_kedatangan DATETIME NULL,
        CONSTRAINT chk_waktu_perjalanan CHECK (
            waktu_kedatangan IS NULL OR waktu_keberangkatan < waktu_kedatangan),
        CONSTRAINT fk_travel_orang FOREIGN KEY (id_orang) REFERENCES Orang(id_orang)
            ON DELETE RESTRICT ON UPDATE CASCADE,
        CONSTRAINT fk_travel_lokasi FOREIGN KEY (id_lokasi) REFERENCES Lokasi(id_lokasi)
            ON DELETE RESTRICT ON UPDATE CASCADE
    ) ENGINE=InnoDB;

-- Data Tipe dan Lokasi
INSERT INTO Tipe (nama_tipe) VALUES
('Sertifikat Mobil'),
('Sertifikat Truk'),
('Sertifikat Motor');

INSERT INTO Lokasi (nama_lokasi, alamat, kota) VALUES
('Gedung A', 'Jl. Merdeka 10', 'Jakarta'),
('Gedung B', 'Jl. Sudirman 20', 'Jakarta'),
('Gedung C', 'Jl. Asia Afrika 30', 'Bandung'),
('Gedung D', 'Jl. Tunjungan 40', 'Surabaya'),
('Gedung E', 'Jl. Pemuda 50', 'Semarang');

-- Pendaftaran Orang + Sertifikat: satu transaksi per orang (COMMIT)
START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Andi', '0811111111');
SET @andi = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@andi, 1, '2026-01-01');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Budi', '0822222222');
SET @budi = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@budi, 2, '2026-02-01');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Citra', '0833333333');
SET @citra = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@citra, 1, '2026-03-01');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Dewi', '0844444444');
SET @dewi = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@dewi, 3, '2026-03-15');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Eko', '0855555555');
SET @eko = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@eko, 2, '2026-04-01');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Fajar', '0866666666');
SET @fajar = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@fajar, 1, '2026-04-20');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Gita', '0877777777');
SET @gita = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@gita, 3, '2026-05-05');
COMMIT;

START TRANSACTION;
INSERT INTO Orang (nama, nomor_telepon) VALUES ('Hadi', '0888888888');
SET @hadi = LAST_INSERT_ID();
INSERT INTO Sertifikat (id_orang, id_tipe, tanggal_terbit) VALUES (@hadi, 2, '2026-06-10');
COMMIT;

-- Travel_Log (id orang/lokasi mengikuti urutan insert di atas)
INSERT INTO Travel_Log (id_orang, id_lokasi, waktu_keberangkatan, waktu_kedatangan) VALUES
(1, 1, '2026-11-01 08:00:00', '2026-11-01 09:00:00'),
(1, 2, '2026-11-02 10:00:00', '2026-11-02 11:00:00'),
(2, 1, '2026-11-03 08:30:00', '2026-11-03 09:30:00'),
(1, 1, '2026-11-04 13:00:00', NULL),
(3, 3, '2026-11-05 07:00:00', '2026-11-05 10:30:00'),
(4, 4, '2026-11-06 06:00:00', '2026-11-06 14:00:00'),
(5, 5, '2026-11-07 09:00:00', '2026-11-07 12:15:00'),
(6, 2, '2026-11-08 15:00:00', NULL),
(2, 3, '2026-11-09 08:00:00', '2026-11-09 11:45:00'),
(3, 3, '2026-11-10 07:30:00', '2026-11-10 11:00:00'),
(7, 1, '2026-11-11 10:00:00', '2026-11-11 11:10:00'),
(8, 4, '2026-11-12 05:30:00', '2026-11-12 13:30:00'),
(1, 5, '2026-11-13 09:00:00', '2026-11-13 12:00:00'),
(4, 1, '2026-11-14 14:00:00', NULL);

-- Uji relasi
SELECT o.id_orang, o.nama, t.nama_tipe, s.tanggal_terbit
FROM Orang o LEFT JOIN Sertifikat s ON s.id_orang=o.id_orang LEFT JOIN Tipe t ON t.id_tipe=s.id_tipe;   -- 1:1 & 1:N
SELECT t.nama_tipe, COUNT(s.id_sertifikat) AS jumlah_sertifikat
FROM Tipe t LEFT JOIN Sertifikat s ON s.id_tipe=t.id_tipe GROUP BY t.id_tipe, t.nama_tipe;
SELECT o.nama, l.nama_lokasi, tl.waktu_keberangkatan, tl.waktu_kedatangan
FROM Travel_Log tl JOIN Orang o ON o.id_orang=tl.id_orang JOIN Lokasi l ON l.id_lokasi=tl.id_lokasi
ORDER BY tl.id_travel;                                                                                    -- M:N
SELECT o.nama, l.nama_lokasi, COUNT(*) AS jumlah_perjalanan
FROM Travel_Log tl JOIN Orang o ON o.id_orang=tl.id_orang JOIN Lokasi l ON l.id_lokasi=tl.id_lokasi
GROUP BY o.id_orang, o.nama, l.id_lokasi, l.nama_lokasi HAVING COUNT(*)>1;
SHOW CREATE TABLE Sertifikat;
SHOW CREATE TABLE Travel_Log;