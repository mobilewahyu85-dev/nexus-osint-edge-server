#!/data/data/com.termux/files/usr/bin/bash

echo "=========================================="
echo "   NEXUS OSINT + AI EDGE SERVER LAUNCHER  "
echo "=========================================="

# Aktifkan wake-lock jika tersedia
command -v termux-wake-lock >/dev/null 2>&1 && termux-wake-lock

# Bersihkan proses Flask lama jika masih berjalan
pkill -f "python server.py" 2>/dev/null

# Jalankan Flask di latar belakang
echo "[*] Menyalakan Flask Edge Server di port 5000..."
python server.py > flask.log 2>&1 &
FLASK_PID=$!
sleep 2

# Fungsi pembersihan otomatis saat menekan CTRL+C
cleanup() {
    echo ""
    echo "[!] Mematikan server & membersihkan proses..."
    kill $FLASK_PID 2>/dev/null
    command -v termux-wake-unlock >/dev/null 2>&1 && termux-wake-unlock
    echo "[✓] Semua layanan dimatikan dengan aman."
    exit 0
}
trap cleanup SIGINT SIGTERM

echo "[✓] Server lokal aktif di: http://127.0.0.1:5000"
echo "[*] Membuka tunnel publik Pinggy (Tekan CTRL+C dua kali untuk berhenti)..."
echo "------------------------------------------"

while true; do
    ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=15 -o ServerAliveCountMax=3 -p 443 -R0:localhost:5000 a.pinggy.io
    echo "[!] Koneksi terputus, menyambung ulang dalam 2 detik..."
    sleep 2
done
