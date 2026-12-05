# NMS Configuration – Group 96

## 1. Thông số hệ thống

Hệ thống Network Management System (NMS) sử dụng Zabbix và SNMPv3 để giám sát 8 thiết bị mạng Cisco trong mô hình mạng doanh nghiệp của nhóm 96.

### 1.1. Thông số chung

| Thành phần | Giá trị |
|---|---|
| NMS Server | SRV-ZABBIX-96 |
| Operating System | Ubuntu 22.04 LTS |
| IP Address | 10.96.30.10 |
| Zabbix Version đã triển khai | 7.0.32 LTS |
| Database | MySQL |
| Web Server | Apache2 |
| SNMP Version | SNMPv3 |
| Security Level | authPriv |
| SNMP User | snmp_user_96 |
| Authentication Protocol | SHA |
| Authentication Password | `<AUTH_PASSWORD>` |
| Privacy Protocol | AES 128 |
| Privacy Password | `<PRIV_PASSWORD>` |
| SNMP Group | SNMP-GROUP-96 |
| SNMP View | SNMP-VIEW-96 |
| Access Control List | ACL-NMS-96 |
| SNMP Polling | UDP 161 |
| SNMP Trap | UDP 162 |
| Host Group | Network_Group_96 |
| Timezone | Asia/Ho_Chi_Minh |

### 1.2. Danh sách thiết bị

| Thiết bị | Management IP | Engine ID | Trap Source |
|---|---|---|---|
| WAN-R1-96 | 10.96.254.1 | 8000000903000CE608C10000 | Loopback0 |
| WAN-R2-96 | 10.96.254.2 | 8000000903000CF76A630000 | Loopback0 |
| DSW1-96 | 10.96.254.3 | 800000090300AABBCC000500 | Loopback0 |
| DSW2-96 | 10.96.254.4 | 800000090300AABBCC000600 | Loopback0 |
| ASW1-96 | 10.96.99.11 | 800000090300AABBCC000700 | Vlan99 |
| ASW2-96 | 10.96.99.12 | 800000090300AABBCC000800 | Vlan99 |
| ASW3-96 | 10.96.99.13 | 800000090300AABBCC000900 | Vlan99 |
| ASW4-96 | 10.96.99.14 | 800000090300AABBCC000A00 | Vlan99 |

**Lưu ý:**

- Engine ID được cấu hình cố định nhằm hạn chế sự thay đổi thông tin xác thực SNMPv3 khi khởi động lại thiết bị trong GNS3.
- Engine ID của ASW1 đã được ghi nhận trong lần triển khai trước. Các Engine ID còn lại lấy từ phương án cấu hình trước đó và cần đối chiếu với thiết bị thực tế.
- Mỗi thiết bị phải có Engine ID riêng biệt.
- Thay thế các placeholder bằng giá trị thực tế trước khi thực hiện cấu hình.
- Không công khai mật khẩu trên GitHub.

---

## 2. Cấu hình SNMPv3 trên thiết bị Cisco

### 2.1. Cấu hình chung

Áp dụng cho toàn bộ 8 thiết bị Cisco.

Thay thế `<ENGINE_ID>` bằng Engine ID tương ứng trong bảng tại mục 1.2.

```cisco
enable
configure terminal

! Gioi han truy cap SNMP tu NMS Server
ip access-list standard ACL-NMS-96
 permit host 10.96.30.10
exit

! Co dinh SNMP Engine ID
snmp-server engineID local <ENGINE_ID>

! Tao SNMP View cho phep doc MIB
snmp-server view SNMP-VIEW-96 iso included

! Tao SNMP Group voi security level authPriv
snmp-server group SNMP-GROUP-96 v3 priv read SNMP-VIEW-96 access ACL-NMS-96

! Tao SNMPv3 User
snmp-server user snmp_user_96 SNMP-GROUP-96 v3 auth sha <AUTH_PASSWORD> priv aes 128 <PRIV_PASSWORD>

! Thong tin quan ly thiet bi
snmp-server location Group96-Enterprise-Lab
snmp-server contact Group96-NMS

! Duy tri chi so interface
snmp ifmib ifindex persist

end
write memory
```

### 2.2. Bảng thông số thay thế

| Placeholder | Giá trị |
|---|---|
| `<ENGINE_ID>` | Engine ID tương ứng của từng thiết bị |
| `<AUTH_PASSWORD>` | Mật khẩu xác thực SNMPv3 của nhóm |
| `<PRIV_PASSWORD>` | Mật khẩu mã hóa SNMPv3 của nhóm |

Các thông số User, Group, View và Password được sử dụng thống nhất trên 8 thiết bị. Chỉ Engine ID thay đổi theo từng thiết bị.

### 2.3. Cố định Engine ID trên thiết bị đã cấu hình SNMPv3

Mục này chỉ áp dụng khi thiết bị đã tồn tại SNMPv3 User nhưng cần thay đổi hoặc cố định Engine ID.

Cần xóa User cũ trước khi thay đổi Engine ID vì khóa xác thực SNMPv3 phụ thuộc vào Engine ID của thiết bị.

```cisco
enable
configure terminal

! Xoa cau hinh Trap Destination cu
no snmp-server host 10.96.30.10

! Xoa SNMP User cu
no snmp-server user snmp_user_96 SNMP-GROUP-96 v3

! Co dinh lai Engine ID
snmp-server engineID local <ENGINE_ID>

! Tao lai SNMPv3 User
snmp-server user snmp_user_96 SNMP-GROUP-96 v3 auth sha <AUTH_PASSWORD> priv aes 128 <PRIV_PASSWORD>

! Khoi phuc Trap Destination
snmp-server host 10.96.30.10 traps version 3 priv snmp_user_96

end
write memory
```

Không cần thực hiện mục này nếu thiết bị được cấu hình mới theo mục 2.1.

---

## 3. Cấu hình SNMP Traps trên thiết bị Cisco

SNMP Traps được cấu hình để thiết bị chủ động gửi thông báo sự kiện về NMS Server tại địa chỉ `10.96.30.10` thông qua UDP port 162.

### 3.1. Cấu hình WAN Router và Distribution Switch

Áp dụng cho:

- WAN-R1-96
- WAN-R2-96
- DSW1-96
- DSW2-96

Các thiết bị này sử dụng interface Loopback0 làm địa chỉ nguồn gửi SNMP Trap.

```cisco
enable
configure terminal

! Su dung Loopback0 lam dia chi nguon
snmp-server trap-source Loopback0

! Bat cac loai SNMP Trap
snmp-server enable traps snmp linkdown linkup coldstart warmstart

! Gui SNMPv3 Trap ve NMS Server
snmp-server host 10.96.30.10 traps version 3 priv snmp_user_96

end
write memory
```

### 3.2. Cấu hình Access Switch

Áp dụng cho:

- ASW1-96
- ASW2-96
- ASW3-96
- ASW4-96

Các Access Switch sử dụng interface Vlan99 làm địa chỉ nguồn gửi SNMP Trap.

```cisco
enable
configure terminal

! Su dung VLAN Management lam dia chi nguon
snmp-server trap-source Vlan99

! Bat cac loai SNMP Trap
snmp-server enable traps snmp linkdown linkup coldstart warmstart

! Gui SNMPv3 Trap ve NMS Server
snmp-server host 10.96.30.10 traps version 3 priv snmp_user_96

end
write memory
```

### 3.3. Cấu hình SNMP Trap trên interface

Áp dụng cho những interface đang được sử dụng và cần gửi sự kiện Link Down, Link Up nếu image Cisco hỗ trợ câu lệnh này.

```cisco
configure terminal

interface <INTERFACE_NAME>
 snmp trap link-status
exit

end
write memory
```

### 3.4. Danh sách SNMP Traps

| Trap | OID | Chức năng |
|---|---|---|
| Link Down | 1.3.6.1.6.3.1.1.5.3 | Thông báo interface ngừng hoạt động |
| Link Up | 1.3.6.1.6.3.1.1.5.4 | Thông báo interface hoạt động trở lại |
| Cold Start | 1.3.6.1.6.3.1.1.5.1 | Thông báo SNMP Agent khởi tạo lại |
| Warm Start | 1.3.6.1.6.3.1.1.5.2 | Thông báo SNMP Agent tái khởi tạo |

---

## 4. Cài đặt Zabbix Server

Thực hiện trên máy chủ `SRV-ZABBIX-96` sử dụng Ubuntu 22.04 LTS.

Máy chủ cần được cấu hình địa chỉ IP `10.96.30.10` và có kết nối tới các thiết bị Cisco trước khi thực hiện.

Phần này trình bày quy trình cài đặt mới. Không khởi tạo lại Database nếu hệ thống Zabbix đã hoạt động.

### 4.1. Cập nhật package

```bash
sudo apt update

sudo apt install -y wget curl mysql-server
```

### 4.2. Cấu hình Zabbix Repository

Sử dụng repository chính thức của Zabbix 7.0 LTS dành cho Ubuntu 22.04.

```bash
cd /tmp

wget https://repo.zabbix.com/zabbix/7.0/ubuntu/pool/main/z/zabbix-release/zabbix-release_latest_7.0+ubuntu22.04_all.deb

sudo dpkg -i zabbix-release_latest_7.0+ubuntu22.04_all.deb

sudo apt update
```

### 4.3. Cài đặt các thành phần Zabbix

```bash
sudo apt install -y \
    zabbix-server-mysql \
    zabbix-frontend-php \
    zabbix-apache-conf \
    zabbix-sql-scripts \
    zabbix-agent \
    apache2 \
    snmp
```

Các thành phần được cài đặt:

| Package | Chức năng |
|---|---|
| zabbix-server-mysql | Zabbix Server sử dụng MySQL |
| zabbix-frontend-php | Giao diện quản trị Zabbix |
| zabbix-apache-conf | Cấu hình Apache cho Zabbix |
| zabbix-sql-scripts | Database schema |
| zabbix-agent | Giám sát máy chủ Ubuntu |
| apache2 | Web Server |
| mysql-server | Database Server |
| snmp | Công cụ SNMP Client |

Repository trên cài đặt bản cập nhật thuộc nhánh Zabbix 7.0 LTS, không nhất thiết đúng phiên bản 7.0.32 đã sử dụng ban đầu.

### 4.4. Khởi tạo MySQL Database

Khởi động MySQL:

```bash
sudo systemctl enable --now mysql
```

Truy cập MySQL:

```bash
sudo mysql
```

Tạo Database và Database User:

```sql
CREATE DATABASE zabbix
CHARACTER SET utf8mb4
COLLATE utf8mb4_bin;

CREATE USER 'zabbix'@'localhost'
IDENTIFIED BY '<DB_PASSWORD>';

GRANT ALL PRIVILEGES ON zabbix.*
TO 'zabbix'@'localhost';

SET GLOBAL log_bin_trust_function_creators = 1;

FLUSH PRIVILEGES;

EXIT;
```

### 4.5. Import Database Schema

```bash
zcat /usr/share/zabbix-sql-scripts/mysql/server.sql.gz \
    | mysql --default-character-set=utf8mb4 -uzabbix -p zabbix
```

Nhập mật khẩu `<DB_PASSWORD>` khi được yêu cầu.

Sau khi import hoàn tất, truy cập lại MySQL:

```bash
sudo mysql
```

```sql
SET GLOBAL log_bin_trust_function_creators = 0;

EXIT;
```

### 4.6. Cấu hình Zabbix Server

Mở file:

```bash
sudo nano /etc/zabbix/zabbix_server.conf
```

Thiết lập các thông số Database:

```ini
DBHost=localhost
DBName=zabbix
DBUser=zabbix
DBPassword=<DB_PASSWORD>
```

Chỉnh sửa các tham số tương ứng đã tồn tại trong file, không ghi đè toàn bộ file cấu hình và không khai báo trùng lặp.

### 4.7. Cấu hình Timezone

```bash
sudo timedatectl set-timezone Asia/Ho_Chi_Minh
```

Mở file cấu hình Apache của Zabbix:

```bash
sudo nano /etc/zabbix/apache.conf
```

Nếu file có cấu hình `date.timezone` dành cho PHP, thiết lập giá trị:

```apache
php_value date.timezone Asia/Ho_Chi_Minh
```

### 4.8. Khởi động các dịch vụ

```bash
sudo systemctl restart \
    zabbix-server \
    zabbix-agent \
    apache2
```

Cấu hình tự động khởi động cùng hệ điều hành:

```bash
sudo systemctl enable \
    mysql \
    zabbix-server \
    zabbix-agent \
    apache2
```

### 4.9. Thông số Zabbix Frontend

| Thông số | Giá trị |
|---|---|
| Web URL | http://10.96.30.10/zabbix |
| Local URL | http://localhost/zabbix |
| Database Type | MySQL |
| Database Host | localhost |
| Database Port | 3306 |
| Database Name | zabbix |
| Database User | zabbix |
| Database Password | `<DB_PASSWORD>` |
| Zabbix Server Host | localhost |
| Zabbix Server Port | 10051 |
| Zabbix Server Name | SRV-ZABBIX-96 |
| Default Timezone | Asia/Ho_Chi_Minh |

Hoàn thành quá trình khởi tạo Zabbix Frontend theo các thông số trên.

---

## 5. Cấu hình SNMP Trap Receiver trên NMS Server

SNMP Trap Receiver sử dụng `snmptrapd` để tiếp nhận SNMPv3 Trap từ các thiết bị Cisco. Trap Handler xử lý và ghi dữ liệu vào file log để Zabbix SNMP Trapper tiếp nhận.

### 5.1. Cài đặt SNMP Trap Receiver

```bash
sudo apt update

sudo apt install -y snmp snmptrapd tcpdump
```

### 5.2. Tạo thư mục lưu SNMP Traps

```bash
sudo mkdir -p /var/lib/zabbix/snmptraps

sudo touch /var/lib/zabbix/snmptraps/snmptraps.log
```

Cấu hình quyền truy cập:

```bash
sudo chown -R zabbix:zabbix \
    /var/lib/zabbix/snmptraps

sudo chmod 755 \
    /var/lib/zabbix/snmptraps

sudo chmod 640 \
    /var/lib/zabbix/snmptraps/snmptraps.log
```

Cấu hình quyền trên phù hợp khi Trap Handler chạy bằng root hoặc user có quyền ghi file. Nếu dịch vụ `snmptrapd` chạy bằng user riêng, cần cấp quyền ghi file log cho user đó.

### 5.3. Cài đặt Zabbix Trap Handler

Sử dụng Bash Trap Handler từ repository chính thức của Zabbix.

```bash
sudo curl -fsSL \
    https://raw.githubusercontent.com/zabbix/zabbix-docker/7.0/templates/scripts/snmptraps/zabbix_trap_handler.sh \
    -o /usr/sbin/zabbix_trap_handler.sh
```

Cấp quyền thực thi:

```bash
sudo chown root:root /usr/sbin/zabbix_trap_handler.sh

sudo chmod 755 /usr/sbin/zabbix_trap_handler.sh
```

Mở file Trap Handler:

```bash
sudo nano /usr/sbin/zabbix_trap_handler.sh
```

Thiết lập biến đường dẫn lưu Trap:

```bash
ZABBIX_TRAPS_FILE="/var/lib/zabbix/snmptraps/snmptraps.log"
```

Thay thế khai báo `ZABBIX_TRAPS_FILE` hiện có trong script và giữ nguyên phần xử lý Trap còn lại.

Đường dẫn file log phải thống nhất giữa Trap Handler và Zabbix Server.

### 5.4. Dừng dịch vụ SNMP Trap Receiver

Dừng cả socket và service trước khi chỉnh sửa cấu hình SNMPv3 User.

```bash
sudo systemctl stop snmptrapd.socket

sudo systemctl stop snmptrapd.service
```

Việc dừng service giúp tránh ghi đè các thay đổi trong file cấu hình persistent của Net-SNMP.

### 5.5. Cấu hình snmptrapd.conf

Mở file:

```bash
sudo nano /etc/snmp/snmptrapd.conf
```

Cấu hình:

```conf
# Enable authorized SNMPv3 trap processing
authUser log,execute snmp_user_96 priv

# Forward received traps to Zabbix Trap Handler
traphandle default /usr/sbin/zabbix_trap_handler.sh
```

Trong đó:

| Tham số | Chức năng |
|---|---|
| authUser | Cho phép SNMPv3 User nhận và xử lý Trap |
| log | Ghi nhận Trap |
| execute | Cho phép gọi Trap Handler |
| priv | Yêu cầu xác thực và mã hóa SNMPv3 |
| traphandle | Chỉ định chương trình xử lý Trap |
| default | Áp dụng Handler mặc định cho các Trap nhận được |

Không sử dụng `disableAuthorization yes` để bỏ qua xác thực SNMP.

### 5.6. Đăng ký SNMPv3 User theo Engine ID

SNMPv3 Trap sử dụng Engine ID của thiết bị gửi để xác định thông tin xác thực.

Do 8 thiết bị sử dụng cùng SNMP Username nhưng có Engine ID khác nhau, cần đăng ký SNMP User tương ứng với từng Engine ID trên NMS Server.

Mở file persistent configuration:

```bash
sudo nano /var/lib/snmp/snmptrapd.conf
```

Cấu trúc chung:

```conf
createUser -e 0x<ENGINE_ID> snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"
```

Cấu hình theo danh sách 8 thiết bị tại mục 1.2:

```conf
# WAN-R1-96
createUser -e 0x8000000903000CE608C10000 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# WAN-R2-96
createUser -e 0x8000000903000CF76A630000 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# DSW1-96
createUser -e 0x800000090300AABBCC000500 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# DSW2-96
createUser -e 0x800000090300AABBCC000600 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# ASW1-96
createUser -e 0x800000090300AABBCC000700 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# ASW2-96
createUser -e 0x800000090300AABBCC000800 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# ASW3-96
createUser -e 0x800000090300AABBCC000900 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"

# ASW4-96
createUser -e 0x800000090300AABBCC000A00 snmp_user_96 SHA "<AUTH_PASSWORD>" AES "<PRIV_PASSWORD>"
```

**Lưu ý:**

- Thay thế `<AUTH_PASSWORD>` và `<PRIV_PASSWORD>` bằng mật khẩu tương ứng đã cấu hình trên Cisco.
- Engine ID trong file phải trùng với Engine ID được cấu hình trên thiết bị.
- Tiền tố `0x` được sử dụng khi khai báo Engine ID trong Net-SNMP.
- Đối chiếu các Engine ID chưa xác minh trong mục 1.2 trước khi áp dụng.
- Chỉ thêm các `createUser` chưa được đăng ký. Không ghi đè toàn bộ persistent configuration hoặc tạo các User trùng lặp.
- Net-SNMP sẽ chuyển thông tin `createUser` sang dữ liệu xác thực persistent khi xử lý cấu hình.
- Không đưa file persistent chứa thông tin xác thực lên GitHub.

Thiết lập quyền truy cập:

```bash
sudo chmod 600 /var/lib/snmp/snmptrapd.conf
```

### 5.7. Cấu hình Zabbix SNMP Trapper

Mở file:

```bash
sudo nano /etc/zabbix/zabbix_server.conf
```

Bật SNMP Trapper và khai báo đường dẫn Trap Log:

```ini
StartSNMPTrapper=1

SNMPTrapperFile=/var/lib/zabbix/snmptraps/snmptraps.log
```

Các thông số cấu hình Database trong cùng file được giữ nguyên:

```ini
DBHost=localhost
DBName=zabbix
DBUser=zabbix
DBPassword=<DB_PASSWORD>
```

Chỉ chỉnh sửa các tham số tương ứng, không thay thế toàn bộ file `zabbix_server.conf`.

### 5.8. Khởi động các dịch vụ

Khởi động SNMP Trap Receiver theo cơ chế systemd socket activation:

```bash
sudo systemctl enable snmptrapd.socket

sudo systemctl start snmptrapd.socket

sudo systemctl start snmptrapd.service
```

Khởi động lại Zabbix Server để áp dụng cấu hình SNMP Trapper:

```bash
sudo systemctl restart zabbix-server
```

---

## 6. Tổng hợp đường dẫn cấu hình trên NMS Server

| File hoặc thư mục | Chức năng |
|---|---|
| `/etc/zabbix/zabbix_server.conf` | Cấu hình Zabbix Server |
| `/etc/zabbix/zabbix_agentd.conf` | Cấu hình Zabbix Agent mặc định |
| `/etc/zabbix/apache.conf` | Cấu hình Apache cho Zabbix |
| `/etc/zabbix/web/zabbix.conf.php` | Cấu hình Zabbix Frontend |
| `/etc/snmp/snmptrapd.conf` | Cấu hình quyền nhận và xử lý SNMP Trap |
| `/var/lib/snmp/snmptrapd.conf` | Thông tin xác thực SNMPv3 persistent |
| `/usr/sbin/zabbix_trap_handler.sh` | Bash script xử lý SNMP Trap |
| `/var/lib/zabbix/snmptraps/` | Thư mục lưu SNMP Traps |
| `/var/lib/zabbix/snmptraps/snmptraps.log` | File SNMP Trap Log |
| `/var/log/zabbix/zabbix_server.log` | Log hoạt động Zabbix Server |
| `/usr/share/zabbix-sql-scripts/mysql/server.sql.gz` | Zabbix Database Schema |

## 7. Tổng hợp giao thức và cổng dịch vụ

| Giao thức/Dịch vụ | Port | Transport | Chức năng |
|---|---|---|---|---|
| SNMP Polling | 161 | UDP | Thu thập thông tin từ Cisco |
| SNMP Traps | 162 | UDP | Nhận sự kiện từ Cisco |
| HTTP | 80 | TCP | Truy cập Zabbix Web |
| MySQL | 3306 | TCP | Kết nối Database nội bộ |
| Zabbix Agent | 10050 | TCP | Giám sát Ubuntu Server |
| Zabbix Server | 10051 | TCP | Tiếp nhận dữ liệu từ các thành phần Zabbix phù hợp |

---

**Course:** CO3151 – Network Administration

**Group:** 96

**Component:** Network Management System (NMS) – SNMPv3 & SNMP Traps
