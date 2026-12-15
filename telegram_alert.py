import json
import os
import threading
import urllib.request

try:
    from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
except ImportError:
    TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    TELEGRAM_CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID", "")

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

def kirim_alert_telegram(kategori, nama, intel, detail_tambahan=""):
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
    if detail_tambahan:
        teks += f"• *Info:* `{detail_tambahan[:100]}`\n"

    threading.Thread(target=_worker_kirim, args=(teks,), daemon=True).start()
