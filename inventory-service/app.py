import os
import pymysql
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)

# Monitoring HTTP untuk Prometheus
metrics = PrometheusMetrics(app, group_by="endpoint")

# Menghubungkan aplikasi dengan MySQL
def koneksi_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "ministock_user"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "ministock"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


# Mencatat request yang masuk
@app.before_request
def catat_request():
    app.logger.info("Request: %s %s", request.method, request.path)


# Menangani kesalahan database
@app.errorhandler(pymysql.MySQLError)
def error_database(error):
    app.logger.error("Kesalahan MySQL: %s", error)
    return jsonify({"pesan": "Database MySQL belum tersedia"}), 503


# Informasi layanan
@app.route("/")
def home():
    return jsonify({
        "service": "Inventory Service",
        "status": "running"
    })


# Memeriksa koneksi database
@app.route("/health")
def health():
    koneksi = koneksi_db()
    try:
        with koneksi.cursor() as cursor:
            cursor.execute("SELECT 1")
    finally:
        koneksi.close()

    return jsonify({"status": "healthy"})


# Menampilkan seluruh stok barang
@app.route("/stocks", methods=["GET"])
def daftar_stok():
    koneksi = koneksi_db()

    try:
        with koneksi.cursor() as cursor:
            cursor.execute(
                "SELECT product_id, stok FROM stocks ORDER BY product_id"
            )
            hasil = cursor.fetchall()
    finally:
        koneksi.close()

    return jsonify({
        "jumlah": len(hasil),
        "data": hasil
    })


# Menampilkan stok berdasarkan ID produk
@app.route("/stocks/<int:id>", methods=["GET"])
def detail_stok(id):
    koneksi = koneksi_db()

    try:
        with koneksi.cursor() as cursor:
            cursor.execute(
                "SELECT product_id, stok FROM stocks WHERE product_id = %s",
                (id,)
            )
            hasil = cursor.fetchone()
    finally:
        koneksi.close()

    if hasil is None:
        return jsonify({"pesan": "Stok produk tidak ditemukan"}), 404

    return jsonify(hasil)


# Menambah atau memperbarui jumlah stok
@app.route("/stocks/<int:id>", methods=["PUT"])
def ubah_stok(id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"pesan": "Data JSON tidak valid"}), 400

    jumlah = data.get("stok")

    if type(jumlah) is not int or jumlah < 0:
        return jsonify({
            "pesan": "Stok harus berupa bilangan bulat minimal 0"
        }), 400

    koneksi = koneksi_db()

    try:
        with koneksi.cursor() as cursor:
            cursor.execute(
                """INSERT INTO stocks (product_id, stok)
                   VALUES (%s, %s)
                   ON DUPLICATE KEY UPDATE stok = %s""",
                (id, jumlah, jumlah)
            )
    finally:
        koneksi.close()

    return jsonify({
        "pesan": "Stok berhasil disimpan",
        "product_id": id,
        "stok": jumlah
    })


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5002))
    app.run(host="0.0.0.0", port=port)
