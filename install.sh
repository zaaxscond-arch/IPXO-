#!/bin/bash

# IPXO Installer
# Developer: zaax

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║                                                           ║"
echo "║   ██╗██████╗ ██╗  ██╗ ██████╗                           ║"
echo "║   ██║██╔══██╗╚██╗██╔╝██╔═══██╗                          ║"
echo "║   ██║██████╔╝ ╚███╔╝ ██║   ██║                          ║"
echo "║   ██║██╔═══╝  ██╔██╗ ██║   ██║                          ║"
echo "║   ██║██║     ██╔╝ ██╗╚██████╔╝                          ║"
echo "║   ╚═╝╚═╝     ╚═╝  ╚═╝ ╚═════╝                           ║"
echo "║                                                           ║"
echo "║            IPXO INSTALLER v2.0                           ║"
echo "║            Developer: zaax                               ║"
echo "╚═══════════════════════════════════════════════════════════╝"

echo ""
echo "[*] Installing IPXO..."

# Install Python dependencies
echo "[*] Installing dependencies..."
pip install -r requirements.txt

# Create files if not exist
echo "[*] Creating configuration files..."
touch ipxo_history.txt

if [ ! -f proxies.txt ]; then
    echo "http://proxy1.example.com:8080" > proxies.txt
    echo "http://proxy2.example.com:8080" >> proxies.txt
    echo "socks5://proxy3.example.com:1080" >> proxies.txt
fi

echo ""
echo "[✓] IPXO installed successfully!"
echo ""
echo "To start: python ipxo.py"
echo ""
echo "Developer: zaax"
