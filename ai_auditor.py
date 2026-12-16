from llm_client import tanya_ai

def audit_log_keamanan(data_logs):
    if not data_logs:
        return "Belum ada data log pengunjung untuk diaudit."

    ringkasan = "\n".join([
        f"- Waktu: {row['waktu']} | User: {row['nama']} | IP: {row['ip']} | Lokasi: {row['lokasi']} | ISP: {row['isp']} | Status: {row['status_keamanan']}"
        for row in data_logs
    ])

    system_prompt = (
        "Kamu adalah AI Security Analyst untuk Nexus OSINT Edge Server. "
        "Analisis log trafik pengunjung secara singkat, tajam, dan profesional dalam bahasa Indonesia."
    )

    prompt = (
        "Analisis log trafik pengunjung berikut:\n"
        "1. Deteksi apakah ada penggunaan VPN/Proxy/Hosting mencurigakan.\n"
        "2. Identifikasi pola anomali atau potensi ancaman keamanan.\n"
        "3. Berikan 1-2 saran mitigasi praktis.\n\n"
        f"Data Log:\n{ringkasan}"
    )

    try:
        hasil = tanya_ai(prompt, system_prompt=system_prompt)
        if hasil.startswith("[Error LLM]:"):
            return f"[Gagal menghubungi AI Auditor]: {hasil}"
        return hasil
    except Exception as e:
        return f"[Gagal menghubungi AI Auditor]: {e}"
