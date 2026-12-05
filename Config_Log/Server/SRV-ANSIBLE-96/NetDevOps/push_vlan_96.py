#!/usr/bin/env python3

# --- IMPORTANT - IMPORTANT - IMPORTANT ---
# This file is in SRV-ZABBIX-96
# Location: ~/netdevops_96/scripts/push_vlan_96.py
# After pasting, run: chmod +x ~/netdevops_96/scripts/push_vlan_96.py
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
MUC DICH: Day cau hinh tao VLAN moi hang loat xuong 6 Switch (DSW1-2, ASW1-4)
          kem kiem tra an toan Hostname va tu dong luu cau hinh.
==============================================================================
"""

import argparse
import sys
from datetime import datetime
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

GROUP_ID = "96"
USERNAME = f"admin_{GROUP_ID}"
PASSWORD = f"Pass_{GROUP_ID}@CO3151"
ENABLE_SECRET = f"Pass_{GROUP_ID}@CO3151"

# Chi day VLAN xuong 6 Switch (khong day len 2 WAN Router)
SWITCHES = [
    {"name": "DSW1-96", "host": "10.96.99.252"},
    {"name": "DSW2-96", "host": "10.96.99.253"},
    {"name": "ASW1-96", "host": "10.96.99.11"},
    {"name": "ASW2-96", "host": "10.96.99.12"},
    {"name": "ASW3-96", "host": "10.96.99.13"},
    {"name": "ASW4-96", "host": "10.96.99.14"},
]


def get_device_hostname(conn) -> str:
    output = conn.send_command("show running-config | include ^hostname").strip()
    for line in output.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0].lower() == "hostname":
            return parts[1]
    return conn.find_prompt().rstrip("#>").strip()


def verify_hostname_ownership(conn, host_ip: str) -> str:
    hostname = get_device_hostname(conn)
    print(f"    -> Hostname doc duoc tu {host_ip}: {hostname}")
    if GROUP_ID not in hostname:
        conn.disconnect()
        print(f"Lỗi: Thiết bị không thuộc sở hữu của Nhóm {GROUP_ID}!")
        sys.exit(1)
    return hostname


def push_vlan_to_switch(host_ip: str, vlan_id: int, vlan_name: str) -> bool:
    device_params = {
        "device_type": "cisco_ios",
        "host": host_ip,
        "username": USERNAME,
        "password": PASSWORD,
        "secret": ENABLE_SECRET,
        "timeout": 20,
    }

    print(f"[*] Dang ket noi SSH toi Switch {host_ip} ...")
    try:
        conn = ConnectHandler(**device_params)
        conn.enable()

        # Bat buoc kiem tra Hostname truoc khi thay doi cau hinh
        hostname = verify_hostname_ownership(conn, host_ip)

        commands = [
            f"vlan {vlan_id}",
            f"name {vlan_name}",
        ]
        conn.send_config_set(commands)

        # Luu cau hinh xuong startup-config (write memory)
        save_out = conn.save_config()

        # Kiem tra lai VLAN vua tao
        verify_out = conn.send_command(f"show vlan brief | include ^{vlan_id} ").strip()
        conn.disconnect()

        print(f"[+] THANH CONG tren {hostname}: {verify_out}")
        if save_out:
            last_line = save_out.strip().splitlines()[-1]
            print(f"    -> Save config: {last_line}")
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
    parser = argparse.ArgumentParser(description="Day cau hinh VLAN hang loat Nhom 96")
    parser.add_argument("--vlan-id", type=int, default=40, help="VLAN ID can tao (mac dinh: 40)")
    parser.add_argument("--vlan-name", default="GUEST_WIFI_96", help="Ten VLAN (mac dinh: GUEST_WIFI_96)")
    parser.add_argument("--ip", help="Chi chay cho 1 Switch cu the")
    args = parser.parse_args()

    targets = [args.ip] if args.ip else [sw["host"] for sw in SWITCHES]

    print("=" * 72)
    print(f"DAY VLAN {args.vlan_id} ({args.vlan_name}) - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 72)

    success = 0
    for ip in targets:
        if push_vlan_to_switch(ip, args.vlan_id, args.vlan_name):
            success += 1

    print("=" * 72)
    print(f"HOAN TAT: Thanh cong {success}/{len(targets)} Switch.")
    print("=" * 72)


if __name__ == "__main__":
    main()