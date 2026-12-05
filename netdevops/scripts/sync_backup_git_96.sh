#!/usr/bin/env bash
# ==============================================================================
# MON HOC: QUAN TRI MANG (CO3151) - BAI TAP LON 2 (NETDEVOPS)
# NHOM 96 (Hang so M = 96)
# DANH SACH THANH VIEN:
#   1. 2310596 - Nguyen Anh Duong (Nhom truong)
#   2. 2311147 - Huynh Duc Huy
#   3. 2312271 - Nguyen Trong Nghia
#   4. 2311744 - Tran Trung Kien
# MUC DICH: Chay backup_config_96.py, kiem tra cong tac bao tri, loc metadata
#           dong cua Cisco IOS, quet lo Telegram Token va push len auto-backups.
# ==============================================================================

set -euo pipefail
shopt -s nullglob

export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
BASE_DIR="/home/osboxes/netdevops_96"
VENV_PYTHON="${BASE_DIR}/.venv/bin/python"
BACKUP_SCRIPT="${BASE_DIR}/scripts/backup_config_96.py"
RAW_BACKUP_DIR="/backups/Group_96"
GIT_REPO_DIR="${BASE_DIR}/git_backup_repo"
GIT_BACKUP_SUBDIR="${GIT_REPO_DIR}/backups/Group_96"
FLAGS_DIR="${BASE_DIR}/.flags"
FREEZE_FLAG="${FLAGS_DIR}/MAINTENANCE_FREEZE"
GIT_ENABLE_FLAG="${FLAGS_DIR}/ENABLE_GIT_BACKUP"
TIMESTAMP="$(date '+%Y-%m-%d %H:%M:%S')"

echo "========================================================================"
echo "[${TIMESTAMP}] BAT DAU CHU TRINH AUTO-BACKUP & GIT SYNC (NHOM 96)"
echo "========================================================================"

# 1. Kiem tra cong tac dong bang bao tri (Kill-Switch cuc bo)
if [[ -f "${FREEZE_FLAG}" ]]; then
    echo "[SKIP] Phat hien co bao tri (${FREEZE_FLAG}). Tam dung toan bo auto-backup."
    exit 0
fi

# 2. Chay script Python sao luu 8 thiet bi ve /backups/Group_96/
echo "[*] Dang chay backup_config_96.py ..."
"${VENV_PYTHON}" "${BACKUP_SCRIPT}"

# 3. Kiem tra cong tac cho phep push len GitHub
if [[ ! -f "${GIT_ENABLE_FLAG}" ]]; then
    echo "[INFO] Co ENABLE_GIT_BACKUP dang tat. Da backup cuc bo, bo qua buoc push GitHub."
    exit 0
fi

# 4. Dong bo ban sach sang repo Git (loc bo dong timestamp/size tu thay doi cua Cisco IOS)
mkdir -p "${GIT_BACKUP_SUBDIR}"
cfg_files=("${RAW_BACKUP_DIR}"/running-config_*.cfg)

if [[ ${#cfg_files[@]} -eq 0 ]]; then
    echo "[WARN] Khong tim thay file .cfg nao trong ${RAW_BACKUP_DIR}. Dung dong bo Git."
    exit 0
fi

for src_file in "${cfg_files[@]}"; do
    base_name="$(basename "${src_file}")"
    sed -E \
        -e '/^! Last configuration change at /d' \
        -e '/^! NVRAM config last updated at /d' \
        -e '/^! No configuration change since last restart/d' \
        -e '/^! Time: /d' \
        -e '/^Current configuration : /d' \
        -e '/^ntp clock-period /d' \
        "${src_file}" > "${GIT_BACKUP_SUBDIR}/${base_name}"
done

# 5. Quet an toan: Chan tuyet doi neu phat hien dinh dang Telegram Bot Token
if grep -rnE '(^|[^0-9])[0-9]{8,10}:[A-Za-z0-9_-]{35}' "${GIT_BACKUP_SUBDIR}"; then
    echo "[BLOCKED] Phat hien chuoi nghi ngo Telegram Bot Token trong file backup! Huy push GitHub."
    exit 1
fi

# 6. Chi commit va push khi thuc su co thay doi cau hinh (Configuration Drift)
cd "${GIT_REPO_DIR}"
git checkout auto-backups >/dev/null 2>&1
git add backups/Group_96/

if git diff --cached --quiet; then
    echo "[OK] Khong co thay doi cau hinh nao (0 diff). Bo qua commit & push."
    exit 0
fi

changed_devices="$(git diff --cached --name-only | xargs -n1 basename | tr '\n' ' ' | sed 's/ $//')"
echo "[*] Phat hien thay doi cau hinh tren: ${changed_devices}"

git commit -m "chore(backup): sync running-config [${TIMESTAMP}] - ${changed_devices}"
git push origin auto-backups

echo "[+] THANH CONG: Da day ban backup moi len nhanh auto-backups tren GitHub."
