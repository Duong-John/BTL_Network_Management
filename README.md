![Version](https://img.shields.io/badge/Project-1_&_2-blue.svg)
![Status](https://img.shields.io/badge/Status-In_progress-orange.svg)
![Platform](https://img.shields.io/badge/Framework-GNS3-0078D6.svg)

# Bài tập lớn - Quản trị Mạng (Network Management Project)
## Bài tập lớn 1:
Thiết kế và triển khai hạ tầng mạng Doanh nghiệp dự phòng cao. Mục tiêu hướng đến xây dựng hạ tầng mạng mô hình 3 lớp (Core, Distribution, Access) bền vững, loại bỏ các điểm lỗi đơn lẻ. Các nội dụng chính cần thực hiện bao gồm: Quy hoạch vùng địa chỉ IPAM sử dụng kỹ thuật VLSM và phân vùng VLAN/Inter, VLAN Routing. Cấu hình dự phòng Lớp 2: RSTP (chống bão Broadcast) và EtherChannel (LACP) gộp kênh băng thông. Cấu hình dự phòng Lớp 3 Gateway: HSRP hoặc VRRP với cơ chế chia tải chéo 
(Active/Standby Load Balancing) giữa các VLAN.

## Bài tập lớn 2:
Triển khai NMS giám sát tập trung, Bảo mật AAA và Tự động hóa NetDevOps. 
- Giám sát và tối ưu hiệu suất hệ thống mạng; đảm bảo an ninh truy cập (AAA) và tự động hóa vận hành mạng (NetDevOps) dựa trên đồ hình mạng doanh nghiệp đã cho. Các kỹ thuật chính có thể kể như sau. Giám sát NMS Tập trung & Phân tích Lưu lượng: Cấu hình SNMPv3 trên các Router/Switch và dựng máy chủ NMS tập trung (Zabbix, PRTG hoặc Cacti). Thiết kế Dashboard theo dõi tài nguyên (CPU, RAM, băng thông cổng qua OID/MIB) và cấu hình gửi cảnh báo tự động qua Email hoặc Telegram khi vượt ngưỡng (Threshold).

- Cấu hình NetFlow đẩy dữ liệu về Collector để phân tích lưu lượng ứng dụng và xác định Top Talkers. Bảo mật AAA (RADIUS / TACACS+):Dựng máy chủ AAA (như FreeRADIUS) để kiểm soát đăng nhập thiết bị (Authentication), phân quyền câu lệnh CLI (Authorization) và ghi nhật ký tác vụ quản trị viên (Accounting).   

- Tự động hóa Mạng (NetDevOps):Viết kịch bản Python (dùng thư viện Netmiko hoặc NAPALM) hoặc Ansible Playbook để thực hiện 2 tác vụ: Tự động sao lưu định kỳ file cấu hình (running-config) của toàn bộ thiết bị về máy chủ tập trung. Đẩy cấu hình hàng loạt xuống toàn bộ hệ thống (ví dụ: tạo VLAN mới, cập nhật mật khẩu).  

## Topology:
![Topology](Images/Topology.png)

### Vai trò của các Server:
- **SRV-ZABBIX-96**: Phụ trách Giám sát (NMS & NetFlow). Đóng vai trò quan sát: theo dõi CPU, RAM, lưu lượng cổng qua SNMPv3, phân tích Top Talkers qua NetFlow và bắn cảnh báo Telegram/Email khi có sự cố.

- **SRV-RADIUS-96**: Phụ trách Bảo mật (AAA). Đóng vai trò bảo vệ: kiểm soát ai được đăng nhập vào thiết bị (Authentication), được gõ lệnh gì (Authorization) và ghi nhật ký thao tác (Accounting).

- **SRV-ANSIBLE-96**: Tự động hóa (NetDevOps). Đóng vai trò tự động hóa: thay vì kỹ sư phải SSH thủ công vào từng Router/Switch để copy-paste lệnh (dễ gõ nhầm, mất thời gian), máy chủ này dùng Python và Ansible điều khiển hàng loạt thiết bị cùng lúc qua SSH.

## Cấu trúc thư mục kho lưu trữ (`main`)

```text
├───.github
│   └───workflows
├───Config_Log
│   ├───Access switch
│   ├───Dis-Switch
│   ├───PC
│   ├───Server
│   │   ├───SRV-ANSIBLE-96
│   │   │   ├───Ansible_Playbook
│   │   │   └───NetDevOps
│   │   ├───SRV-RADIUS-96
│   │   └───SRV-ZABBIX-96
│   └───WAN-Router
├───Docs
│   ├───CI_CD
│   ├───NetDevOps_Ansible_Playbook_Duong
│   ├───NetFlow_Nghia
│   └───NMS_IMP_Huy
│       └───NMS_IMP
├───Images
│   ├───Duong
│   ├───Huy
│   └───Kien
│       └───AAA_3_Tru_Cot
│           ├───1_Authentication
│           ├───2_Authorization
│           └───3_Accounting
├───netdevops
│   ├───ansible
│   ├───ci
│   └───scripts
├───Results_Dump
│   ├───SRV-RADIUS-96
│   │   ├───freeradius
│   │   └───tacacs
│   ├───SRV-ZABBIX-96
│   └───WAN-Router
└───Test
```

### Giải thích chức năng từng thư mục

| Thư mục | Vai trò & Nội dung lưu trữ |
| :--- | :--- |
| **`.github/workflows/`** | Chứa các tệp cấu hình pipeline GitHub Actions: `ci.yml` (kiểm tra cú pháp, policy BTL2, quét secret trên cloud) và `cd.yml` (triển khai tự động, smoke test, auto-snapshot qua Self-Hosted Runner `SRV-ANSIBLE-96`). |
| **`Config_Log/`** | Lưu trữ cấu hình (`running-config`) và nhật ký hệ thống xuất thủ công phân loại theo từng tầng thiết bị: `WAN-Router` (`WAN-R1/R2-96`), `Dis-Switch` (`DSW1/2-96`), `Access switch` (`ASW1-4-96`), `PC` và cụm 3 máy chủ Ubuntu (`SRV-ANSIBLE-96`, `SRV-RADIUS-96`, `SRV-ZABBIX-96`). |
| **`Docs/`** | Tài liệu hướng dẫn kỹ thuật, đặc tả triển khai và báo cáo thành phần chia theo từng mảng phụ trách: quy trình `CI_CD`, `NetDevOps_Ansible_Playbook_Duong`, `NetFlow_Nghia` và `NMS_IMP_Huy` (Zabbix + SNMPv3 + cảnh báo Telegram). |
| **`Images/`** | Kho lưu trữ ảnh chụp màn hình làm bằng chứng cho báo cáo và slide, phân tách theo thành viên (`Duong`, `Huy`) và bộ minh chứng 3 trụ cột AAA của `Kien` (`1_Authentication`, `2_Authorization`, `3_Accounting`). |
| **`netdevops/`** | Mã nguồn tự động hóa mạng chuẩn hóa (Source of Truth) phục vụ CI/CD: `ansible/` (Playbooks `.yml`, `inventory.ini`, `ansible.cfg`), `ci/` (`ci_policy_check.py` kiểm tra quy chuẩn nhóm 96 & chặn lộ token) và `scripts/` (script Python Netmiko và Bash đồng bộ backup GitOps). |
| **`Results_Dump/`** | Lưu các tệp dữ liệu kết xuất thực tế sau vận hành và kiểm thử dịch vụ: cấu hình `freeradius` và `tacacs` trên `SRV-RADIUS-96`, dữ liệu xuất từ `SRV-ZABBIX-96` và thông số kiểm tra trên `WAN-Router`. |
| **`Test/`** | Chứa các kịch bản kiểm thử chức năng, nhật ký nghiệm thu và dữ liệu chạy thử nghiệm tổng hợp của toàn hệ thống. |

## Quy hoạch IPAM - VLSM & Danh sách đấu nối cổng:
* Đây là bảng quy hoạch địa chỉ IPAM và chia mạng con VLSM.
[IPAM - VLMS](Docs/ipam_vlsm_subnetting_plan.md)

* Đây là bảng đấu nối cáp mạng.
[Port mapping](Docs/master_patching_matrix.md)

## Báo cáo:
Các file PDF và Slide trình bày về Bài tập lớn 1.
[PDF](Docs/BTL1_Report_Nhom96.pdf)
[Slide](Docs/BTL1_Slide_Nhom96.pdf)

## Best-Practice (Trích xuất từ Slide lý thuyết):
* Những Best Practice khi thiết kế cho Layer 2 và Layer 3:
[BTL1 Best Practice](Docs/BTL1-practice.md)

* Những Best Pratice khi thiết kế các hệ thống liên quan Giám sát, Phân tích lưu lượng, Phân quyền và Tự động hóa trong Quản trị mạng:
[BTL2 Best Practice](Docs/BTL2-practice.md)

## Thành viên - Nhiệm vụ:
> Note: Project folder là 'BTL_v0'
### Phân công BTL1:
1. Dương:
- [x] Thiết kế Topology trên GNS3 Server (IOU L2/L3, Ubuntu 22.04).
- [x] Quy hoạch bảng IPAM/VLSM chi tiết cho dải 10.96.0.0/16 (VLAN 10, 20, 30, 99 + các subnet /30 P2P).
- [x] Cấu hình cặp WAN-R1-96 & WAN-R2-96: OSPF, NAT Overload ra Cloud Internet.
- [x] Kiểm tra và giám sát tiến độ Bài tập lớn 1.
> Note: Khi mở console của 2 con Router sẽ yêu cầu đăng nhập, với username: admin_96 và password là: Pass_96@CO3151

2. Huy
- [x] Phụ trách 4 Switch Access (SW-A1-96 đến SW-A4-96).
- [X] Cấu hình VLAN 10, 20, 30, 99, Trunking 802.1Q, đồng bộ Native VLAN.
- [x] Kích hoạt PortFast & BPDU Guard trên các cổng nối PC/Server.
- [x] Vẽ sơ đồ cây RSTP (Root/Designated/Alternate Port) cho báo cáo.

3. Nghĩa
- [x] Phụ trách cặp Multilayer Switch (SW-D1-96, SW-D2-96) và đường High-Speed EtherChannel LACP nối giữa chúng.
- [x] Cấu hình SVI Inter-VLAN Routing (10, 20, 30, 99) và OSPF nối lên 2 Border Router.
- [x] Cấu hình HSRP Group 96 (VIP .254) chia tải chéo (D1 Active VLAN 10, 99; D2 Active VLAN 20, 30) kèm preempt & Interface Tracking.
- [x] Cấu hình RSTP Root Bridge Primary/Secondary đồng bộ với HSRP và bật Root Guard.

4. Kiên
- [x] Phụ trách các máy trạm PC (VLAN 10, 20) và 3 máy chủ Ubuntu (kèm Linux Bonding) (VLAN 30) ở mức kết nối mạng cơ bản.
- [x] Thực thi kịch bản Failover Test (ngắt cổng Uplink, tắt Switch Distribution), đo thời gian hội tụ 1–2s bằng ping/traceroute.
- [x] Xuất toàn bộ running-config, biên tập Báo cáo BTL1_BaoCao_NhomXX.pdf và Slide BTL1_Slide_NhomXX.pptx.

### Phân công BTL2:
#### Sơ đồ làm việc:
```mermaid
flowchart TD
    %% ĐỊNH NGHĨA STYLE
    classDef seq fill:#ffe8e8,stroke:#d93025,stroke-width:2px,color:#202124
    classDef par fill:#e6f4ea,stroke:#1e8e5a,stroke-width:2px,color:#202124
    classDef sync fill:#fef7e0,stroke:#f9ab00,stroke-width:2px,color:#202124

    %% PHA 0: TUẦN TỰ
    subgraph P0 ["PHA 0: KIỂM TRA HẠ TẦNG - DƯƠNG"]
        direction TB
        P0_1["1. Kiểm tra lại 6 Switch: bật SSHv2 + ip domain-name,<br/>chỉnh arp timeout 300, sửa trùng privilege, Po1 native vlan 999"]:::seq
        P0_2["2. Kiểm tra lại 3 Ubuntu VM: cập nhật /etc/hosts, ~/.ssh/config;<br/>cài GUI + Google Chrome lên SRV-ZABBIX-96"]:::seq
        P0_3["3. Lưu write memory toàn bộ 8 thiết bị &<br/>Snapshot / Backup Project GNS3 gốc"]:::seq
        P0_1 --> P0_2 --> P0_3
    end

    %% PHA 1: SONG SONG 4 LUỒNG
    subgraph P1 ["PHA 1: DỰNG 4 DỊCH VỤ LÕI - SONG SONG 4 THÀNH VIÊN"]
        direction TB

        subgraph L1 ["Luồng 1: Dương (SRV-ANSIBLE-96)"]
            D1["Cài Python venv (netmiko/napalm) + Ansible"]:::par
            D2["Viết backup_config_96.py (8 thiết bị) &<br/>push_vlan_96.py (6 Switch) + check Hostname '96'"]:::par
            D3["Viết Playbook .yml (đẩy cấu hình nền,<br/>tạo VLAN, đổi mật khẩu hàng loạt)"]:::par
            D1 --> D2 --> D3
        end

        subgraph L2 ["Luồng 2: Huy (SRV-ZABBIX-96 - Port 80)"]
            H1["Cài Zabbix Server + DB + Web UI"]:::par
            H2["Bật SNMPv3 authPriv (snmp_user_96) & Traps<br/>trên 8 thiết bị (nhờ Ansible đẩy hàng loạt)"]:::par
            H3["Dựng NMS_Dashboard_Group_96 (Zero-Event),<br/>Trigger Hysteresis & nối Telegram/Email"]:::par
            H1 --> H2 --> H3
        end

        subgraph L3 ["Luồng 3: Nghĩa (Collector + Router Biên)"]
            N1["Cài NetFlow Collector trên SRV-ZABBIX-96<br/>(Port 3000/9996 - chạy sau khi Huy xong apt)"]:::par
            N2["Bật NetFlow v9 trên Uplink biên WAN-R1/R2<br/>& dựng Node Linux phát tải (iperf3/curl)"]:::par
            N1 --> N2
        end

        subgraph L4 ["Luồng 4: Kiên (SRV-RADIUS-96 + ASW4-96)"]
            K1["Cài FreeRADIUS (admin_96 + user quyền thấp)<br/>& tac_plus trên SRV-RADIUS-96"]:::par
            K2["Test cục bộ (radtest) & áp thí điểm<br/>aaa new-model (fallback local) lên duy nhất ASW4-96"]:::par
            K1 --> K2
        end
    end

    %% PHA 1.5: HỢP NHẤT PHẦN CỦA HUY + NGHĨA
    subgraph P15 ["PHA 1.5: TEST LIÊN KẾT DRILL-DOWN (HUY + NGHĨA)"]
        HN["Nghĩa phát tải lớn qua WAN-R1/R2 -> Zabbix của Huy báo vượt ngưỡng<br/>& gửi Telegram -> Nghĩa mở NetFlow bắt Top Talkers & 5-Tuple"]:::sync
    end

    %% PHA 2: TUẦN TỰ TÍCH HỢP
    subgraph P2 ["PHA 2: TÍCH HỢP AAA & ACL TOÀN MẠNG (TUẦN TỰ)"]
        direction TB
        T1["1. Kiên áp aaa new-model (giữ fallback local) &<br/>ACL bảo vệ VTY/Server Farm (mở VLAN 30, 99) lên đủ 8 thiết bị"]:::seq
        T2["2. Dương chạy lại backup_config_96.py & Ansible qua AAA<br/>(nghiệm thu NetDevOps + tạo log Accounting thật cho Kiên)"]:::seq
        T3["3. Huy & Nghĩa xác nhận SNMPv3 (UDP 161/162) &<br/>NetFlow (UDP 2055) không bị ACL mới chặn"]:::seq
        T1 --> T2 --> T3
    end

    %% PHA 3: ĐÓNG GÓI & DEMO
    subgraph P3 ["PHA 3: ĐÓNG GÓI SẢN PHẨM & QUAY VIDEO DEMO"]
        direction TB
        G1["Song song: Huy dump DB Zabbix | Kiên xuất config FreeRADIUS/tac_plus |<br/>Dương gom script Python/Ansible | Kiên + Nghĩa ghép Báo cáo & Slide"]:::par
        G2["Tuần tự chốt cuối (Dương + Huy + Kiên): Quay Video Demo 3-5 phút,<br/>test Playbook đổi mật khẩu hàng loạt cuối cùng & nén BTL2_Nhom96.zip"]:::seq
        G1 --> G2
    end

    %% LUỒNG CHUYỂN PHA
    P0_3 ==> D1 & H1 & K1
    H1 -. "Xong apt Zabbix (mở khóa dpkg)" .-> N1
    H3 & N2 ==> HN
    D3 & HN & K2 ==> T1
    T3 ==> G1
```
#### Chi tiết hơn về công việc từng thành viên:
1. Dương: `SRV-ANSIBLE-96`
- [x] Kiểm tra 6 Switch (SSHv2, ip domain-name, arp timeout 300, sửa trùng privilege, Po1 native vlan 999). Trên 3 máy Server thì /etc/hosts + ~/.ssh/config trên 3 Server, 
- [x] Cài GUI + Chrome lên `SRV-ZABBIX-96`.
- [x] Cài môi trường Python venv (netmiko/napalm) + `Ansible` trên `SRV-ANSIBLE-96`.
- [x] Viết `backup_config_96.py` và `push_vlan_96.py`: có Header 4 thành viên, Safety Hostname Check (không chứa "96" gọi `sys.exit()` in đúng câu `"Lỗi: Thiết bị không thuộc sở hữu của Nhóm 96!"`), bọc `try...except, os.makedirs('/backups/Group_96/', exist_ok=True)`, lưu đúng mẫu `running-config_<Hostname>.cfg`, và gọi `save_config()` sau khi đẩy cấu hình.
- [x] Tách phạm vi: `backup_config_96.py` chạy đủ 8 thiết bị; `push_vlan_96.py` chỉ chạy trên 6 Switch (DSW1–2, ASW1–4).
- [x] Viết Ansible Playbooks (.yml, đủ Header 4 thành viên): hỗ trợ đẩy cấu hình nền (SNMPv3/NetFlow nếu cần), tạo VLAN hàng loạt và đổi password hàng loạt.
- [x] CI/CD, Crontab tự động kéo cấu hình mỗi 30 phút và push lên `auto-backups` khi có khác biệt

Sản phẩm:
- [x] Thư mục script Python & Playbook .yml.
- [x] Ảnh/log chạy backup thành công 8 file trong /backups/Group_96/.
- [x] Ảnh/log negative test chứng minh dừng khi sai Hostname.
- [x] Ảnh/log đẩy VLAN & đổi mật khẩu hàng loạt thành công.
- [x] Nháp mục NetDevOps cho Báo cáo & Slide.

> Note: Trình bày về bài test kiểm thử NetDevOps cho Backup và Push tại [Test NetDevOps](Docs/Duong/ANSIBLE-NetDevOps-Test-Explain.md)"

2. Huy: `SRV-ZABBIX-96`
- [X] Cài Zabbix Server + DB + Web trên `SRV-ZABBIX-96`.
- [X] Cấu hình SNMPv3 authPriv (snmp_user_96, auth sha, priv aes 128) và SNMP Traps trên cả 8 thiết bị Cisco (AI suggest maybe phối hợp với Dương đẩy bằng Ansible cho nhanh) - Đã thực hiện cấu hình bằng tay trên 8 thiết bị.
- [X] Dựng NMS_Dashboard_Group_96 theo Zero-Event Principle: chia rõ 3 khối CPU (%), RAM (%), Interface Bandwidth (In/Out bps), màu trung tính khi bình thường.
- [X] Tạo Trigger áp dụng Hysteresis (Problem + Recovery expression) và chống bão cảnh báo (Single event / Time window).
- [X] Tích hợp Telegram Bot / Email nhận cảnh báo tự động cho cả sự cố Link Down và vượt ngưỡng Bandwidth (phối hợp bài test tải với Nghĩa). - Đã tích hợp Telegram Bot.

Sản phẩm:
- [ ] File dump DB / cấu hình xuất từ Zabbix Server.
- [X] Ảnh chụp NMS_Dashboard_Group_96
- [X] Bảng cấu hình SNMPv3, Traps, Triggers (có Hysteresis).
- [X] Ảnh tin nhắn cảnh báo Telegram/Email thực tế.
- [ ] Nháp mục NMS cho Báo cáo & Slide.

3. Nghĩa: NetFlow Collector (cài chung trên `SRV-ZABBIX-96`, thống nhất port với Huy) + Node phát tải
- [ ] Cài NetFlow Collector (nfdump/nfsen hoặc ntopng) lắng nghe UDP 2055/9996 trên `SRV-ZABBIX-96`.
- [ ] Chỉ bật Flexible NetFlow / NetFlow v9 trên các cổng Uplink/Gateway biên trọng yếu của `WAN-R1-96`, `WAN-R2-96` (và kiểm tra SVI trên DSW1/2 nếu IOU hỗ trợ; không bật trên ASW1–4).
- [ ] Triển khai 1 node Linux nhẹ (có thể là Ubuntu) thay tạm VPCS hoặc tận dụng Server Farm để sinh tải thực tế (iperf3, curl, truyền file SCP/HTTP). (Cái này là vì VPCS của GNS3 ko có lệnh iperf3, curl nếu tui nhớ không nhầm).
- [ ] Phối hợp với Huy thực hiện bài Drill-Down: sinh tải gây vượt ngưỡng trên Zabbix -> mở NetFlow chỉ mặt Top Talkers & 5-Tuple.
- [ ] Backup với Kiên: Hỗ trợ dựng Slide BTL2 và biên tập hình ảnh kỹ thuật.

Sản phẩm:
- [ ] File cấu hình NetFlow Exporter trên Router/DSW & Collector.
- [ ] Ảnh biểu đồ phân tích băng thông theo ứng dụng (5-Tuple) và bảng Top Talkers.
- [ ] Ảnh chuỗi minh họa Drill-Down (từ Zabbix -> NetFlow).
- [ ] Nháp mục NetFlow + phần Slide hỗ trợ Kiên.

4. Kiên: `SRV-RADIUS-99` (10.96.30.20) + Tích hợp Báo cáo & Video Demo
- [X] Cài FreeRADIUS trên `SRV-RADIUS-96`: cấu hình tài khoản admin_96 (priv-lvl=15), thêm 1 tài khoản hạn chế quyền (vd operator_96, priv-lvl=1), cấu hình clients.conf cho dải thiết bị mạng, bật radacct detail log.
- [X] Cài thêm tac_plus (nhẹ) trên cùng máy để demo CLI Command Authorization & Command Accounting (hoặc chứng minh phân quyền mức priv-lvl qua FreeRADIUS + lệnh qua TACACS+).
- [X] Test thí điểm `aaa new-model` trên duy nhất `ASW4-96` (luôn có fallback group radius local và giữ 1 phiên Console đặc quyền).
- [ ] Triển khai AAA và ACL bảo vệ VTY/Server Farm lên đủ 8 thiết bị (bắt buộc mở dải 10.96.30.0/24 và 10.96.99.0/24 cho SSH, SNMP, NetFlow, RADIUS).
- [ ] Tổng hợp Báo cáo (BTL2_BaoCao_Nhom96.pdf), hoàn thiện Slide cùng Nghĩa, chủ trì quay & dựng Video Demo 3–5 phút (BTL2_Demo_Nhom96.mp4).

Sản phẩm:
- [ ] File cấu hình xuất từ FreeRADIUS (users, clients.conf, tac_plus.conf).
- [ ] Ảnh chứng minh đủ 3 trụ cột AAA: đăng nhập admin_96, bị từ chối lệnh khi dùng user quyền thấp, và nội dung log `/var/log/freeradius/radacct/.../detail`
- [ ] Bộ nộp cuối BTL2_Nhom96.zip hoàn chỉnh (.gns3, /Source_and_Scripts/, PDF, PPTX, MP4).

<!-- ## Other instruction (Old):
Đây là link cũ tới Google Docs, hướng dẫn kết nối chạy GNS3 hồi đó nhé.
[GNS3 Connect](https://docs.google.com/document/d/1U1Dwx6KiZu_nerVl645Fl6TAiWpagkVSutSBnBSF7dM/edit?usp=sharing) -->
