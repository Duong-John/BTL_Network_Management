## Kiểm thử Hệ thống NetDevOps CI/CD & Auto-Backup (Nhóm 96)

```mermaid
flowchart LR
    classDef dev fill:#e8f0fe,stroke:#1a73e8,stroke-width:2px,color:#202124
    classDef ci fill:#fef7e0,stroke:#f9ab00,stroke-width:2px,color:#202124
    classDef cd fill:#e6f4ea,stroke:#1e8e5a,stroke-width:2px,color:#202124
    classDef sec fill:#fce8e6,stroke:#d93025,stroke-width:2px,color:#202124

    subgraph DEV ["1. Kỹ sư & GitHub Repo (Public)"]
        F["Nhánh feat/*<br/>(Sửa Playbook / VLAN / ACL)"]:::dev
        PR["Pull Request vào main"]:::dev
        MAIN["Nhánh main<br/>(Docs + Source of Truth)"]:::dev
        BKP["Nhánh auto-backups<br/>(Chỉ lưu running-config_*.cfg)"]:::dev
        F --> PR
    end

    subgraph CI ["2. CI Pipeline (GitHub-Hosted ubuntu-latest)"]
        C1["Lint cú pháp:<br/>yamllint, flake8, ansible --syntax-check"]:::ci
        C2["Kiểm tra Logic & Policy:<br/>Header 4 TV, Hostname '96', IP 10.96/16"]:::ci
        C3["Secret Scan:<br/>Chặn tuyệt đối Telegram Bot Token"]:::sec
        C1 --> C2 --> C3
    end

    subgraph GATE ["3. Công tắc & Phê duyệt (Kill-Switch)"]
        SW{"ENABLE_AUTO_CD == true?<br/>& Không có file FREEZE?"}:::sec
        APR["Dương bấm Approve<br/>(GitHub Environment)"]:::sec
        SW -- "Bật" --> APR
    end

    subgraph CD ["4. CD & Drift Sync (SRV-ANSIBLE-96 trong GNS3)"]
        R1["Self-Hosted Runner:<br/>1. Dry-run (--check)<br/>2. Deploy Playbook<br/>3. Smoke Test (OSPF/HSRP/VLAN)"]:::cd
        CRON["Cron định kỳ:<br/>backup_config_96.py<br/>-> Chỉ push khi có diff thật"]:::cd
        NET["8 Thiết bị Cisco<br/>(2 Router + 6 Switch)"]:::cd
        R1 --> NET
        NET --> CRON
    end

    PR --> C1
    C3 -- "Pass 100%" --> MAIN
    MAIN -- "Thay đổi trong netdevops/**" --> SW
    APR --> R1
    R1 -. "Chụp config sau deploy" .-> CRON
    CRON -- "SSH Deploy Key" --> BKP
```

### 1. Kiểm thử Auto-Backup & Đồng bộ GitOps (Nhánh `auto-backups`)
* **Mục tiêu:** Tự động sao lưu `running-config` của 8 thiết bị về `/backups/Group_96/`, lọc bỏ dòng timestamp của Cisco IOS, quét chặn lộ Telegram Bot Token và chỉ đẩy lên nhánh `auto-backups` khi phát sinh thay đổi thực tế (Configuration Drift).
* **Kết quả:**
  * Lần chạy đầu tiên: Backup thành công `8/8` thiết bị và commit đủ 8 file `.cfg` lên nhánh `auto-backups`.
  * Lần chạy lặp lại ngay sau đó: Phát hiện `0 diff`, tự động bỏ qua bước commit/push để chống rác lịch sử Git.
  * Lịch chạy định kỳ đã được gắn vào `crontab` trên `SRV-ANSIBLE-96` (`*/30 * * * *`).

```
~/netdevops_96/scripts/sync_backup_git_96.sh
```
* **Kết quả:**
![Auto-Backup Terminal & Crontab](../../Images/Duong/Pull_cfg_no_push.png)

---

### 2. Kiểm thử CI Pipeline (`ci.yml` trên GitHub-Hosted `ubuntu-latest`)
* **Mục tiêu:** Tự động kiểm tra cú pháp (Python, YAML, Ansible), quy chuẩn BTL2 (Header 4 thành viên, Safety Hostname `96`, IPAM `10.96.0.0/16`) và quét chặn Telegram Bot Token trước khi cho phép merge vào `main`.
* **Kết quả:** Pull Request hợp lệ vượt qua cả 2 job (`Policy BTL2 & Telegram Token Scan` và `Python, YAML & Ansible Syntax Check`) với trạng thái tích xanh; PR vi phạm (dán chuỗi giả dạng Token hoặc sai cú pháp) bị chặn đỏ ngay lập tức.

* **Kết quả:**
![CI Pipeline Passed](../../Images/Duong/CI.png)

---

### 3. Kiểm thử CD Pipeline (`cd.yml` trên Self-Hosted Runner `SRV-ANSIBLE-96`)

#### Test 1: Chế độ Dry-Run kết hợp Phê duyệt tay (`gns3-lab`)
* **Thao tác:** Chạy thủ công `push_vlan_96.yml` với `dry_run = true`, phê duyệt qua Environment `gns3-lab` (Reviewer: `Duong-John`).
* **Kết quả:** Bước `4. Ansible Dry-Run (--check --diff)` chạy thành công; bước `5. Deploy` và `7. Auto-Snapshot` tự động bỏ qua (`Skipped`), không ghi thay đổi xuống thiết bị.

![CD Test 1 Dry-Run](../../Images/Duong/CD.png)

#### Test 2: Công tắc đóng băng cục bộ (`MAINTENANCE_FREEZE`)
* **Thao tác:** Bật `netdevops_ctl.sh freeze` trên `SRV-ANSIBLE-96`, kích hoạt `smoke_test_96.yml` trên GitHub và bấm Approve.
* **Kết quả:** Bước `1. Check local MAINTENANCE_FREEZE kill-switch` phát hiện cờ bảo trì (`[SKIP]`), toàn bộ các bước truy cập thiết bị phía sau tự động bỏ qua an toàn.

![CD Test 2 Maintenance Freeze](../../Images/Duong/Freeze_CD.png)

#### Test 3: Chu trình đầy đủ (Deploy → Smoke Test → Auto-Backup)
* **Thao tác:** Mở khóa `netdevops_ctl.sh unfreeze`, chạy `push_vlan_96.yml` với `dry_run = false` và bấm Approve.
* **Kết quả:** Toàn bộ 7 bước đạt tích xanh: Dry-Run → Deploy cấu hình lên 6 Switch → `smoke_test_96.yml` xác nhận 8/8 thiết bị SSH ổn định, OSPF trạng thái `FULL`, HSRP hoạt động bình thường → `sync_backup_git_96.sh` tự động chụp snapshot sau triển khai.

![CD Test 3 Full Pipeline](../../Images/Duong/Full_Cycle.png)