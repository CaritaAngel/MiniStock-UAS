
# MiniStock — UTS Pengembangan dan Operasi

## 1. Deskripsi Proyek

MiniStock merupakan aplikasi sederhana untuk mengelola informasi produk dan persediaan barang. Proyek ini dibuat untuk menerapkan konsep microservices menggunakan Docker dan Docker Compose.

Aplikasi terdiri dari dua microservice berbasis Python Flask serta satu database MySQL.

## 2. Arsitektur Sistem

| Komponen | Fungsi | Port |
|---|---|---|
| Product Service | Menyediakan informasi produk | 5001 |
| Inventory Service | Mengelola dan menyediakan data stok | 5002 |
| MySQL | Menyimpan data stok barang | 3306 (internal) |

### Stateless dan Stateful

- **Product Service (Stateless):** Menyediakan daftar produk tanpa menyimpan data persisten di dalam container.
- **Inventory Service (Stateless):** Memproses permintaan API dan mengakses database untuk membaca atau mengubah stok.
- **MySQL (Stateful):** Menyimpan data stok secara permanen menggunakan Docker named volume.

Product Service juga dapat meminta data ke Inventory Service melalui jaringan internal Docker Compose.

## 3. Teknologi yang Digunakan

- Python 3.13
- Flask
- PyMySQL
- Gunicorn
- MySQL 8.4
- Docker
- Docker Compose

## 4. Struktur Folder

```text
MiniStock-UTS/
├── database/
│   └── init.sql
├── inventory-service/
│   ├── app.py
│   ├── Dockerfile
│   ├── .dockerignore
│   └── requirements.txt
├── product-service/
│   ├── app.py
│   ├── Dockerfile
│   ├── .dockerignore
│   └── requirements.txt
├── .env
├── .gitignore
├── compose.yaml
└── README.md
```

## 5. Cara Menjalankan Aplikasi

### Persiapan

1. Pastikan Docker Desktop sudah berjalan.
2. Pastikan file `.env` tersedia pada folder utama proyek dan nilainya sesuai konfigurasi di `compose.yaml`.
3. Buka terminal pada folder `MiniStock-UTS`.

### Menjalankan Container

```bash
docker compose up -d --build
```

### Memeriksa Status Container

```bash
docker compose ps
```

Jika berhasil, tiga layanan akan berjalan:

1. db
2. inventory-service
3. product-service

## 6. Endpoint API

### Product Service

Alamat dasar: `http://localhost:5001`

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/` | Informasi service |
| GET | `/health` | Pemeriksaan service |
| GET | `/products` | Menampilkan seluruh produk |
| GET | `/products/1` | Menampilkan produk berdasarkan ID |
| GET | `/products-with-stock` | Menggabungkan data produk dan stok |

### Inventory Service

Alamat dasar: `http://localhost:5002`

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/` | Informasi service |
| GET | `/health` | Pemeriksaan service |
| GET | `/stocks` | Menampilkan seluruh stok |
| GET | `/stocks/1` | Menampilkan stok berdasarkan ID produk |
| PUT | `/stocks/1` | Memperbarui stok produk |

## 7. Komunikasi Antar-Microservice

Product Service berkomunikasi dengan Inventory Service menggunakan alamat internal:

```text
http://inventory-service:5002
```

Endpoint berikut menampilkan gabungan informasi produk dan jumlah stok:

```text
http://localhost:5001/products-with-stock
```

Komunikasi ini dilakukan melalui jaringan yang dibuat oleh Docker Compose.

## 8. Optimasi Docker Image

Setiap microservice menggunakan Dockerfile dengan beberapa teknik optimasi:

1. **Multi-stage build:** Memisahkan tahap instalasi dependensi dan tahap menjalankan aplikasi.
2. **Python slim image:** Menggunakan base image Python yang lebih ringkas.
3. **.dockerignore:** Mengecualikan file yang tidak diperlukan dalam proses build.
4. **Non-root user:** Menjalankan aplikasi dengan UID dan GID 10001.
5. **Gunicorn:** Menjalankan aplikasi Flask melalui WSGI server.

## 9. Pengujian Docker

### Melihat Log

```bash
docker compose logs product-service --tail 10
docker compose logs inventory-service --tail 10
```

### Memeriksa User Container

```bash
docker compose exec product-service id
docker compose exec inventory-service id
```

### Memeriksa Docker Image

```bash
docker image ls ministock-product:1.0
docker image ls ministock-inventory:1.0
```

### Memeriksa Image Layer

```bash
docker image history ministock-product:1.0
docker image history ministock-inventory:1.0
```

### Memeriksa Konfigurasi Container

```bash
docker inspect ministock-uts-product-service-1
docker inspect ministock-uts-inventory-service-1
```

Catatan: Output lengkap `docker inspect` dapat memuat informasi sensitif seperti environment variable. Jangan membagikannya tanpa pemeriksaan.

## 10. Penyimpanan Data

Database MySQL menggunakan Docker named volume sehingga data stok tetap tersimpan walaupun container dibuat ulang.

Pengujian persistensi dilakukan dengan mengubah stok produk pertama menjadi 25, kemudian membuat ulang container database. Nilai stok tetap tersimpan setelah database kembali berjalan.

## 11. Menghentikan Aplikasi

```bash
docker compose down
```

Perintah tersebut menghentikan dan menghapus container serta jaringan Compose tanpa menghapus named volume.

**Catatan:** Hindari penggunaan `docker compose down -v` jika data database masih ingin dipertahankan.

## 12. Keamanan

- Password database disimpan melalui file `.env`.
- File `.env` tidak boleh diunggah ke repository publik.
- Microservice dijalankan menggunakan non-root user.
- Database hanya diakses melalui jaringan internal Docker Compose.
- Konfigurasi aplikasi dipisahkan dari kode menggunakan environment variable.

## 13. Kesimpulan

Proyek MiniStock menunjukkan penerapan arsitektur microservices menggunakan Docker Compose.

Product Service dan Inventory Service berjalan dalam container terpisah, dapat saling berkomunikasi, dan menggunakan MySQL sebagai penyimpanan persisten.

Proyek ini juga menerapkan optimasi Docker image, pemisahan konfigurasi, pengelolaan jaringan, serta pemeriksaan container melalui Docker CLI.
