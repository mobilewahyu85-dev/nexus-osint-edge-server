import urllib.request
import json

def lacak_ip(ip_address):
    if ip_address in ("127.0.0.1", "localhost", "::1") or ip_address.startswith(("192.168.", "10.")):
        return {
            "ip": ip_address,
            "lokasi": "Localhost / Jaringan Lokal",
            "isp": "Termux Edge Loopback",
            "status_keamanan": "Lokal (Aman)",
            "lat": -5.4292,
            "lon": 105.2610
        }

    try:
        url = f"http://ip-api.com/json/{ip_address}?fields=status,country,city,isp,org,proxy,hosting,lat,lon,query"
        req = urllib.request.urlopen(url, timeout=5)
        data = json.loads(req.read().decode("utf-8"))

        if data.get("status") == "success":
            kota = data.get("city", "Unknown")
            negara = data.get("country", "Unknown")
            isp = data.get("isp") or data.get("org") or "Unknown ISP"
            is_proxy = data.get("proxy", False)
            is_hosting = data.get("hosting", False)

            if is_proxy or is_hosting:
                status = "Terdeteksi VPN / Proxy / Hosting"
            else:
                status = "IP Asli (Residensial/Seluler)"

            return {
                "ip": data.get("query", ip_address),
                "lokasi": f"{kota}, {negara}",
                "isp": isp,
                "status_keamanan": status,
                "lat": data.get("lat", 0.0),
                "lon": data.get("lon", 0.0)
            }
    except Exception:
        pass

    return {
        "ip": ip_address,
        "lokasi": "Tidak Diketahui",
        "isp": "Gagal Lookup",
        "status_keamanan": "Tidak Terverifikasi",
        "lat": 0.0,
        "lon": 0.0
    }
