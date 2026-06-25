#!/usr/bin/python
"""
Praktikum 4: Menginspeksi Antarmuka Jaringan
Modifikasi: Mengganti 'netifaces' (yang butuh C++ Build Tools) ke 'psutil' (lebih kompatibel).
Tambahan Fitur: Deteksi status antarmuka (UP/DOWN)
"""

import socket
import os
import sys

# [PERBEDAAN]: Mengganti import 'netifaces' menjadi 'psutil' agar tidak perlu kompilasi C++
try:
    import psutil  
except ImportError:
    print("Modul 'psutil' tidak ditemukan!")
    print("Silakan install dengan: python -m pip install psutil")
    sys.exit(1)


def get_hostinfo() -> tuple[str, str]:
    host_name = socket.gethostname()  
    try:
        ip_address = socket.gethostbyname(host_name)
    except Exception:
        ip_address = '127.0.0.1'
    return host_name, ip_address


# [PERBEDAAN]: Menghapus fungsi list_interfaces() dan get_interface_details() terpisah.
# [PERBEDAAN]: Menggantinya dengan satu fungsi terpadu yang lebih efisien di bawah.
def show_detailed_interfaces() -> None:
    """Mencetak detail tiap antarmuka jaringan."""
    
    # [PERBEDAAN]: Menggunakan psutil.net_if_addrs() untuk mengambil data interface
    if_addrs = psutil.net_if_addrs()
    
    # [FITUR TAMBAHAN]: Mengambil data status fisik/logis dari semua antarmuka
    if_stats = psutil.net_if_stats()
    
    # [PERBEDAAN]: Melakukan looping langsung ke items() dari hasil psutil
    for ifname, addrs in if_addrs.items():
        info = {
            'ip': 'Tidak tersedia', 
            'netmask': 'Tidak tersedia', 
            'mac': 'Tidak tersedia',
            'status': 'Tidak diketahui' # [FITUR TAMBAHAN]: Default value untuk status
        }
        
        # [FITUR TAMBAHAN]: Mengecek status antarmuka (apakah menyala/terhubung atau mati)
        if ifname in if_stats:
            info['status'] = "UP (Aktif)" if if_stats[ifname].isup else "DOWN (Mati)"
        
        # [PERBEDAAN]: Iterasi di dalam tiap interface untuk memilah tipe data
        for addr in addrs:
            # [PERBEDAAN]: Deteksi IPv4 menggunakan socket.AF_INET (standar library)
            if addr.family == socket.AF_INET:
                info['ip'] = addr.address
                info['netmask'] = addr.netmask
            
            # [PERBEDAAN]: Deteksi MAC menggunakan getattr(psutil, 'AF_LINK', -1)
            elif addr.family == getattr(psutil, 'AF_LINK', -1):
                info['mac'] = addr.address

        # [PERBEDAAN]: Format cetak yang lebih rapi dibanding kode awal.
        # [FITUR TAMBAHAN]: Menampilkan baris Status di output terminal.
        print(f"[*] Antarmuka : {ifname}")
        print(f"    - Status  : {info['status']}")
        print(f"    - MAC Addr: {info['mac']}")
        print(f"    - IPv4    : {info['ip']}")
        print(f"    - Netmask : {info['netmask']}\n")


def main() -> None:
    host, ip = get_hostinfo()
    print("=" * 45)
    print("INFORMASI HOST UTAMA")
    print("=" * 45)
    print(f"{'Nama Host':<12}: {host}")
    print(f"{'IP Utama':<12}: {ip}\n")

    print("=" * 45)
    print("DETAIL ANTARMUKA JARINGAN (NETWORK INTERFACES)")
    print("=" * 45)
    
    # [PERBEDAAN]: Cukup memanggil fungsi terpadu ini saja.
    show_detailed_interfaces()
    print("=" * 45)


if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        print(f'\nTerjadi Kesalahan Kritis: {e}')
        sys.exit(1)