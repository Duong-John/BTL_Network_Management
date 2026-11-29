#!/usr/bin/env python3

# --- IMPORTANT - IMPORTANT - IMPORTANT ---
# This file is in SRV-ZABBIX-96
# Location: ~/netdevops_96/scripts/backup_config_96.py
# After pasting, run: chmod +x ~/netdevops_96/scripts/backup_config_96.py
# --- IMPORTANT - IMPORTANT - IMPORTANT ---
"""
==============================================================================
MON HOC: QUAN TRI MANG (CO3151) - BAI TAP LON 2 (NETDEVOPS)
NHOM 96 (Hang so M = 96)
DANH SACH THANH VIEN:
  1. 2310596 - Nguyen Anh Duong (Nhom truong)
  2. 2311147 - Huynh Duc Huy
  3. 2312271 - Nguyen Trong Nghia
  4. 2311744 - Tran Trung Kien
MUC DICH: Tu dong sao luu running-config cua toan bo 8 thiet bi mang ve
          /backups/Group_96/running-config_[Hostname].cfg
==============================================================================
"""

import argparse
import os
import sys
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

GROUP_ID = "96"
BACKUP_DIR = f"/backups/Group_{GROUP_ID}"
USERNAME = f"admin_{GROUP_ID}"
PASSWORD = f"Pass_{GROUP_ID}@CO3151"
ENABLE_SECRET = f"Pass_{GROUP_ID}@CO3151"

DEVICES = [
    {"name": "WAN-R1-96", "host": "10.96.254.1"},
    {"name": "WAN-R2-96", "host": "10.96.254.2"},
    {"name": "DSW1-96",   "host": "10.96.99.252"},
    {"name": "DSW2-96",   "host": "10.96.99.253"},
    {"name": "ASW1-96",   "host": "10.96.99.11"},
    {"name": "ASW2-96",   "host": "10.96.99.12"},
    {"name": "ASW3-96",   "host": "10.96.99.13"},
    {"name": "ASW4-96",   "host": "10.96.99.14"},
]


def get_device_hostname(conn) -> str:
    """Doc Hostname thuc te cua thiet bi tu running-config."""
    output = conn.send_command("show running-config | include ^hostname").strip()
    for line in output.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "hostname":
            return parts[1]
    return conn.find_prompt().rstrip("#>").strip()


def verify_hostname_ownership(conn, host_ip: str) -> str:
    """Kiem tra Safety Hostname Check truoc khi backup."""
    hostname = get_device_hostname(conn)
    print(f"    -> Hostname doc duoc tu {host_ip}: {hostname}")
    if GROUP_ID not in hostname:
        conn.disconnect()
        print(f"Lỗi: Thiết bị không thuộc sở hữu của Nhóm {GROUP_ID}!")
        sys.exit(1)
    return hostname


def backup_device(host_ip: str) -> bool:
    device_params = {
        "device_type": "cisco_ios",
        "host": host_ip,
        "username": USERNAME,
        "password": PASSWORD,
        "secret": ENABLE_SECRET,
        "timeout": 20,
    }

    print(f"[*] Dang ket noi SSH toi {host_ip} ...")
    try:
        conn = ConnectHandler(**device_params)
        conn.enable()

        # Bat buoc kiem tra Hostname truoc khi lay cau hinh
        hostname = verify_hostname_ownership(conn, host_ip)

        running_cfg = conn.send_command("show running-config", read_timeout=60)
        os.makedirs(BACKUP_DIR, exist_ok=True)
        filepath = os.path.join(BACKUP_DIR, f"running-config_{hostname}.cfg")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(running_cfg)

        conn.disconnect()
        print(f"[+] THANH CONG: Da luu {filepath} ({len(running_cfg)} bytes)")
        return True

    except NetmikoTimeoutException:
        print(f"[!] LOI TIMEOUT: Khong the ket noi toi {host_ip}. Bo qua va tiep tuc...")
        return False
    except NetmikoAuthenticationException:
        print(f"[!] LOI XAC THUC: Sai username/password tren {host_ip}. Bo qua va tiep tuc...")
        return False
    except Exception as exc:
        print(f"[!] LOI KHAC tren {host_ip}: {exc}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Backup running-config Nhom 96")
    parser.add_argument(
        "--ip",
        help="Chi chay backup cho 1 dia chi IP cu the (dung khi kiem thu / negative test)",
    )
    args = parser.parse_args()

    os.makedirs(BACKUP_DIR, exist_ok=True)
    targets = [args.ip] if args.ip else [d["host"] for d in DEVICES]

    print("=" * 72)
    print(f"BAT DAU SAO LUU CAU HINH NHOM {GROUP_ID} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Thu muc luu tru: {BACKUP_DIR}")
    print("=" * 72)

    success = 0
    for ip in targets:
        if backup_device(ip):
            success += 1

    print("=" * 72)
    print(f"HOAN TAT: Thanh cong {success}/{len(targets)} thiet bi.")
    print("=" * 72)


if __name__ == "__main__":
    main()