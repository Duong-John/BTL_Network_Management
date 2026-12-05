#!/usr/bin/env bash
FLAGS_DIR="/home/osboxes/netdevops_96/.flags"
mkdir -p "${FLAGS_DIR}"

case "${1:-status}" in
    freeze)
        touch "${FLAGS_DIR}/MAINTENANCE_FREEZE"
        echo "[ON]  Da bat MAINTENANCE_FREEZE -> Tam dung toan bo Cron Backup & CD cuc bo."
        ;;
    unfreeze)
        rm -f "${FLAGS_DIR}/MAINTENANCE_FREEZE"
        echo "[OFF] Da tat MAINTENANCE_FREEZE -> Cho phep tu dong hoa hoat dong lai."
        ;;
    git-off)
        rm -f "${FLAGS_DIR}/ENABLE_GIT_BACKUP"
        echo "[OFF] Da tat ENABLE_GIT_BACKUP -> Chi backup cuc bo, KHONG push GitHub."
        ;;
    git-on)
        touch "${FLAGS_DIR}/ENABLE_GIT_BACKUP"
        echo "[ON]  Da bat ENABLE_GIT_BACKUP -> Cho phep push backup len nhanh auto-backups."
        ;;
    status)
        echo "=== TRANG THAI CONG TAC NETDEVOPS (SRV-ANSIBLE-96) ==="
        [[ -f "${FLAGS_DIR}/MAINTENANCE_FREEZE" ]] && echo "  MAINTENANCE_FREEZE : ON  (DANG DONG BANG)" || echo "  MAINTENANCE_FREEZE : OFF (Hoat dong binh thuong)"
        [[ -f "${FLAGS_DIR}/ENABLE_GIT_BACKUP" ]]  && echo "  ENABLE_GIT_BACKUP  : ON  (Push len GitHub)" || echo "  ENABLE_GIT_BACKUP  : OFF (Chi luu cuc bo)"
        ;;
    *)
        echo "Cach dung: $0 {status|freeze|unfreeze|git-on|git-off}"
        exit 1
        ;;
esac
