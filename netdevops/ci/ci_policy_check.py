#!/usr/bin/env python3
"""
==============================================================================
MON HOC: QUAN TRI MANG (CO3151) - BAI TAP LON 2 (NETDEVOPS CI)
NHOM 96 (Hang so M = 96)
DANH SACH THANH VIEN:
  1. 2310596 - Nguyen Anh Duong (Nhom truong)
  2. 2311147 - Huynh Duc Huy
  3. 2312271 - Nguyen Trong Nghia
  4. 2311744 - Tran Trung Kien
MUC DICH: Kiem tra quy tac BTL2 (Header 4 TV, Safety Hostname Check, IPAM
          10.96.0.0/16, an toan Playbook) va chan tuyet doi lo Telegram Token.
==============================================================================
"""

import ipaddress
import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_MSSV = ["2310596", "2311147", "2312271", "2311744"]
ALLOWED_NET = ipaddress.ip_network("10.96.0.0/16")
TELEGRAM_TOKEN_RE = re.compile(r"(^|[^0-9])([0-9]{8,10}:[A-Za-z0-9_-]{35})")
SKIP_DIRS = {".git", ".venv", "__pycache__", "node_modules"}

errors = []


def check_headers():
    """1. Kiem tra Header 4 MSSV trong toan bo file .py va .yml cua netdevops/."""
    targets = list((REPO_ROOT / "netdevops" / "scripts").glob("*.py"))
    targets += list((REPO_ROOT / "netdevops" / "ansible").glob("*.yml"))

    for path in targets:
        text = path.read_text(encoding="utf-8", errors="ignore")
        head = "\n".join(text.splitlines()[:25])
        missing = [m for m in REQUIRED_MSSV if m not in head]
        if missing:
            errors.append(
                f"[HEADER] {path.relative_to(REPO_ROOT)} thieu MSSV trong 25 dong dau: {missing}"
            )


def check_python_safety():
    """2. Kiem tra Safety Hostname Check trong backup_config_96.py & push_vlan_96.py."""
    required_scripts = [
        REPO_ROOT / "netdevops" / "scripts" / "backup_config_96.py",
        REPO_ROOT / "netdevops" / "scripts" / "push_vlan_96.py",
    ]
    for path in required_scripts:
        if not path.exists():
            errors.append(f"[SCRIPT] Thieu file bat buoc: {path.relative_to(REPO_ROOT)}")
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if "sys.exit(" not in text:
            errors.append(f"[SAFETY] {path.name} thieu lenh sys.exit() khi sai Hostname.")
        if "Lỗi: Thiết bị không thuộc sở hữu của Nhóm" not in text:
            errors.append(f"[SAFETY] {path.name} thieu thong bao loi chuan BTL2.")


def check_inventory():
    """3. Kiem tra inventory.ini: Hostname chua '96' va IP nam trong 10.96.0.0/16."""
    inv_path = REPO_ROOT / "netdevops" / "ansible" / "inventory.ini"
    if not inv_path.exists():
        errors.append("[INVENTORY] Khong tim thay netdevops/ansible/inventory.ini")
        return

    current_section = ""
    for lineno, raw in enumerate(inv_path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith(";"):
            continue
        if line.startswith("[") and line.endswith("]"):
            current_section = line[1:-1]
            continue
        if ":" in current_section:
            continue  # Bo qua :vars va :children

        tokens = line.split()
        hostname = tokens[0]
        if "96" not in hostname:
            errors.append(
                f"[INVENTORY] Dong {lineno}: Hostname '{hostname}' khong chua hang so nhom 96."
            )

        match = re.search(r"ansible_host=([0-9.]+)", line)
        if match:
            ip_str = match.group(1)
            try:
                ip_obj = ipaddress.ip_address(ip_str)
                if ip_obj not in ALLOWED_NET:
                    errors.append(
                        f"[INVENTORY] Dong {lineno}: IP {ip_str} nam ngoai dai {ALLOWED_NET}."
                    )
            except ValueError:
                errors.append(f"[INVENTORY] Dong {lineno}: IP khong hop le '{ip_str}'.")


def check_playbook_logic():
    """4. Kiem tra logic an toan tren cac Ansible Playbook."""
    ansible_dir = REPO_ROOT / "netdevops" / "ansible"
    for path in ansible_dir.glob("*.yml"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        # Chan day cau hinh VLAN L2 len wan_routers
        if re.search(r"hosts:\s*wan_routers", text) and re.search(r"^\s*-\s*['\"]?vlan\s+\d+", text, re.M):
            errors.append(
                f"[LOGIC] {path.name} dang co cau hinh VLAN L2 nham vao nhom wan_routers."
            )
        # Kiem tra AAA bat buoc co fallback local
        for lineno, line in enumerate(text.splitlines(), 1):
            if "aaa authentication login" in line and "local" not in line:
                errors.append(
                    f"[AAA-SAFETY] {path.name}:{lineno} thieu fallback 'local' trong aaa authentication login."
                )


def check_telegram_token_leak():
    """5. Quet toan bo kho luu tru chan tuyet doi lo Telegram Bot Token."""
    for root, dirs, files in os.walk(REPO_ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in files:
            fpath = Path(root) / fname
            if fpath.stat().st_size > 2 * 1024 * 1024:
                continue  # Bo qua file nhi phan/anh lon hon 2MB
            try:
                content = fpath.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                continue
            for lineno, line in enumerate(content.splitlines(), 1):
                if TELEGRAM_TOKEN_RE.search(line):
                    errors.append(
                        f"[SECRET-LEAK] Phat hien chuoi nghi ngo Telegram Bot Token tai "
                        f"{fpath.relative_to(REPO_ROOT)}:{lineno}!"
                    )


def main():
    print("=== BAT DAU KIEM TRA POLICY & SECRET SCAN (NHOM 96) ===")
    check_headers()
    check_python_safety()
    check_inventory()
    check_playbook_logic()
    check_telegram_token_leak()

    if errors:
        print(f"\n[FAIL] Phat hien {len(errors)} vi pham:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("[PASS] Tat ca kiem tra Header, Safety Hostname, IPAM, Logic & Secret deu hop le!")


if __name__ == "__main__":
    main()
