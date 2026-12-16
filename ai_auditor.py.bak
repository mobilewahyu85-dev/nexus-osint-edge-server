import os
import re
import requests

def ambil_api_key():
    path_ai = os.path.expanduser("~/ai.py")
    try:
        with open(path_ai, "r") as f:
            isi = f.read()
        match = re.search(r'API_KEY\s*=\s*["\']([^"\']+)["\']', isi)
        if match:
            return match.group(1)
    except Exception:
        pass
    return ""

def audit_log_keamanan(data_logs):
    if not data_logs:
        return "Belum ada data log pengunjung untuk diaudit."

    api_key = ambil_api_key()
    if not api_key:
        return "[Error]: API Key tidak ditemukan di ~/ai.py."

    ringkasan = "\n".join([
        f"- Waktu: {row['waktu']} | User: {row['nama']} | IP: {row['ip']} | Lokasi: {row['lokasi']} | ISP: {row['isp']} | Status: {row['status_keamanan']}"
        for row in data_logs
    ])

    prompt = (
        "Kamu adalah AI Security Analyst untuk Nexus OSINT Edge Server. "
        "Analisis log trafik pengunjung berikut secara singkat, tajam, dan profesional dalam bahasa Indonesia:\n"
        "1. Deteksi apakah ada penggunaan VPN/Proxy/Hosting mencurigakan.\n"
        "2. Identifikasi pola anomali atau potensi ancaman keamanan.\n"
        "3. Berikan 1-2 saran mitigasi praktis.\n\n"
        f"Data Log:\n{ringkasan}"
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {"contents": [{"parts": [{"text": prompt}]}]}

    try:
        res = requests.post(url, json=payload, timeout=15).json()
        return res["candidates"][0]["content"]["parts"][0]["text"]
    except Exception as e:
        return f"[Gagal menghubungi AI Auditor]: {e}"
