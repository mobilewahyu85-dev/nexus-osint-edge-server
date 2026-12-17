import re
from urllib.parse import quote_plus
from llm_client import tanya_ai

PREFIX_OPERATOR = {
    "0811": "Telkomsel (Kartu Halo)",
    "0812": "Telkomsel (Simpati)",
    "0813": "Telkomsel (Simpati)",
    "0821": "Telkomsel (Simpati)",
    "0822": "Telkomsel (Loop)",
    "0823": "Telkomsel (AS)",
    "0851": "Telkomsel (by.U / AS)",
    "0852": "Telkomsel (AS)",
    "0853": "Telkomsel (AS)",
    "0814": "Indosat Ooredoo (M2 Broadband)",
    "0815": "Indosat Ooredoo (Mentari / Matrix)",
    "0816": "Indosat Ooredoo (Mentari / Matrix)",
    "0855": "Indosat Ooredoo (Matrix)",
    "0856": "Indosat Ooredoo (IM3)",
    "0857": "Indosat Ooredoo (IM3)",
    "0858": "Indosat Ooredoo (Mentari)",
    "0817": "XL Axiata",
    "0818": "XL Axiata",
    "0819": "XL Axiata",
    "0859": "XL Axiata",
    "0877": "XL Axiata",
    "0878": "XL Axiata",
    "0831": "Axis (XL Axiata)",
    "0832": "Axis (XL Axiata)",
    "0833": "Axis (XL Axiata)",
    "0838": "Axis (XL Axiata)",
    "0895": "Tri (3)",
    "0896": "Tri (3)",
    "0897": "Tri (3)",
    "0898": "Tri (3)",
    "0899": "Tri (3)",
    "0881": "Smartfren",
    "0882": "Smartfren",
    "0883": "Smartfren",
    "0884": "Smartfren",
    "0885": "Smartfren",
    "0886": "Smartfren",
    "0887": "Smartfren",
    "0888": "Smartfren",
    "0889": "Smartfren",
}

def _ringkas_recon_ai(hasil: dict) -> str:
    """Buat ringkasan intelijen OSINT singkat via FreeLLMAPI (aman dari error/timeout)."""
    system_prompt = (
        "Kamu adalah analis OSINT dan cybersecurity. "
        "Berikan ringkasan intelijen singkat, padat (2-3 kalimat), dan saran langkah verifikasi selanjutnya dalam bahasa Indonesia."
    )
    prompt = f"Analisis singkat hasil recon berikut:\n{hasil}"
    try:
        jawaban = tanya_ai(prompt, system_prompt=system_prompt)
        if jawaban.startswith("[Error LLM]:"):
            return "Ringkasan AI sedang tidak tersedia."
        return jawaban
    except Exception:
        return "Ringkasan AI gagal dimuat (timeout/offline)."

def analisis_nomor_hp(nomor_raw, gunakan_ai=True):
    bersih = re.sub(r"[^\d+]", "", nomor_raw)
    if not bersih:
        return None

    if bersih.startswith("+62"):
        lokal = "0" + bersih[3:]
        internasional = bersih
    elif bersih.startswith("62"):
        lokal = "0" + bersih[2:]
        internasional = "+" + bersih
    elif bersih.startswith("0"):
        lokal = bersih
        internasional = "+62" + bersih[1:]
    else:
        lokal = bersih
        internasional = bersih

    prefix = lokal[:4]
    operator = PREFIX_OPERATOR.get(prefix, "Operator Internasional / Tidak Terdaftar di HLR Lokal")
    negara = "Indonesia (+62)" if lokal.startswith("08") else "Luar Negeri / Non-Seluler"
    valid_panjang = "Valid (10-13 digit)" if 10 <= len(lokal) <= 13 else f"Tidak standar ({len(lokal)} digit)"

    dork_query = quote_plus(f'"{lokal}" OR "{internasional}"')
    hasil = {
        "tipe": "Nomor Telepon",
        "target": internasional,
        "format_lokal": lokal,
        "negara": negara,
        "operator": operator,
        "status_format": valid_panjang,
        "links": [
            {"label": "Google Dork (Eksak Lokal & +62)", "url": f"https://www.google.com/search?q={dork_query}"},
            {"label": "Cek WhatsApp Direct (wa.me)", "url": f"https://wa.me/{internasional.replace('+', '')}"},
        ]
    }
    if gunakan_ai:
        hasil["ai_summary"] = _ringkas_recon_ai(hasil)
    return hasil

def analisis_username(username_raw, gunakan_ai=True):
    user = username_raw.strip().lstrip("@")
    if not user:
        return None

    encoded = quote_plus(user)
    dork_exact = quote_plus(f'"{user}"')
    hasil = {
        "tipe": "Username / Alias",
        "target": f"@{user}",
        "links": [
            {"label": "GitHub Profile", "url": f"https://github.com/{user}"},
            {"label": "Instagram", "url": f"https://www.instagram.com/{user}/"},
            {"label": "TikTok", "url": f"https://www.tiktok.com/@{user}"},
            {"label": "X / Twitter", "url": f"https://x.com/{user}"},
            {"label": "Reddit", "url": f"https://www.reddit.com/user/{user}"},
            {"label": "Google Dork (Jejak Eksak)", "url": f"https://www.google.com/search?q={dork_exact}"},
            {"label": "Google Dork (Paste / Breach Mentions)", "url": f"https://www.google.com/search?q={encoded}+site:pastebin.com+OR+site:github.com"},
        ]
    }
    if gunakan_ai:
        hasil["ai_summary"] = _ringkas_recon_ai(hasil)
    return hasil
