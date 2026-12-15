# Nexus OSINT + AI Edge Server (v2.0 Final)

Production-ready portable OSINT, Honeypot & AI-powered Cybersecurity Edge Server built with Python, Flask, SQLite, Leaflet.js, Telegram Bot API, and Gemini API — optimized for Android (Termux).

## Architecture & Modules
- Honeypot & Silent Profiler (server.py, templates/decoy.html): Captures public visitors IP, geolocation, ISP, VPN/Proxy status, coordinates, and User-Agent silently while isolating the SOC dashboard behind /admin.
- Geo-IP Intelligence & Dark Map (osint_ip.py, Leaflet.js): Plots tracked visitor coordinates on an interactive CartoDB Dark Matter map with risk-coded markers.
- Target Recon (osint_recon.py): Indonesian HLR mobile operator lookup, digit validation, and automated Google Dorking / cross-platform username reconnaissance.
- AI Security Analyst (ai_auditor.py): Automated threat intelligence and behavioral anomaly auditing powered by Gemini API.
- Real-Time Telegram Alerts (telegram_alert.py): Asynchronous background notifications pushed directly to Telegram on every capture event.
- Intelligence Export: One-click .csv and .json log downloads.
- 1-Click Edge Launcher (start.sh): Automated Flask background daemon, wake-lock management, and auto-reconnecting Pinggy SSH tunnel.

## Quick Start
Jalankan: bash start.sh
Akses halaman umpan di / dan login ke dashboard SOC di /admin.
