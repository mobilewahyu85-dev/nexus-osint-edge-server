import json
import os
import threading
import urllib.request
from datetime import datetime

try:
    from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
except ImportError:
    TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

# Tor Exit Node check: use official torbulkexitlist with 1-hour memory cache
_TOR_CACHE = {"timestamp": 0, "data": None}
_TOR_CACHE_TTL = 3600  # 1 hour in seconds

def _get_tor_exit_nodes() -> set:
    """Ambil daftar Tor Exit Node dari check.torproject.org dengan cache 1 jam."""
    now = datetime.now().timestamp()
    if _TOR_CACHE["data"] is not None and now - _TOR_CACHE["timestamp"] < _TOR_CACHE_TTL:
        return _TOR_CACHE["data"]
    try:
        url = "https://check.torproject.org/torbulkexitlist"
        req = urllib.request.urlopen(url, timeout=5)
        text = req.read().decode("utf-8")
        nodes = set()
        for line in text.splitlines():
            line = line.strip()
            if line:
                nodes.add(line)
        _TOR_CACHE["timestamp"] = now
        _TOR_CACHE["data"] = nodes
        return nodes
    except Exception:
        # Kembalikan cache lama jika gagal
        return _TOR_CACHE["data"] if _TOR_CACHE["data"] else set()

def _worker_kirim(pesan_teks):
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID or "ISI_" in TELEGRAM_BOT_TOKEN:
        return
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = json.dumps({
            "chat_id": TELEGRAM_CHAT_ID,
            "text": pesan_teks,
            "parse_mode": "Markdown"
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=6)
    except Exception:
        pass

def _log_tor_detection(nama, intel):
    """Log ke file jika terdeteksi IP Tor Exit Node (hanya dipanggil jika is_tor True)."""
    log_path = os.path.join(os.path.dirname(__file__), "tor_alerts.log")
    try:
        with open(log_path, "a") as f:
            waktu = datetime.now().strftime("%d %b %Y | %H:%M:%S")
            ip = intel.get("ip", "-")
            lokasi = intel.get("lokasi", "-")
            teks_log = f"[{waktu}] TOR_EXIT_DETECTED | Nama: {nama} | IP: {ip} | Lokasi: {lokasi}\n"
            f.write(teks_log)
    except Exception:
        pass

def kirim_alert_telegram(kategori, nama, intel, detail_tambahan=""):
    """
    Kirim alert ke Telegram dan cek Tor Exit Node dalam SATU background thread.
    Urutan: cek Tor -> build pesan -> kirim Telegram -> log jika Tor terdeteksi.
    Semuanya di dalam _worker_kirim agar tidak blocking server.py.
    """
    teks = (
        f"🚨 *NEXUS OSINT EDGE ALERT*\n"
        f"• *Event:* `{kategori}`\n"
        f"• *Identitas:* `{nama}`\n"
        f"• *IP Publik:* `{intel.get('ip', '-')}`\n"
        f"• *Lokasi:* {intel.get('lokasi', '-')}\n"
        f"• *ISP:* {intel.get('isp', '-')}\n"
        f"• *Status:* {intel.get('status_keamanan', '-')}\n"
        f"• *Koordinat:* `{intel.get('lat', 0)}, {intel.get('lon', 0)}`\n"
    )

    # Variabel status Tor, akan di-set di dalam thread
    is_tor = False
    tor_ip = intel.get("ip", "")

    def _cek_tor_dan_kirim():
        nonlocal is_tor
        # 1. Cek Tor Exit Node dengan cache
        if tor_ip and tor_ip not in ("127.0.0.1", "localhost", "::1") and not tor_ip.startswith(("192.168.", "10.")):
            nodes = _get_tor_exit_nodes()
            is_tor = tor_ip in nodes
        else:
            is_tor = False

        # 2. Build pesan dengan status Tor yang akurat
        nonlocal teks
        if is_tor:
            teks += "🔴 *TOR EXIT NODE*\n"

        # 3. Kirim ke Telegram (tidak blocking karena di thread)
        if TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID and not "ISI_" in TELEGRAM_BOT_TOKEN:
            try:
                url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
                payload = json.dumps({
                    "chat_id": TELEGRAM_CHAT_ID,
                    "text": teks,
                    "parse_mode": "Markdown"
                }).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=payload,
                    headers={"Content-Type": "application/json"}
                )
                urllib.request.urlopen(req, timeout=6)
            except Exception:
                pass

        # 4. Log hanya jika is_tor True
        if is_tor:
            _log_tor_detection(nama, intel)

    threading.Thread(target=_cek_tor_dan_kirim, daemon=True).start()