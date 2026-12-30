import os
import json
from urllib.request import urlopen
from urllib.error import URLError
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)

# Monitoring HTTP untuk Prometheus
metrics = PrometheusMetrics(app, group_by="endpoint")

# Daftar produk
produk = [
    {"id": 1, "nama": "Beras 5 Kg", "harga": 75000},
    {"id": 2, "nama": "Minyak Goreng 1 Liter", "harga": 18000},
    {"id": 3, "nama": "Gula Pasir 1 Kg", "harga": 17000},
    {"id": 4, "nama": "Telur Ayam 1 Kg", "harga": 29000}
]


# Mencatat setiap request yang masuk
@app.before_request
def catat_request():
    app.logger.info("Request: %s %s", request.method, request.path)


# Halaman utama service
@app.route("/")
def home():
    return jsonify({
        "service": "Product Service",
        "status": "running",
        "tipe": "stateless"
    })


# Menampilkan seluruh produk
@app.route("/products", methods=["GET"])
def daftar_produk():
    return jsonify({
        "jumlah": len(produk),
        "data": produk
    })


# Menampilkan produk berdasarkan ID
@app.route("/products/<int:id>", methods=["GET"])
def detail_produk(id):
    for barang in produk:
        if barang["id"] == id:
            return jsonify(barang)

    return jsonify({"pesan": "Produk tidak ditemukan"}), 404


# Memeriksa kesehatan service
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


# Menggabungkan informasi produk dengan stok
@app.route("/products-with-stock", methods=["GET"])
def produk_dengan_stok():

    # Alamat Inventory Service
    alamat_inventory = os.getenv(
        "INVENTORY_URL",
        "http://localhost:5002"
    )

    # Mengambil stok dari Inventory Service
    try:
        with urlopen(f"{alamat_inventory}/stocks", timeout=5) as response:
            data_stok = json.load(response)["data"]

    except (URLError, TimeoutError, ValueError, KeyError) as error:
        app.logger.error("Gagal mengambil stok: %s", error)

        return jsonify({
            "pesan": "Inventory Service tidak tersedia"
        }), 503

    # Memasangkan stok dengan ID produk
    hasil = []

    for barang in produk:
        jumlah_stok = 0

        for item in data_stok:
            if item["product_id"] == barang["id"]:
                jumlah_stok = item["stok"]
                break

        hasil.append({
            "id": barang["id"],
            "nama": barang["nama"],
            "harga": barang["harga"],
            "stok": jumlah_stok
        })

    return jsonify({
        "jumlah": len(hasil),
        "data": hasil
    })

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    app.run(host="0.0.0.0", port=port)
