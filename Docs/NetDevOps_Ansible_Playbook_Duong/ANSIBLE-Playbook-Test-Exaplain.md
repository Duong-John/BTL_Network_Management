# TÀI LIỆU TRIỂN KHAI & KIỂM THỬ ANSIBLE PLAYBOOK (NETDEVOPS)
**Trạm điều khiển (Control Node):** `SRV-ANSIBLE-96` (`10.96.30.30/24` — Ubuntu 22.04 LTS, VLAN 30)  
**Thư mục làm việc:** `~/netdevops_96/ansible/`

---

## 1. Tổng quan Kiến trúc & Cây thư mục Ansible

Trên `SRV-ANSIBLE-96`, Ansible hoạt động theo kiến trúc **Agentless** (không cần cài phần mềm đại diện lên Router/Switch), điều khiển toàn bộ 8 thiết bị mạng Cisco thông qua giao thức **SSHv2 (TCP 22)** kết hợp thư viện `paramiko` (nhánh `3.x` để tương thích thuật toán trao đổi khóa cũ của Cisco IOSv/IOU).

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

---

## 2. Giải thích vai trò từng file cấu hình & Playbook

### 2.1. `ansible.cfg` — File cấu hình cục bộ của Ansible
* **Vai trò:** Quy định cách thức Ansible vận hành khi chạy lệnh trong thư mục `~/netdevops_96/ansible/`.
* **Các tham số cốt lõi:**
  * `inventory = ./inventory.ini`: Tự động nạp file danh bạ thiết bị mà không cần gõ `-i inventory.ini` mỗi lần chạy.
  * `host_key_checking = False`: Tắt cảnh báo xác nhận khóa SSH (`yes/no`) khi kết nối lần đầu.
  * `stdout_callback = yaml`: Định dạng kết quả đầu ra trên màn hình theo chuẩn YAML rõ ràng, dễ chụp ảnh đưa vào báo cáo.
  * `connect_timeout = 30` & `command_timeout = 30`: Tránh lỗi ngắt kết nối sớm khi thiết bị ảo GNS3 phản hồi chậm.

### 2.2. `inventory.ini` — Sổ danh bạ thiết bị (Inventory)
* **Vai trò:** Khai báo địa chỉ IP quản trị của toàn bộ 8 thiết bị mạng và gom thành các nhóm logic để Playbook gọi chính xác đối tượng đích:
  * `[wan_routers]`: `WAN-R1-96` (`10.96.254.1`), `WAN-R2-96` (`10.96.254.2`) — `snmp_source_intf=Loopback0`, `admin_priv=15`.
  * `[dsw_switches]`: `DSW1-96` (`10.96.99.252`), `DSW2-96` (`10.96.99.253`) — `snmp_source_intf=Loopback0`, `admin_priv=1`.
  * `[asw_switches]`: `ASW1-96` đến `ASW4-96` (`10.96.99.11` – `.14`) — `snmp_source_intf=Vlan99`, `admin_priv=1`.
  * `[switches:children]`: Gom chung `dsw_switches` + `asw_switches` (6 Switch).
  * `[all_network:children]`: Gom chung toàn bộ 8 thiết bị mạng.
* **Biến kết nối dùng chung (`[all_network:vars]`):** Khai báo `ansible_network_os=cisco.ios.ios`, `ansible_network_cli_ssh_type=paramiko`, tài khoản `admin_96`, mật khẩu `Pass_96@CO3151`, bật `ansible_become=yes` (tự động vượt qua bước `enable` trên 6 Switch) và hằng số `group_id=96`.

### 2.3. `push_vlan_96.yml` — Playbook tạo VLAN mới hàng loạt
* **Phạm vi:** Nhóm `switches` (6 Switch: `DSW1-96`, `DSW2-96`, `ASW1-96` đến `ASW4-96`). Không chạy lên 2 WAN Router.
* **Chức năng:**
  1. Đọc Hostname thực tế và kiểm tra an toàn bắt buộc phải chứa chuỗi `96` (`ansible.builtin.assert`).
  2. Tạo **VLAN 50** với tên `IOT_LAB_96` (tách biệt với VLAN 40 do script Python tạo) và tự động lưu vào NVRAM (`save_when: modified`).
  3. Chạy `show vlan brief | include ^50 ` để xác minh VLAN đã ở trạng thái `active`.

### 2.4. `push_snmpv3_netflow_96.yml` — Playbook triển khai cấu hình nền Giám sát
* **Phạm vi:** Chia làm 2 Play độc lập có gắn `tags` (`snmpv3` và `netflow`).
* **Chức năng:**
  * **Play 1 (`--tags snmpv3` — chạy trên `all_network`, 8 thiết bị):** Cấu hình **SNMPv3 `authPriv`** (`snmp_user_96`, nhóm `SNMP_GRP_96`, xác thực `SHA` mật khẩu `Auth_96@CO3151`, mã hóa `AES 128` mật khẩu `Priv_96@CO3151`), bật Traps (`linkdown`, `linkup`, `coldstart`, `warmstart`) đẩy về `SRV-ZABBIX-96` (`10.96.30.10`).
  * **Play 2 (`--tags netflow` — chạy trên `wan_routers`, 2 Router biên):** Cấu hình **Flexible NetFlow v9** chuẩn 5-Tuple (`NETFLOW_REC_96`, `NETFLOW_EXP_96`, `NETFLOW_MON_96`), đẩy dữ liệu về Collector `10.96.30.10` cổng `UDP 2055`, áp chiều `input` trên 3 cổng `Gi0/0`, `Gi0/1`, `Gi0/2`.

### 2.5. `change_password_96.yml` — Playbook đổi mật khẩu hàng loạt
* **Phạm vi:** Nhóm `all_network` (đủ 8 thiết bị).
* **Chức năng:** Kiểm tra Hostname chứa `96`, sau đó cập nhật đồng bộ `enable secret` và `username admin_96 privilege <admin_priv> secret <new_password>` nhận qua biến `-e new_password=...`, tự động lưu cấu hình và in ra dòng hash xác nhận trong `running-config`.

---

## 3. Hướng dẫn chuẩn bị & Các câu lệnh chạy

Trước khi chạy bất kỳ lệnh Ansible nào trên `SRV-ANSIBLE-96`, luôn kích hoạt môi trường ảo `.venv` và di chuyển vào thư mục `ansible`:

```bash
source ~/netdevops_96/.venv/bin/activate
cd ~/netdevops_96/ansible
```

### Bảng tra cứu nhanh câu lệnh thực thi

| Tác vụ | Câu lệnh thực thi |
| :--- | :--- |
| **Kiểm tra kết nối 8 thiết bị (Ad-hoc)** | `ansible all_network -m cisco.ios.ios_command -a "commands='show running-config \| include ^hostname'"` |
| **Chạy Playbook tạo VLAN 50 (6 Switch)** | `ansible-playbook push_vlan_96.yml \| tee ~/netdevops_96/logs/ansible_push_vlan_96.log` |
| **Chạy Playbook SNMPv3 + NetFlow (đủ 2 Play)** | `ansible-playbook push_snmpv3_netflow_96.yml \| tee ~/netdevops_96/logs/ansible_snmp_netflow_96.log` |
| **Chỉ chạy riêng phần SNMPv3** | `ansible-playbook push_snmpv3_netflow_96.yml --tags snmpv3` |
| **Chỉ chạy riêng phần NetFlow v9** | `ansible-playbook push_snmpv3_netflow_96.yml --tags netflow` |
| **Chạy Playbook đổi mật khẩu hàng loạt** | `ansible-playbook change_password_96.yml -e "new_password=<MAT_KHAU_MOI>"` |

---

## 4. Kịch bản Kiểm thử (Test Cases) & Vị trí chèn hình Báo cáo

### Test Case 1: Kiểm tra kết nối Ad-hoc tới toàn bộ 8 thiết bị
**Mục tiêu:** Chứng minh `SRV-ANSIBLE-96` giao tiếp SSHv2 thông suốt với cả 8 thiết bị mạng thông qua `inventory.ini` và `paramiko`.

```bash
ansible all_network -m cisco.ios.ios_command -a "commands='show running-config | include ^hostname'"
```

* **Kết quả kỳ vọng:** Cả 8 thiết bị (`WAN-R1-96`, `WAN-R2-96`, `DSW1-96`, `DSW2-96`, `ASW1-96` đến `ASW4-96`) đều trả về `SUCCESS` kèm đúng tên Hostname có hậu tố `-96`.

**Kết quả:**
[Kết nối Ad-hoc tới toàn bộ 8 thiết bị thành công](../../Images/Duong/ansible-ad-hoc-connection-devices.png)

---

### Test Case 2: Đẩy cấu hình tạo VLAN 50 hàng loạt (`push_vlan_96.yml`)
**Mục tiêu:** Chứng minh khả năng đẩy cấu hình tạo VLAN mới đồng loạt xuống 6 Switch và tính lũy đẳng (idempotency) của Ansible.

```bash
ansible-playbook push_vlan_96.yml | tee ~/netdevops_96/logs/ansible_push_vlan_96.log
```

* **Kết quả kỳ vọng:**
  * Task kiểm tra Hostname báo `All assertions passed`.
  * Task xác minh in ra `50   IOT_LAB_96   active` trên cả 6 Switch.
  * Bảng `PLAY RECAP` báo `failed=0`, `unreachable=0` cho đủ 6/6 Switch.

**Kết quả:**
[VLAN 50 hàng loạt  thành công](../../Images/Duong/playbook-push-vlan50.png)

---

### Test Case 3: Đẩy cấu hình nền SNMPv3 & NetFlow v9 (`push_snmpv3_netflow_96.yml`)
**Mục tiêu:** Chứng minh ứng dụng NetDevOps triển khai đồng bộ hạ tầng giám sát SNMPv3 (`authPriv`) cho 8 thiết bị và Flexible NetFlow v9 cho 2 Router biên.

```bash
ansible-playbook push_snmpv3_netflow_96.yml <tag> | tee ~/netdevops_96/logs/ansible_snmp_netflow_96.log
```

Với `<tag>` là:
`--tags audit`: Kiểm tra và đối chiếu Engine ID, SNMP User, Flow Record
`--tags snmpv3_sync` (Chưa chạy): Đẩy đúng chuẩn ACL-NMS-96, SNMP-VIEW-96, SNMP-GROUP-96, engineID, ifindex persist của Huy, bắt buộc truyền mật khẩu qua -e để không hardcode mật khẩu lên GitHub và tránh ghi đè nhầm.

`--tags netflow_fix`: Gỡ tạm NETFLOW_MON_96 khỏi 3 cổng → tách NETFLOW_REC_96 khỏi Monitor (tránh lỗi IOS Flow Record is in use) → bổ sung collect timestamp sys-uptime first/last và collect transport tcp flags → gắn lại Monitor và lưu NVRAM.

Lệnh chạy hoàn chỉnh: 
```bash
ansible-playbook push_snmpv3_netflow_96.yml --tags snmpv3_sync \
  -e "snmp_auth_pass=??? snmp_priv_pass=???" \
  | tee ~/netdevops_96/logs/ansible_snmpv3_sync_96.log
```

Bash
* **Kết quả kỳ vọng:**
  * **Play 1:** 8/8 thiết bị hiển thị `User name: snmp_user_96`, `Authentication Protocol: SHA`, `Privacy Protocol: AES128`, `Group-name: SNMP_GRP_96`.
  * **Play 2:** `WAN-R1-96` và `WAN-R2-96` hiển thị `Export protocol: NetFlow Version 9`, `Destination IP address: 10.96.30.10`, `Destination Port: 2055`.
  * Bảng `PLAY RECAP` đạt `failed=0` trên đủ 8/8 thiết bị.

<!-- > **[📸 CHỤP HÌNH 3A & 3B — Chèn vào mục Triển khai SNMPv3 & NetFlow tự động]**  
> *Ảnh 3A:* Phần đầu ra xác minh `User name: snmp_user_96` (SHA / AES128) trên các thiết bị.  
> *Ảnh 3B:* Phần đầu ra `Flow Exporter NETFLOW_EXP_96` (UDP 2055 -> `10.96.30.10`) và bảng `PLAY RECAP` báo `failed=0` cho 8/8 thiết bị.  
> `![Hình 3A: Xác minh cấu hình SNMPv3 authPriv qua Ansible](images/ansible_03a_snmpv3.png)`  
> `![Hình 3B: Xác minh NetFlow v9 và PLAY RECAP 8/8 thiết bị](images/ansible_03b_netflow_recap.png)` -->

---

### Test Case 4 (Pending - Cần đợi Kiên xong do AAA): Đổi mật khẩu quản trị hàng loạt theo quy trình 3 bước an toàn (`change_password_96.yml`)
**Mục tiêu:** Chứng minh Playbook cập nhật thành công mật khẩu trên toàn mạng, xác thực đăng nhập được bằng mật khẩu mới, sau đó hoàn trả về mật khẩu chuẩn `Pass_96@CO3151` để không ảnh hưởng các thành viên khác.

```bash
# Bước A: Đổi đồng loạt 8 thiết bị sang mật khẩu tạm Pass_96@CO3151_New
ansible-playbook change_password_96.yml -e "new_password=Pass_96@CO3151_New" \
  | tee ~/netdevops_96/logs/ansible_change_password_96.log

# Bước B: Chứng minh đăng nhập thành công bằng mật khẩu mới trên cả 8 thiết bị
ansible all_network -m cisco.ios.ios_command -a "commands='show privilege'" \
  -e "ansible_password=Pass_96@CO3151_New ansible_become_password=Pass_96@CO3151_New" \
  | tee ~/netdevops_96/logs/ansible_verify_new_password_96.log

# Bước C: Hoàn trả đồng loạt về mật khẩu chuẩn Pass_96@CO3151
ansible-playbook change_password_96.yml \
  -e "ansible_password=Pass_96@CO3151_New ansible_become_password=Pass_96@CO3151_New new_password=Pass_96@CO3151"

# Bước D: Xác nhận hạ tầng đã quay về mật khẩu chuẩn
ansible all_network -m cisco.ios.ios_command -a "commands='show privilege'"
```

* **Kết quả kỳ vọng:**
  * Bước A: `PLAY RECAP` báo `changed` và `failed=0` trên 8/8 thiết bị.
  * Bước B: Cả 8 thiết bị trả về `Current privilege level is 15` khi dùng mật khẩu mới `Pass_96@CO3151_New`.
  * Bước C & D: Hoàn trả thành công về `Pass_96@CO3151`, đăng nhập lại bình thường không cần tham số `-e`.

<!-- > **[📸 CHỤP HÌNH 4A & 4B — Chèn vào mục Đổi mật khẩu hàng loạt bằng Ansible]**  
> *Ảnh 4A:* Kết quả chạy Bước A (`change_password_96.yml`) hiển thị `PLAY RECAP` 8/8 thành công.  
> *Ảnh 4B:* Kết quả chạy Bước B chứng minh 8/8 thiết bị đăng nhập thành công bằng mật khẩu mới `Pass_96@CO3151_New` (`Current privilege level is 15`).  
> `![Hình 4A: Chạy Playbook cập nhật mật khẩu hàng loạt trên 8 thiết bị](images/ansible_04a_change_pwd.png)`  
> `![Hình 4B: Xác minh đăng nhập thành công bằng mật khẩu mới](images/ansible_04b_verify_pwd.png)` -->

---
