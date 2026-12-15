# Nexus OSINT + AI Edge Server

Modular OSINT & AI-powered Cybersecurity Edge Server built with Python, Flask, SQLite, and Gemini API — designed to run lightweight on Android (Termux).

## Features
- **Target Recon (`osint_recon.py`)**: Indonesian HLR mobile operator identification, digit validation, and automated Google Dorking / cross-platform username reconnaissance.
- **IP & Network Intelligence (`osint_ip.py`)**: Real-time visitor IP, geolocation, ISP, and VPN/Proxy/Hosting detection logged into SQLite.
- **AI Security Analyst (`ai_auditor.py`)**: Automated threat intelligence and anomaly auditing powered by Gemini API with Markdown rendering.

## Stack
- **Backend**: Python 3, Flask, SQLite3
- **Frontend**: HTML5, CSS3, Marked.js
- **Environment**: Termux (Android) & Pinggy SSH Tunneling
