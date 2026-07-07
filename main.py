#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import time
import logging
import sys
import os
from colorama import Fore, Style, init
from core.auth import ShopeeAuth
from core.flashsale import FlashsaleBot
from core.checker import StockChecker
from core.utils import setup_logging, save_session, load_session

init(autoreset=True)

class ShopeeAutoOrder:
    def __init__(self):
        setup_logging('logs/bot.log')
        self.logger = logging.getLogger(__name__)
        self.session_file = 'session/session.json'
        
        # Banner
        self.print_banner()
        
        # Load atau minta input
        self.config = self.get_or_load_config()
        
        # Init bot
        self.auth = ShopeeAuth(self.config['cookie'])
        self.bot = FlashsaleBot(self.auth)
        self.checker = StockChecker(self.config['product_url'])
        
    def print_banner(self):
        print(Fore.CYAN + """
        ╔══════════════════════════════════════════════════╗
        ║     SHOPEE FLASHSALE AUTO ORDER BOT v3.0       ║
        ║          INTERACTIVE TERMUX EDITION            ║
        ║           Created by Neko X                     ║
        ╚══════════════════════════════════════════════════╝
        """)
        
    def get_or_load_config(self):
        # Cek apakah ada session tersimpan
        if os.path.exists(self.session_file):
            print(Fore.YELLOW + "[*] Session file ditemukan. Load konfigurasi? (y/n)")
            choice = input(Fore.WHITE + "> ").lower()
            if choice == 'y':
                session = load_session(self.session_file)
                if session:
                    print(Fore.GREEN + "[✓] Session loaded!")
                    return session
        
        # Minta input dari user
        print(Fore.CYAN + "\n" + "="*50)
        print(Fore.CYAN + "[*] MASUKKAN KONFIGURASI BARU")
        print(Fore.CYAN + "="*50 + "\n")
        
        # Input cookie
        print(Fore.YELLOW + "[?] Masukkan cookie Shopee:")
        print(Fore.WHITE + "    Format: SPC_F=xxx; SPC_SI=yyy; SPC_ST=zzz; SPC_U=aaa")
        print(Fore.WHITE + "    (Copy dari browser DevTools > Application > Cookies)")
        cookie = input(Fore.GREEN + "\n>> ").strip()
        
        # Input product URL
        print(Fore.YELLOW + "\n[?] Masukkan URL produk flashsale:")
        print(Fore.WHITE + "    Contoh: https://shopee.co.id/product/1234567890/")
        product_url = input(Fore.GREEN + ">> ").strip()
        
        # Input address ID
        print(Fore.YELLOW + "\n[?] Masukkan Address ID:")
        print(Fore.WHITE + "    Contoh: 123456789")
        print(Fore.WHITE + "    (Dapat dari URL alamat: https://shopee.co.id/address/123456789/)")
        address_id = input(Fore.GREEN + ">> ").strip()
        try:
            address_id = int(address_id)
        except:
            print(Fore.RED + "[!] Address ID harus angka! Pakai 0 sebagai default.")
            address_id = 0
        
        # Input payment method
        print(Fore.YELLOW + "\n[?] Pilih metode pembayaran:")
        print(Fore.WHITE + "    [1] COD (Bayar di Tempat)")
        print(Fore.WHITE + "    [2] ShopeePay")
        payment_choice = input(Fore.GREEN + ">> ").strip()
        payment_method = "COD" if payment_choice == "1" else "ShopeePay"
        print(Fore.GREEN + f"    → Metode: {payment_method}")
        
        # Input check interval
        print(Fore.YELLOW + "\n[?] Interval pengecekan (detik):")
        print(Fore.WHITE + "    Rekomendasi: 0.1 - 0.5")
        print(Fore.WHITE + "    Default: 0.3 (300ms)")
        interval = input(Fore.GREEN + ">> ").strip()
        try:
            check_interval = float(interval)
        except:
            check_interval = 0.3
        print(Fore.GREEN + f"    → Interval: {check_interval}s")
            
        # Input max retry
        print(Fore.YELLOW + "\n[?] Maksimal percobaan:")
        print(Fore.WHITE + "    Default: 20")
        retry = input(Fore.GREEN + ">> ").strip()
        try:
            max_retry = int(retry)
        except:
            max_retry = 20
        print(Fore.GREEN + f"    → Max retry: {max_retry}x")
            
        # Simpan config
        config = {
            "cookie": cookie,
            "product_url": product_url,
            "address_id": address_id,
            "payment_method": payment_method,
            "check_interval": check_interval,
            "max_retry": max_retry,
            "shopee_pay_balance": 0
        }
        
        # Simpan session
        save_session(self.session_file, config)
        print(Fore.GREEN + "\n[✓] Konfigurasi tersimpan di session/session.json")
        
        return config
        
    def run(self):
        print(Fore.CYAN + "\n" + "="*50)
        print(Fore.CYAN + "[*] MEMULAI BOT...")
        print(Fore.CYAN + "="*50 + "\n")
        
        # Validate session
        print(Fore.YELLOW + "[*] Validasi session...")
        if not self.auth.validate_session():
            self.logger.error("Session expired! Cookie tidak valid.")
            print(Fore.RED + "[✗] Cookie tidak valid!")
            print(Fore.YELLOW + "[*] Hapus session/session.json dan jalankan ulang.")
            sys.exit(1)
        
        print(Fore.GREEN + "[✓] Session valid!")
        
        # Get product info
        print(Fore.YELLOW + "[*] Mengambil info produk...")
        product_info = self.checker.get_product_info()
        if not product_info:
            self.logger.error("Gagal ambil info produk.")
            print(Fore.RED + "[✗] Gagal ambil info produk. Cek URL atau koneksi.")
            sys.exit(1)
            
        print(Fore.CYAN + "\n" + "="*50)
        print(Fore.CYAN + "[*] INFO PRODUK")
        print(Fore.CYAN + "="*50)
        print(Fore.WHITE + f"  Nama        : {product_info['name']}")
        print(Fore.WHITE + f"  Harga Normal: Rp {product_info['price']:,}")
        print(Fore.WHITE + f"  Stok        : {product_info['stock']}")
        print(Fore.WHITE + f"  Harga Flash : Rp {product_info['flashsale_price']:,}")
        print(Fore.WHITE + f"  Stok Flash  : {product_info['flashsale_stock']}")
        print(Fore.CYAN + "="*50 + "\n")
        
        print(Fore.YELLOW + "[*] Menunggu flashsale dimulai...")
        print(Fore.YELLOW + "[*] Tekan Ctrl+C untuk berhenti\n")
        
        retry_count = 0
        last_status = ""
        
        while retry_count < self.config['max_retry']:
            try:
                # Cek flashsale
                if self.checker.is_flashsale_active():
                    print(Fore.GREEN + "\n[✓] FLASHSALE AKTIF! Melakukan checkout...")
                    
                    result = self.bot.checkout(
                        self.config['address_id'],
                        self.config['payment_method']
                    )
                    
                    if result['success']:
                        print(Fore.GREEN + "\n" + "="*50)
                        print(Fore.GREEN + "[✓] ORDER SUKSES!")
                        print(Fore.GREEN + f"[✓] Order ID: {result['order_id']}")
                        print(Fore.GREEN + "="*50)
                        self.logger.info(f"Order success: {result['order_id']}")
                        print(Fore.CYAN + "\n[*] Bot selesai. Order berhasil ditempatkan!")
                        break
                    else:
                        print(Fore.RED + f"\n[✗] Checkout gagal: {result['message']}")
                        self.logger.warning(f"Checkout failed: {result['message']}")
                        print(Fore.YELLOW + "[*] Mencoba ulang dalam 2 detik...")
                        time.sleep(2)
                else:
                    # Tampilkan progress dengan animasi
                    progress = f"[*] Menunggu flashsale... ({retry_count+1}/{self.config['max_retry']})"
                    if progress != last_status:
                        print(Fore.YELLOW + progress)
                        last_status = progress
                    
                time.sleep(self.config['check_interval'])
                retry_count += 1
                
            except KeyboardInterrupt:
                print(Fore.YELLOW + "\n\n[*] Bot dihentikan oleh user.")
                sys.exit(0)
            except Exception as e:
                self.logger.error(f"Error: {str(e)}")
                print(Fore.RED + f"[!] Error: {str(e)}")
                time.sleep(2)
                retry_count += 1
                
        if retry_count >= self.config['max_retry']:
            print(Fore.RED + "\n" + "="*50)
            print(Fore.RED + "[✗] Max retry reached. Bot stop.")
            print(Fore.RED + "="*50)
            self.logger.error("Max retry reached.")
            
        print(Fore.CYAN + "\n[*] Bot selesai.")

if __name__ == "__main__":
    bot = ShopeeAutoOrder()
    bot.run()