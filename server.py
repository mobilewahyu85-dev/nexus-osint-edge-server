import sqlite3
from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime

app = Flask(__name__)
DB_NAME = "nexus_data.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            pesan TEXT NOT NULL,
            waktu TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Jalankan inisialisasi database saat server start
init_db()

@app.route('/', methods=['GET'])
def home():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM messages ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return render_template('index.html', daftar_pesan=rows)

@app.route('/submit', methods=['POST'])
def submit():
    nama_user = request.form.get('nama').strip() or "Anonim"
    teks_pesan = request.form.get('pesan').strip()
    waktu_sekarang = datetime.now().strftime("%d %b | %H:%M")
    
    if teks_pesan:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (nama, pesan, waktu) VALUES (?, ?, ?)",
            (nama_user, teks_pesan, waktu_sekarang)
        )
        conn.commit()
        conn.close()
        
    return redirect(url_for('home'))

@app.route('/clear', methods=['POST'])
def clear():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/api/status')
def status():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM messages")
    total = cursor.fetchone()[0]
    conn.close()
    return jsonify({
        "status": "online",
        "database": "SQLite3 Connected",
        "total_messages": total
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
