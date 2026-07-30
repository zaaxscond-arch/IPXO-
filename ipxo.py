#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import time
import json
import random
import socket
import requests
import subprocess
import threading
from datetime import datetime
from colorama import init, Fore, Style

init(autoreset=True)

VERSION = "2.0"
TOOL_NAME = "IPXO"

BANNER = f"""
{Fore.RED}╔══════════════════════════════════════════════════════════════════╗
{Fore.RED}║                                                                  ║
{Fore.RED}║   {Fore.YELLOW}██╗██████╗ ██╗  ██╗ ██████╗  ██████╗              {Fore.RED}║
{Fore.RED}║   {Fore.YELLOW}██║██╔══██╗╚██╗██╔╝██╔═══██╗██╔═══██╗             {Fore.RED}║
{Fore.RED}║   {Fore.YELLOW}██║██████╔╝ ╚███╔╝ ██║   ██║██║   ██║             {Fore.RED}║
{Fore.RED}║   {Fore.YELLOW}██║██╔═══╝  ██╔██╗ ██║   ██║██║   ██║             {Fore.RED}║
{Fore.RED}║   {Fore.YELLOW}██║██║     ██╔╝ ██╗╚██████╔╝╚██████╔╝             {Fore.RED}║
{Fore.RED}║   {Fore.YELLOW}╚═╝╚═╝     ╚═╝  ╚═╝ ╚═════╝  ╚═════╝              {Fore.RED}║
{Fore.RED}║                                                                  ║
{Fore.RED}║   {Fore.GREEN}┌─────────────────────────────────────────────────────┐{Fore.RED}          ║
{Fore.RED}║   {Fore.GREEN}│  {Fore.WHITE}{TOOL_NAME} — AUTO IP CHANGER {Fore.YELLOW}v{VERSION}{Fore.GREEN}              │{Fore.RED}          ║
{Fore.RED}║   {Fore.GREEN}│  {Fore.WHITE}Dev: {Fore.CYAN}1. Zaax  |  2. CompanyStore{Fore.GREEN}          │{Fore.RED}          ║
{Fore.RED}║   {Fore.GREEN}│  {Fore.WHITE}Status: {Fore.GREEN}READY{Fore.GREEN}                              │{Fore.RED}          ║
{Fore.RED}║   {Fore.GREEN}└─────────────────────────────────────────────────────┘{Fore.RED}          ║
{Fore.RED}║                                                                  ║
{Fore.RED}║   {Fore.YELLOW}"Change IP. Auto. Random. Fast."{Fore.RED}                         ║
{Fore.RED}║                                                                  ║
{Fore.RED}╚══════════════════════════════════════════════════════════════════╝
{Fore.RESET}
"""

# ==================== KONFIGURASI ====================
CONFIG_FILE = "ipxo_config.json"
HISTORY_FILE = "ipxo_history.txt"

# ==================== PROXY MANAGER ====================
class ProxyManager:
    def __init__(self):
        self.proxies = []
        self.current_index = 0
    
    def load_proxies(self, file_path="proxies.txt"):
        try:
            with open(file_path, 'r') as f:
                self.proxies = [line.strip() for line in f if line.strip()]
            return len(self.proxies)
        except:
            # Create default proxies
            self.proxies = [
                "http://proxy1.example.com:8080",
                "http://proxy2.example.com:8080",
                "http://proxy3.example.com:8080",
                "socks5://proxy4.example.com:1080",
                "socks5://proxy5.example.com:1080"
            ]
            with open(file_path, 'w') as f:
                f.write('\n'.join(self.proxies))
            return len(self.proxies)
    
    def get_random_proxy(self):
        if not self.proxies:
            return None
        return random.choice(self.proxies)
    
    def get_next_proxy(self):
        if not self.proxies:
            return None
        proxy = self.proxies[self.current_index]
        self.current_index = (self.current_index + 1) % len(self.proxies)
        return proxy
    
    def add_proxy(self, proxy):
        self.proxies.append(proxy)
        with open("proxies.txt", 'a') as f:
            f.write(f"{proxy}\n")
        return True
    
    def remove_proxy(self, index):
        if 0 <= index < len(self.proxies):
            del self.proxies[index]
            with open("proxies.txt", 'w') as f:
                f.write('\n'.join(self.proxies))
            return True
        return False

# ==================== IP CHANGER ====================
class IPChanger:
    def __init__(self):
        self.proxy_manager = ProxyManager()
        self.current_ip = None
        self.ip_history = []
        self.config = self.load_config()
        self.dev = self.config.get('dev', 'zaax')
    
    def load_config(self):
        default = {
            "dev": "zaax",
            "auto_change": False,
            "change_interval": 60,
            "random_mode": True,
            "proxy_file": "proxies.txt",
            "check_ip_interval": 10
        }
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            with open(CONFIG_FILE, 'w') as f:
                json.dump(default, f, indent=4)
            return default
    
    def save_config(self):
        with open(CONFIG_FILE, 'w') as f:
            json.dump(self.config, f, indent=4)
    
    def get_current_ip(self):
        """Dapatkan IP saat ini"""
        try:
            response = requests.get('https://api.ipify.org?format=json', timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('ip')
        except:
            pass
        
        try:
            response = requests.get('http://ip-api.com/json/', timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data.get('query')
        except:
            pass
        
        try:
            hostname = socket.gethostname()
            return socket.gethostbyname(hostname)
        except:
            pass
        
        return "127.0.0.1"
    
    def get_ip_info(self, ip=None):
        """Dapatkan info IP"""
        if not ip:
            ip = self.get_current_ip()
        
        try:
            response = requests.get(f'http://ip-api.com/json/{ip}', timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    return {
                        'ip': ip,
                        'country': data.get('country', 'Unknown'),
                        'city': data.get('city', 'Unknown'),
                        'region': data.get('regionName', 'Unknown'),
                        'isp': data.get('isp', 'Unknown'),
                        'org': data.get('org', 'Unknown'),
                        'timezone': data.get('timezone', 'Unknown'),
                        'lat': data.get('lat', 0),
                        'lon': data.get('lon', 0),
                        'as': data.get('as', 'Unknown')
                    }
            return {'ip': ip, 'error': 'Gagal mendapatkan info'}
        except:
            return {'ip': ip, 'error': 'Gagal koneksi'}
    
    def change_ip(self, proxy=None):
        """Ganti IP menggunakan proxy"""
        try:
            if not proxy:
                if self.config.get('random_mode', True):
                    proxy = self.proxy_manager.get_random_proxy()
                else:
                    proxy = self.proxy_manager.get_next_proxy()
            
            if not proxy:
                return {'success': False, 'error': 'Tidak ada proxy tersedia'}
            
            # Test proxy
            proxies = {
                'http': proxy,
                'https': proxy
            }
            
            response = requests.get('https://api.ipify.org?format=json', 
                                   proxies=proxies, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                new_ip = data.get('ip')
                
                if new_ip and new_ip != self.current_ip:
                    self.current_ip = new_ip
                    self.ip_history.append({
                        'ip': new_ip,
                        'proxy': proxy,
                        'time': datetime.now().isoformat()
                    })
                    
                    # Save history
                    self.save_history(new_ip, proxy)
                    
                    return {
                        'success': True,
                        'ip': new_ip,
                        'proxy': proxy,
                        'message': f'IP berhasil diganti ke {new_ip}'
                    }
            
            return {'success': False, 'error': 'Gagal mengganti IP'}
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def change_ip_auto(self):
        """Auto change IP dengan interval"""
        if not self.config.get('auto_change', False):
            return {'success': False, 'error': 'Auto change tidak aktif'}
        
        interval = self.config.get('change_interval', 60)
        
        while self.config.get('auto_change', False):
            result = self.change_ip()
            if result['success']:
                print(f"{Fore.GREEN}[✓] IP changed: {result['ip']}")
            else:
                print(f"{Fore.RED}[✗] Failed: {result.get('error', 'Unknown error')}")
            
            time.sleep(interval)
        
        return {'success': True, 'message': 'Auto change stopped'}
    
    def save_history(self, ip, proxy):
        try:
            with open(HISTORY_FILE, 'a') as f:
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"[{timestamp}] IP: {ip} | Proxy: {proxy}\n")
        except:
            pass
    
    def get_history(self, limit=20):
        try:
            with open(HISTORY_FILE, 'r') as f:
                lines = f.readlines()
                return lines[-limit:]
        except:
            return []

# ==================== MENU ====================
class IPXO:
    def __init__(self):
        self.changer = IPChanger()
        self.running = True
        self.auto_thread = None
    
    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')
    
    def show_banner(self):
        self.clear_screen()
        print(BANNER)
    
    def show_menu(self):
        self.show_banner()
        
        current_ip = self.changer.get_current_ip()
        ip_info = self.changer.get_ip_info(current_ip)
        
        print(f"""
{Fore.CYAN}┌─────────────────────────────────────────────────────┐
{Fore.CYAN}│  {Fore.GREEN}IPXO — AUTO IP CHANGER{Fore.CYAN}                       │
{Fore.CYAN}├─────────────────────────────────────────────────────┤
{Fore.CYAN}│  {Fore.WHITE}Current IP   : {Fore.YELLOW}{current_ip}
{Fore.CYAN}│  {Fore.WHITE}Country      : {Fore.CYAN}{ip_info.get('country', 'Unknown')}
{Fore.CYAN}│  {Fore.WHITE}City         : {Fore.CYAN}{ip_info.get('city', 'Unknown')}
{Fore.CYAN}│  {Fore.WHITE}ISP          : {Fore.CYAN}{ip_info.get('isp', 'Unknown')}
{Fore.CYAN}│  {Fore.WHITE}Developer    : {Fore.CYAN}{self.changer.dev}
{Fore.CYAN}├─────────────────────────────────────────────────────┤
{Fore.GREEN}│  {Fore.WHITE}[1] {Fore.YELLOW}GANTI IP SEKARANG{Fore.CYAN}                         │
{Fore.GREEN}│  {Fore.WHITE}[2] {Fore.YELLOW}GANTI IP ACAR{Fore.CYAN}                             │
{Fore.GREEN}│  {Fore.WHITE}[3] {Fore.YELLOW}AUTO CHANGE (ON/OFF){Fore.CYAN}                     │
{Fore.GREEN}│  {Fore.WHITE}[4] {Fore.YELLOW}KONFIGURASI{Fore.CYAN}                             │
{Fore.GREEN}│  {Fore.WHITE}[5] {Fore.YELLOW}KELOLA PROXY{Fore.CYAN}                            │
{Fore.GREEN}│  {Fore.WHITE}[6] {Fore.YELLOW}LIHAT HISTORY{Fore.CYAN}                           │
{Fore.GREEN}│  {Fore.WHITE}[7] {Fore.YELLOW}INFO IP{Fore.CYAN}                                 │
{Fore.GREEN}│  {Fore.WHITE}[8] {Fore.YELLOW}GANTI DEVELOPER{Fore.CYAN}                         │
{Fore.GREEN}│  {Fore.WHITE}[0] {Fore.RED}EXIT{Fore.CYAN}                                      │
{Fore.CYAN}└─────────────────────────────────────────────────────┘
        """)
        
        choice = input(f"{Fore.YELLOW}[>] Pilih angka: {Fore.WHITE}")
        return choice.strip()
    
    def change_ip_now(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}[*] Mengganti IP...")
        
        result = self.changer.change_ip()
        
        if result['success']:
            print(f"\n{Fore.GREEN}╔═══════════════════════════════════════════════╗")
            print(f"{Fore.GREEN}║  {Fore.WHITE}IP BERHASIL DIGANTI{Fore.GREEN}                         ║")
            print(f"{Fore.GREEN}╠═══════════════════════════════════════════════╣")
            print(f"{Fore.GREEN}║  {Fore.WHITE}IP Baru  : {Fore.YELLOW}{result['ip']}")
            print(f"{Fore.GREEN}║  {Fore.WHITE}Proxy    : {Fore.CYAN}{result['proxy']}")
            print(f"{Fore.GREEN}╚═══════════════════════════════════════════════╝{Fore.RESET}")
        else:
            print(f"\n{Fore.RED}[!] Gagal: {result.get('error', 'Unknown error')}")
        
        input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
    
    def change_ip_random(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}[*] Mencari proxy acak...")
        
        # Get random proxy
        proxy = self.changer.proxy_manager.get_random_proxy()
        if not proxy:
            print(f"{Fore.RED}[!] Tidak ada proxy tersedia")
            input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
            return
        
        print(f"{Fore.CYAN}[*] Proxy: {proxy}")
        print(f"{Fore.CYAN}[*] Mengganti IP...")
        
        result = self.changer.change_ip(proxy)
        
        if result['success']:
            print(f"\n{Fore.GREEN}╔═══════════════════════════════════════════════╗")
            print(f"{Fore.GREEN}║  {Fore.WHITE}IP BERHASIL DIGANTI (ACAK){Fore.GREEN}                     ║")
            print(f"{Fore.GREEN}╠═══════════════════════════════════════════════╣")
            print(f"{Fore.GREEN}║  {Fore.WHITE}IP Baru  : {Fore.YELLOW}{result['ip']}")
            print(f"{Fore.GREEN}║  {Fore.WHITE}Proxy    : {Fore.CYAN}{result['proxy']}")
            print(f"{Fore.GREEN}╚═══════════════════════════════════════════════╝{Fore.RESET}")
        else:
            print(f"\n{Fore.RED}[!] Gagal: {result.get('error', 'Unknown error')}")
        
        input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
    
    def toggle_auto(self):
        self.show_banner()
        current = self.changer.config.get('auto_change', False)
        
        print(f"\n{Fore.CYAN}[*] Auto Change: {Fore.GREEN if current else Fore.RED}{current}")
        
        if current:
            self.changer.config['auto_change'] = False
            self.changer.save_config()
            print(f"{Fore.YELLOW}[!] Auto change dimatikan")
        else:
            interval = input(f"{Fore.WHITE}[>] Interval (detik, default 60): {Fore.YELLOW}").strip() or "60"
            self.changer.config['auto_change'] = True
            self.changer.config['change_interval'] = int(interval)
            self.changer.save_config()
            print(f"{Fore.GREEN}[✓] Auto change diaktifkan (interval {interval}s)")
            
            # Start auto thread
            if self.auto_thread is None or not self.auto_thread.is_alive():
                self.auto_thread = threading.Thread(target=self.changer.change_ip_auto)
                self.auto_thread.daemon = True
                self.auto_thread.start()
        
        input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
    
    def show_config(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}┌─────────────────────────────────────────────────────┐")
        print(f"{Fore.CYAN}│  {Fore.YELLOW}KONFIGURASI{Fore.CYAN}                                   │")
        print(f"{Fore.CYAN}└─────────────────────────────────────────────────────┘\n")
        
        print(f"{Fore.WHITE}Developer      : {Fore.CYAN}{self.changer.config.get('dev', 'zaax')}")
        print(f"{Fore.WHITE}Auto Change    : {Fore.GREEN if self.changer.config.get('auto_change', False) else Fore.RED}{self.changer.config.get('auto_change', False)}")
        print(f"{Fore.WHITE}Interval       : {Fore.CYAN}{self.changer.config.get('change_interval', 60)}s")
        print(f"{Fore.WHITE}Random Mode    : {Fore.GREEN if self.changer.config.get('random_mode', True) else Fore.RED}{self.changer.config.get('random_mode', True)}")
        print(f"{Fore.WHITE}Proxy File     : {Fore.CYAN}{self.changer.config.get('proxy_file', 'proxies.txt')}")
        print(f"{Fore.WHITE}Total Proxy    : {Fore.CYAN}{len(self.changer.proxy_manager.proxies)}")
        
        print(f"\n{Fore.YELLOW}[1] Ubah Random Mode")
        print(f"{Fore.YELLOW}[2] Ubah Interval")
        print(f"{Fore.YELLOW}[0] Kembali")
        
        choice = input(f"\n{Fore.YELLOW}[>] Pilih: {Fore.WHITE}")
        
        if choice == '1':
            current = self.changer.config.get('random_mode', True)
            self.changer.config['random_mode'] = not current
            self.changer.save_config()
            print(f"{Fore.GREEN}[✓] Random mode: {not current}")
            time.sleep(1)
        elif choice == '2':
            val = int(input(f"{Fore.WHITE}Interval (detik): {Fore.YELLOW}").strip() or "60")
            self.changer.config['change_interval'] = val
            self.changer.save_config()
            print(f"{Fore.GREEN}[✓] Interval: {val}s")
            time.sleep(1)
    
    def manage_proxy(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}┌─────────────────────────────────────────────────────┐")
        print(f"{Fore.CYAN}│  {Fore.YELLOW}KELOLA PROXY{Fore.CYAN}                                  │")
        print(f"{Fore.CYAN}└─────────────────────────────────────────────────────┘\n")
        
        proxies = self.changer.proxy_manager.proxies
        
        print(f"{Fore.WHITE}Total Proxy: {Fore.CYAN}{len(proxies)}")
        print(f"\n{Fore.WHITE}Daftar Proxy:")
        for i, proxy in enumerate(proxies[:20], 1):
            print(f"  {Fore.CYAN}{i}. {proxy}")
        
        if len(proxies) > 20:
            print(f"  {Fore.YELLOW}... dan {len(proxies)-20} lainnya")
        
        print(f"\n{Fore.YELLOW}[1] Tambah Proxy")
        print(f"{Fore.YELLOW}[2] Hapus Proxy")
        print(f"{Fore.YELLOW}[3] Refresh Proxy")
        print(f"{Fore.YELLOW}[0] Kembali")
        
        choice = input(f"\n{Fore.YELLOW}[>] Pilih: {Fore.WHITE}")
        
        if choice == '1':
            proxy = input(f"{Fore.WHITE}Proxy (format: protocol://host:port): {Fore.YELLOW}").strip()
            if proxy:
                self.changer.proxy_manager.add_proxy(proxy)
                print(f"{Fore.GREEN}[✓] Proxy ditambahkan")
            time.sleep(1)
        elif choice == '2':
            idx = int(input(f"{Fore.WHITE}Nomor proxy: {Fore.YELLOW}").strip())
            if self.changer.proxy_manager.remove_proxy(idx-1):
                print(f"{Fore.GREEN}[✓] Proxy dihapus")
            else:
                print(f"{Fore.RED}[!] Gagal hapus proxy")
            time.sleep(1)
        elif choice == '3':
            self.changer.proxy_manager.load_proxies()
            print(f"{Fore.GREEN}[✓] Proxy direfresh ({len(self.changer.proxy_manager.proxies)})")
            time.sleep(1)
    
    def show_history(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}┌─────────────────────────────────────────────────────┐")
        print(f"{Fore.CYAN}│  {Fore.YELLOW}HISTORY IP{Fore.CYAN}                                   │")
        print(f"{Fore.CYAN}└─────────────────────────────────────────────────────┘\n")
        
        history = self.changer.get_history(50)
        
        if history:
            for line in history:
                print(f"{Fore.WHITE}{line.strip()}")
        else:
            print(f"{Fore.YELLOW}[!] Belum ada history")
        
        input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
    
    def show_ip_info(self):
        self.show_banner()
        
        current_ip = self.changer.get_current_ip()
        info = self.changer.get_ip_info(current_ip)
        
        print(f"\n{Fore.CYAN}┌─────────────────────────────────────────────────────┐")
        print(f"{Fore.CYAN}│  {Fore.YELLOW}INFO IP{Fore.CYAN}                                     │")
        print(f"{Fore.CYAN}└─────────────────────────────────────────────────────┘\n")
        
        print(f"{Fore.WHITE}IP        : {Fore.YELLOW}{info.get('ip', 'Unknown')}")
        print(f"{Fore.WHITE}Country   : {Fore.CYAN}{info.get('country', 'Unknown')}")
        print(f"{Fore.WHITE}City      : {Fore.CYAN}{info.get('city', 'Unknown')}")
        print(f"{Fore.WHITE}Region    : {Fore.CYAN}{info.get('region', 'Unknown')}")
        print(f"{Fore.WHITE}ISP       : {Fore.CYAN}{info.get('isp', 'Unknown')}")
        print(f"{Fore.WHITE}Org       : {Fore.CYAN}{info.get('org', 'Unknown')}")
        print(f"{Fore.WHITE}Timezone  : {Fore.CYAN}{info.get('timezone', 'Unknown')}")
        print(f"{Fore.WHITE}AS        : {Fore.CYAN}{info.get('as', 'Unknown')}")
        print(f"{Fore.WHITE}Lat/Lon   : {Fore.CYAN}{info.get('lat', 0)}, {info.get('lon', 0)}")
        
        input(f"\n{Fore.YELLOW}[>] Enter untuk kembali...")
    
    def change_dev(self):
        self.show_banner()
        print(f"\n{Fore.CYAN}┌─────────────────────────────────────────────────────┐")
        print(f"{Fore.CYAN}│  {Fore.YELLOW}GANTI DEVELOPER{Fore.CYAN}                               │")
        print(f"{Fore.CYAN}└─────────────────────────────────────────────────────┘\n")
        
        print(f"{Fore.WHITE}Pilih Developer:")
        print(f"{Fore.GREEN}[1] {Fore.CYAN}Zaax")
        print(f"{Fore.GREEN}[2] {Fore.CYAN}CompanyStore")
        
        choice = input(f"\n{Fore.YELLOW}[>] Pilih (1/2): {Fore.WHITE}")
        
        if choice == '1':
            self.changer.config['dev'] = 'zaax'
            self.changer.dev = 'zaax'
        elif choice == '2':
            self.changer.config['dev'] = 'CompanyStore'
            self.changer.dev = 'CompanyStore'
        else:
            print(f"{Fore.RED}[!] Pilihan salah")
            time.sleep(1)
            return
        
        self.changer.save_config()
        print(f"{Fore.GREEN}[✓] Developer: {self.changer.dev}")
        time.sleep(1)
    
    def run(self):
        while self.running:
            choice = self.show_menu()
            
            if choice == '1':
                self.change_ip_now()
            elif choice == '2':
                self.change_ip_random()
            elif choice == '3':
                self.toggle_auto()
            elif choice == '4':
                self.show_config()
            elif choice == '5':
                self.manage_proxy()
            elif choice == '6':
                self.show_history()
            elif choice == '7':
                self.show_ip_info()
            elif choice == '8':
                self.change_dev()
            elif choice == '0':
                print(f"\n{Fore.GREEN}[*] Thanks for using IPXO!")
                print(f"{Fore.CYAN}[*] Developer: {self.changer.dev}")
                self.running = False
                sys.exit()
            else:
                print(f"{Fore.RED}[!] Pilihan salah!")
                time.sleep(1)

if __name__ == '__main__':
    try:
        app = IPXO()
        app.run()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.RED}[!] Interrupted")
        print(f"{Fore.CYAN}[*] Thanks for using IPXO!")
        print(f"{Fore.CYAN}[*] Developer: zaax")
        sys.exit()
    except Exception as e:
        print(f"{Fore.RED}[!] Error: {e}")
        sys.exit()
