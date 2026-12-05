# **Bảng cấu hình SNMP Traps và Triggers**

## **1. Cấu hình SNMP Traps**

Hệ thống sử dụng SNMPv3 với cơ chế `authPriv` để đảm bảo tính xác thực và bảo mật dữ liệu giám sát. Các thiết bị mạng được cấu hình chủ động gửi Trap về Zabbix Server khi xảy ra sự kiện.

| Thông số                | Cấu hình                                  |
| ----------------------- | ----------------------------------------- |
| SNMP Version            | SNMPv3                                    |
| Security Level          | authPriv                                  |
| Authentication Protocol | SHA-1                                     |
| Privacy Protocol        | AES-128                                   |
| Trap Destination        | 10.96.30.10                               |
| Trap Port               | UDP 162                                   |
| Trap Receiver           | snmptrapd                                 |
| Trap Handler            | `/usr/sbin/zabbix_trap_handler.sh`        |
| Trap Log                | `/var/lib/zabbix/snmptraps/snmptraps.log` |
| StartSNMPTrapper        | 1                                         |
| Item Key                | `snmptrap.fallback`                       |

### **1.1. Cấu hình Trap Source**

| Thiết bị  | Trap Source | Trap Destination |
| --------- | ----------- | ---------------- |
| WAN-R1-96 | Loopback0   | 10.96.30.10:162  |
| WAN-R2-96 | Loopback0   | 10.96.30.10:162  |
| DSW1-96   | Loopback0   | 10.96.30.10:162  |
| DSW2-96   | Loopback0   | 10.96.30.10:162  |
| ASW1-96   | Vlan99      | 10.96.30.10:162  |
| ASW2-96   | Vlan99      | 10.96.30.10:162  |
| ASW3-96   | Vlan99      | 10.96.30.10:162  |
| ASW4-96   | Vlan99      | 10.96.30.10:162  |

### **1.2. Các loại SNMP Traps**

| Sự kiện    | OID                    | Ý nghĩa                                        |
| ---------- | ---------------------- | ---------------------------------------------- |
| Link Down  | `.1.3.6.1.6.3.1.1.5.3` | Cổng mạng ngừng hoạt động                      |
| Link Up    | `.1.3.6.1.6.3.1.1.5.4` | Cổng mạng hoạt động trở lại                    |
| Cold Start | `.1.3.6.1.6.3.1.1.5.1` | SNMP Agent khởi động theo cơ chế cold start    |
| Warm Start | `.1.3.6.1.6.3.1.1.5.2` | SNMP Agent tái khởi tạo theo cơ chế warm start |

## **2. Cấu hình Triggers**

Hệ thống kết hợp Trigger tự tạo và Trigger mặc định từ Template Cisco IOS để phát hiện sự cố và cảnh báo tự động.

| ID   | Thiết bị  | Thông số        | Problem  | Recovery | Severity |
| ---- | --------- | --------------- | -------- | -------- | -------- |
| TR01 | WAN-R1-96 | CPU             | > 80%    | < 70%    | Warning  |
| TR02 | WAN-R2-96 | CPU             | > 80%    | < 70%    | Warning  |
| TR03 | WAN-R1-96 | RAM             | > 85%    | < 75%    | Warning  |
| TR04 | WAN-R2-96 | RAM             | > 85%    | < 75%    | Warning  |
| TR05 | WAN-R1-96 | Bandwidth Gi0/0 | > 2 Mbps | < 1 Mbps | Warning  |
| TR06 | WAN-R2-96 | Bandwidth Gi0/0 | > 2 Mbps | < 1 Mbps | Warning  |

### **2.1. Trigger mặc định**

| Trigger                   | Điều kiện cảnh báo                                                | Severity |
| ------------------------- | ----------------------------------------------------------------- | -------- |
| Interface Link Down       | Cổng mạng chuyển sang trạng thái Down theo điều kiện của Template | Average  |
| Device has been restarted | Uptime dưới 10 phút                                               | Warning  |

Trigger Link Down mặc định được ưu tiên sử dụng nhằm tận dụng cơ chế Low-Level Discovery và tránh cảnh báo trùng lặp với Trigger tự tạo.

## **3. Cơ chế Hysteresis và hạn chế cảnh báo liên tục**

Hysteresis sử dụng hai ngưỡng khác nhau cho điều kiện phát sinh và khôi phục sự cố nhằm hạn chế cảnh báo liên tục khi thông số dao động quanh ngưỡng.

| Thông số  | Ngưỡng Problem  | Ngưỡng Recovery | Thời gian lấy trung bình |
| --------- | --------------- | --------------- | ------------------------ |
| CPU       | 80%             | 70%             | 3 phút                   |
| RAM       | 85%             | 75%             | 3 phút                   |
| Bandwidth | 2.000.000 bit/s | 1.000.000 bit/s | 1 phút                   |

Ví dụ đối với Bandwidth:

- Lưu lượng vượt 2 Mbps: phát sinh PROBLEM.
- Lưu lượng giảm xuống 1,5 Mbps: duy trì PROBLEM.
- Lưu lượng cả hai chiều giảm xuống dưới 1 Mbps: chuyển sang RESOLVED.

### **Cấu hình quản lý sự kiện**

| Thông số                 | Cấu hình            |
| ------------------------ | ------------------- |
| PROBLEM event generation | Single              |
| OK event generation      | Recovery expression |
| OK event closes          | All problems        |
| Allow manual close       | Disabled            |
| Kênh cảnh báo            | Telegram            |
| Thông báo                | PROBLEM và RESOLVED |

Cơ chế Hysteresis kết hợp với chế độ Single giúp hạn chế phát sinh sự kiện trùng lặp và giảm cảnh báo dư thừa. Dashboard áp dụng nguyên tắc Zero-Event, chỉ hiển thị các sự cố đang tồn tại và tự động loại bỏ khỏi danh sách hiển thị khi sự cố được giải quyết.

*Lưu ý: Ngưỡng Bandwidth 2 Mbps và 1 Mbps được lựa chọn để phù hợp với môi trường kiểm thử GNS3. Các bảng trên mô tả cấu hình triển khai, không thay thế kết quả kiểm thử thực tế.*