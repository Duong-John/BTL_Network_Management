# Giải tích về các Script và Testing cho NetDevOps:
Trong doanh nghiệp có hàng trăm thiết bị, việc quản trị thủ công sẽ gây lệch cấu hình (configuration drift) và tốn hàng giờ khi cần đổi mật khẩu hay tạo VLAN mới. **Ansible** và **Python (Netmiko/NAPALM)** giải quyết triệt để bài toán này bằng cách biến việc cấu hình mạng thành mã nguồn chạy tự động, đồng bộ và lặp lại chính xác.

```text
~/netdevops_96/
├── .venv/                             # Môi trường ảo Python (netmiko, napalm, paramiko<4.0, ansible)
├── ansible/
│   ├── ansible.cfg                    # Cấu hình hành vi cục bộ của Ansible
│   ├── inventory.ini                  # Danh bạ 8 thiết bị mạng & phân nhóm logic
│   ├── push_vlan_96.yml               # Playbook 1: Tạo VLAN 50 hàng loạt (6 Switch)
│   ├── push_snmpv3_netflow_96.yml     # Playbook 2: Đẩy SNMPv3 (8 thiết bị) & NetFlow v9 (2 Router)
│   └── change_password_96.yml         # Playbook 3: Cập nhật mật khẩu quản trị hàng loạt (8 thiết bị)
├── scripts/
│   ├── backup_config_96.py            # Script Python sao lưu cấu hình 8 thiết bị
│   └── push_vlan_96.py                # Script Python đẩy VLAN 40 lên 6 Switch
└── logs/                              # Thư mục lưu toàn bộ Output Log kiểm thử
```

# Các file Script:
1. **backup_config_96.py**: Kéo cấu hình về lưu trữ
- Vị trí Script: [backup_config_96.py](../../Config_Log/Server/SRV-ANSIBLE-96/NetDevOps/backup_config_96.py)
- Chiều dữ liệu: Từ 8 thiết bị mạng → kéo về **SRV-ANSIBLE-96**
- Hoạt động: Script tự động SSH vào cả 2 Router và 6 Switch, gõ show running-config, rồi lưu toàn bộ nội dung cấu hình đang chạy thành 8 file riêng biệt tại `/backups/Group_96/running-config_[Hostname].cfg`.   
- Mục đích thực tế: Phục hồi sau thảm họa (Disaster Recovery). Nếu một con Switch chết phần cứng hoặc ai đó cấu hình sai làm sập mạng, bạn chỉ cần mở đúng file backup mới nhất để nạp lại toàn bộ cấu hình gốc. 

2. **push_vlan_96.py**: Đẩy cấu hình mới xuống
- Vị trí Script: [backup_config_96.py](../../Config_Log/Server/SRV-ANSIBLE-96/NetDevOps/push_vlan_96.py)
- Chiều dữ liệu: Từ `SRV-ANSIBLE-96` → đẩy xuống 6 Switch (`DSW1-96`, `DSW2-96`, `ASW1-96` đến`ASW4-96`).
- Hoạt động: Script tự động SSH vào từng Switch, vào chế độ cấu hình, **tạo mới VLAN 40 (GUEST_WIFI_96)**, lưu vào bộ nhớ NVRAM (write memory), rồi tự chạy *show vlan brief* để xác nhận VLAN đã tồn tại.   
- Mục đích thực tế: Triển khai thay đổi hàng loạt (Mass Deployment) chỉ bằng 1 câu lệnh duy nhất, đảm bảo 6 Switch có tên và ID VLAN đồng nhất 100%.

# Bài Testing kiểm tra NetDevOps:
1. **Bước 1** — Chạy `backup_config_96.py` và lấy về các file cấu hình:
- Mục đích: Lấy bằng chứng (ảnh chụp màn hình + file log backup_config_96.log) chứng minh kịch bản kết nối SSH thành công đủ 8/8 thiết bị, đọc đúng Hostname chứa 96, và tạo ra đủ 8 file cấu hình có dung lượng thực nằm đúng đường dẫn /backups/Group_96/ theo quy tắc MSSV.

- Thao tác:
```
source ~/netdevops_96/.venv/bin/activate
python ~/netdevops_96/scripts/backup_config_96.py | tee ~/netdevops_96/logs/backup_config_96.log
ls -lh /backups/Group_96/
```

- Kết quả:
![Successfully backing up](../../Images/Duong/Run_backup.png)
![Backup files](../../Images/Duong/backup_files.png)

2. **Bước 2** — Chạy `push_vlan_96.py`:
- Mục đích: Lấy bằng chứng (ảnh chụp + file log push_vlan_96.log) chứng minh hệ thống đẩy cấu hình tạo VLAN mới thành công xuống toàn bộ 6/6 Switch và đã lưu xuống startup-config (không bị mất khi tắt mở lại thiết bị).

```
python ~/netdevops_96/scripts/push_vlan_96.py | tee ~/netdevops_96/logs/push_vlan_96.log
```
- Kết quả:
![Run Push Vlan](../../Images/Duong/Run_push_vlan.png)

3. **Bước 3** — Chạy Negative Test (đổi tạm ASW4-96 thành ASW4-TEST rồi trả lại):
- Mục đích: Đề bài có một quy định ràng buộc rất gắt: trước khi thao tác, code Python phải đọc Hostname; nếu không chứa hằng số 96 thì phải lập tức dừng bằng sys.exit() và in đúng câu *"Lỗi: Thiết bị không thuộc sở hữu của Nhóm 96!"*.   

- Tại sao phải đổi tên tạm: Vì cả 8 thiết bị đều đặt tên chuẩn có đuôi -96, nên nếu chỉ chạy bình thường thì nhánh if báo lỗi đó không bao giờ được kích hoạt. Việc đổi tạm ASW4-96 thành ASW4-TEST (không write memory), chạy test cho script tự ngắt với Exit code: 1, chụp ảnh lại rồi đổi tên trả về ASW4-96 là cách chứng minh bằng thực nghiệm rằng cơ chế bảo vệ chống thao tác nhầm thiết bị hoạt động thật 100%.

- Thao tác:
Trên `ASW4-96`, chạy để đổi tên thành `ASW4-TEST`:

```
configure terminal
hostname ASW4-TEST
end
```

Quay lại `SRV-ANSIBLE-96`, chạy kịch bản trỏ vào `ASW4 (10.96.99.14)` và kiểm tra mã thoát exit code:

```
python ~/netdevops_96/scripts/backup_config_96.py --ip 10.96.99.14 | tee ~/netdevops_96/logs/negative_test_96.log
echo "Exit code: ${PIPESTATUS[0]}"
```

- Kết quả:
![Switch 4 Error](../../Images/Duong/ASW4-TEST-Error.png)

# Crontab tự động lưu file cấu hình
Chạy cron cho `backup_config_96.py` (chốt chặt chữ "định kỳ" trong mục 4.3 đề bài):
Thiết lập cron job tự động chạy script sao lưu vào 02:00 sáng mỗi ngày bằng đúng Python trong .venv:
```
(crontab -l 2>/dev/null; echo "0 2 * * * /home/osboxes/netdevops_96/.venv/bin/python /home/osboxes/netdevops_96/scripts/backup_config_96.py >> /home/osboxes/netdevops_96/logs/cron_backup_96.log 2>&1") | crontab -
crontab -l
```