
-- Membuat tabel penyimpanan stok
CREATE TABLE IF NOT EXISTS stocks (
    product_id INT NOT NULL PRIMARY KEY,
    stok INT NOT NULL DEFAULT 0,
    CONSTRAINT cek_stok CHECK (stok >= 0)
);

-- Memasukkan data stok awal
INSERT IGNORE INTO stocks (product_id, stok)
VALUES
    (1, 20),
    (2, 35),
    (3, 40),
    (4, 15);
