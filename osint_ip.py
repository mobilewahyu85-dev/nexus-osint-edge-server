import requests

def lacak_ip(ip_address):
    target = "" if ip_address in ["127.0.0.1", "localhost"] else ip_address
    url = f"http://ip-api.com/json/{target}?fields=status,country,city,isp,proxy,hosting,query"
    try:
        res = requests.get(url, timeout=5).json()
        if res.get("status") == "success":
            status_vpn = "VPN/PROXY" if (res.get("proxy") or res.get("hosting")) else "IP Asli"
            return {
                "ip": res.get("query", ip_address),
                "lokasi": f"{res.get('city', '-')}, {res.get('country', '-')}",
                "isp": res.get("isp", "-"),
                "status_keamanan": status_vpn
            }
    except Exception:
        pass
    return {
        "ip": ip_address,
        "lokasi": "Tidak diketahui",
        "isp": "-",
        "status_keamanan": "Unknown"
    }
