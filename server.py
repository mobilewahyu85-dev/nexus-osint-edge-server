import csv
import io
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response
from datetime import datetime
from osint_ip import lacak_ip
from ai_auditor import audit_log_keamanan
from osint_recon import analisis_nomor_hp, analisis_username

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
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS osint_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            ip TEXT NOT NULL,
            lokasi TEXT NOT NULL,
            isp TEXT NOT NULL,
            status_keamanan TEXT NOT NULL,
            waktu TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def get_client_ip():
    forwarded = request.headers.get('X-Forwarded-For')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.remote_addr

def ambil_semua_data():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM messages ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.execute("SELECT * FROM osint_logs ORDER BY id DESC LIMIT 50")
    logs = cursor.fetchall()
    conn.close()
    return rows, logs

@app.route('/', methods=['GET'])
def home():
    rows, _ = ambil_semua_data()
    return render_template('index.html', daftar_pesan=rows, hasil_audit=None, hasil_recon=None)

@app.route('/audit', methods=['POST'])
def audit():
    rows, logs = ambil_semua_data()
    laporan_ai = audit_log_keamanan(logs)
    return render_template('index.html', daftar_pesan=rows, hasil_audit=laporan_ai, hasil_recon=None)

@app.route('/recon', methods=['POST'])
def recon():
    rows, _ = ambil_semua_data()
    jenis = request.form.get('jenis_target', 'phone')
    target_input = request.form.get('target_osint', '').strip()

    hasil = analisis_nomor_hp(target_input) if jenis == 'phone' else analisis_username(target_input)
    return render_template('index.html', daftar_pesan=rows, hasil_audit=None, hasil_recon=hasil)

@app.route('/submit', methods=['POST'])
def submit():
    nama_user = request.form.get('nama', '').strip() or "Anonim"
    teks_pesan = request.form.get('pesan', '').strip()
    waktu_sekarang = datetime.now().strftime("%d %b | %H:%M")

    if teks_pesan:
        ip_pengirim = get_client_ip()
        intel = lacak_ip(ip_pengirim)
        info_osint = f"[{intel['ip']} | {intel['lokasi']} | {intel['isp']} | {intel['status_keamanan']}]"
        nama_lengkap = f"{nama_user} {info_osint}"

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO messages (nama, pesan, waktu) VALUES (?, ?, ?)",
            (nama_lengkap, teks_pesan, waktu_sekarang)
        )
        cursor.execute(
            "INSERT INTO osint_logs (nama, ip, lokasi, isp, status_keamanan, waktu) VALUES (?, ?, ?, ?, ?, ?)",
            (nama_user, intel['ip'], intel['lokasi'], intel['isp'], intel['status_keamanan'], waktu_sekarang)
        )
        conn.commit()
        conn.close()

    return redirect(url_for('home'))

@app.route('/export/csv')
def export_csv():
    _, logs = ambil_semua_data()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Nama', 'IP_Publik', 'Lokasi', 'ISP', 'Status_Keamanan', 'Waktu'])
    for row in logs:
        writer.writerow([row['id'], row['nama'], row['ip'], row['lokasi'], row['isp'], row['status_keamanan'], row['waktu']])

    filename = f"nexus_intel_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )

@app.route('/export/json')
def export_json():
    _, logs = ambil_semua_data()
    data = [dict(row) for row in logs]
    filename = f"nexus_intel_{datetime.now().strftime('%Y%m%d_%H%M')}.json"
    response = jsonify({
        "exported_at": datetime.now().isoformat(),
        "total_records": len(data),
        "intelligence_logs": data
    })
    response.headers["Content-Disposition"] = f"attachment;filename={filename}"
    return response

@app.route('/clear', methods=['POST'])
def clear():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM osint_logs")
    conn.commit()
    conn.close()
    return redirect(url_for('home'))

@app.route('/api/status')
def api_status():
    _, logs = ambil_semua_data()
    return jsonify({
        "status": "online",
        "module": "Nexus OSINT + AI Security Edge Server",
        "recent_intel": [dict(row) for row in logs]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
