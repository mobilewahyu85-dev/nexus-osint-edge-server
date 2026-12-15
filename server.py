import csv
import io
import os
import random
import sqlite3
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, jsonify, Response, session
from datetime import datetime
from osint_ip import lacak_ip
from ai_auditor import audit_log_keamanan
from osint_recon import analisis_nomor_hp, analisis_username
from telegram_alert import kirim_alert_telegram

try:
    from config import ADMIN_PASSWORD, SECRET_KEY
except ImportError:
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "nexus2026")
    SECRET_KEY = os.environ.get("SECRET_KEY", "fallback_secret_key")

app = Flask(__name__)
app.secret_key = SECRET_KEY
DB_NAME = "nexus_data.db"

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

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
            waktu TEXT NOT NULL,
            lat REAL DEFAULT 0.0,
            lon REAL DEFAULT 0.0
        )
    ''')
    try:
        cursor.execute("ALTER TABLE osint_logs ADD COLUMN lat REAL DEFAULT 0.0")
        cursor.execute("ALTER TABLE osint_logs ADD COLUMN lon REAL DEFAULT 0.0")
    except sqlite3.OperationalError:
        pass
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

    total_logs = len(logs)
    total_vpn = sum(1 for l in logs if "VPN" in l["status_keamanan"] or "Proxy" in l["status_keamanan"])
    total_honeypot = sum(1 for l in logs if l["nama"] == "Honeypot-Visitor")
    stats = {
        "total_logs": total_logs,
        "total_vpn": total_vpn,
        "total_honeypot": total_honeypot
    }
    return rows, logs, stats

def rekam_aktivitas(nama_user, teks_pesan, kategori_alert="Manual Log"):
    waktu_sekarang = datetime.now().strftime("%d %b | %H:%M")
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
        "INSERT INTO osint_logs (nama, ip, lokasi, isp, status_keamanan, waktu, lat, lon) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (nama_user, intel['ip'], intel['lokasi'], intel['isp'], intel['status_keamanan'], waktu_sekarang, intel.get('lat', 0.0), intel.get('lon', 0.0))
    )
    conn.commit()
    conn.close()

    kirim_alert_telegram(kategori_alert, nama_user, intel, teks_pesan)
    return intel

@app.route('/', methods=['GET'])
def index():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    ua = request.headers.get('User-Agent', 'Unknown Device')[:120]
    rekam_aktivitas("Honeypot-Visitor", f"[AUTO-CAPTURE] Device: {ua}", kategori_alert="Honeypot Triggered")
    session_id = random.randint(100000, 999999)
    return render_template('decoy.html', session_id=session_id)

@app.route('/admin', methods=['GET'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))
    error = None
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        error = "Password salah! Akses ditolak."
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    rows, logs, stats = ambil_semua_data()
    return render_template('index.html', daftar_pesan=rows, daftar_logs=[dict(l) for l in logs], stats=stats, hasil_audit=None, hasil_recon=None)

@app.route('/audit', methods=['POST'])
@login_required
def audit():
    rows, logs, stats = ambil_semua_data()
    laporan_ai = audit_log_keamanan(logs)
    return render_template('index.html', daftar_pesan=rows, daftar_logs=[dict(l) for l in logs], stats=stats, hasil_audit=laporan_ai, hasil_recon=None)

@app.route('/recon', methods=['POST'])
@login_required
def recon():
    rows, logs, stats = ambil_semua_data()
    jenis = request.form.get('jenis_target', 'phone')
    target_input = request.form.get('target_osint', '').strip()

    hasil = analisis_nomor_hp(target_input) if jenis == 'phone' else analisis_username(target_input)
    return render_template('index.html', daftar_pesan=rows, daftar_logs=[dict(l) for l in logs], stats=stats, hasil_audit=None, hasil_recon=hasil)

@app.route('/submit', methods=['POST'])
@login_required
def submit():
    nama_user = request.form.get('nama', '').strip() or "Anonim"
    teks_pesan = request.form.get('pesan', '').strip()
    if teks_pesan:
        rekam_aktivitas(nama_user, teks_pesan, kategori_alert="Dashboard Payload")
    return redirect(url_for('dashboard'))

@app.route('/export/csv')
@login_required
def export_csv():
    _, logs, _ = ambil_semua_data()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['ID', 'Nama', 'IP_Publik', 'Lokasi', 'ISP', 'Status_Keamanan', 'Lat', 'Lon', 'Waktu'])
    for row in logs:
        writer.writerow([row['id'], row['nama'], row['ip'], row['lokasi'], row['isp'], row['status_keamanan'], row['lat'], row['lon'], row['waktu']])

    filename = f"nexus_intel_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment;filename={filename}"}
    )

@app.route('/export/json')
@login_required
def export_json():
    _, logs, _ = ambil_semua_data()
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
@login_required
def clear():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM messages")
    cursor.execute("DELETE FROM osint_logs")
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/api/status')
@login_required
def api_status():
    _, logs, stats = ambil_semua_data()
    return jsonify({
        "status": "online",
        "module": "Nexus OSINT + AI Security Edge Server",
        "metrics": stats,
        "recent_intel": [dict(row) for row in logs]
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
