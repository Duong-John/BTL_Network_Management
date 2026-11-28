# Những Best-pratice cho BTL1:
> Note: Được Gemini NotebookLLM trích xuất từ các slide lý thuyết, chỉ mang tính tham khảo. Nội dung này là bản thô, bản phân công trong README.md đã có take into account những vấn đề được nêu dưới đây rồi nên mấy ông có thể check, xác minh lại trong lúc làm bài 1 lần nữa cho chắc. Nội dung được trích xuất bợi Gemini Notebook LLM từ các Slide lý thuyết.

## 1. Giám sát NMS Zabbix & SNMPv3 (Performance & Fault Management)
- Thiết lập bảo mật tối đa cho SNMPv3 (AuthPriv): Khác với SNMPv1/v2c truyền community string dạng bản rõ (plaintext) rất dễ bị bắt lén gói tin 9, 16, SNMPv3 bắt buộc phải cấu hình ở cấp độ authPriv (xác thực toàn vẹn bằng SHA/MD5 và mã hóa tải trọng dữ liệu bằng AES/DES) 9, 16. Tên người dùng SNMPv3 phải tuân thủ đúng quy tắc hằng số nhóm: snmp_user_M (hoặc community_M nếu dùng cho bẫy sự kiện phụ trợ) 1.

- Tránh bão cảnh báo (Alarm Storm) & Hiện tượng Flapping: Khi cấu hình Trigger cảnh báo trên Zabbix, hãy áp dụng nguyên lý toán học Hysteresis 10: thiết lập hai ngưỡng kích hoạt riêng biệt gồm Ngưỡng tăng (Rising Threshold) (ví dụ: CPU > 80%) và Ngưỡng hạ (Falling Threshold) (ví dụ: chỉ gỡ cảnh báo khi CPU đã giảm về dưới 60%) để tránh hệ thống liên tục bắn thông báo lặp lại khi chỉ số dao động quanh một mốc 10. Cấu hình gom cụm sự kiện (Event Correlation / Deduplication) trong một khoảng thời gian nhất định (Time Window) để chỉ kích hoạt 1 cảnh báo duy nhất gửi tới Telegram/Email thay vì hàng trăm thông báo rác làm tê liệt kỹ sư vận hành (Alarm Fatigue) 14, 17, 18.

- Áp dụng Nguyên lý "Không sự kiện" (Zero-Event Principle) trên Dashboard: Đặt tên Dashboard chính xác là NMS_Dashboard_Group_M 1. Tránh lạm dụng biểu đồ màu sắc sặc sỡ gây "mù màu" thông tin 15. Bố cục nên chia rõ 3 nhóm thông số cốt lõi: CPU Utilization (%), RAM Utilization (%), và Lưu lượng các Interface trọng yếu (bps/In/Out) 3, 5. Trạng thái bình thường hiển thị màu trung tính (xám/xanh dịu); màu Đỏ (Critical) và Vàng (Warning) chỉ xuất hiện khi có sự kiện vi phạm ngưỡng ưu tiên 15.

- Bắt buộc có bằng chứng thông báo tự động: Đề bài yêu cầu chụp màn hình nhận tin nhắn tự động từ Telegram Bot hoặc Email khi thiết bị gặp sự cố vượt ngưỡng giả lập 3, 5. Do đó, hãy tích hợp Webhook của Telegram vào Media Type của Zabbix từ sớm để kiểm thử độ trễ gửi tin.

## 2. Phân tích Lưu lượng NetFlow (Accounting & Traffic Analysis)
- Hiểu đúng vai trò bổ trợ giữa SNMP và NetFlow: SNMP chỉ cho biết mức độ chiếm dụng tổng thể (băng thông đạt 90% hay 100%) nhưng mù trước bản chất ứng dụng 16, 19. NetFlow đóng vai trò bóc tách siêu dữ liệu 5-Tuple (Source IP, Destination IP, Source Port, Destination Port, L4 Protocol) 11, 12. Bạn cần chứng minh được kỹ năng Drill-Down: từ đồ thị SNMP thấy nghẽn băng thông, mở NetFlow Collector lên để chỉ mặt đặt tên máy trạm nào (Top Talkers) và ứng dụng nào (HTTP, SFTP, Video Streaming,...) đang gây quá tải 16, 20.

- Tối ưu hóa Flow Exporter trên Router/Switch: Chỉ kích hoạt NetFlow trên các cổng Gateway hoặc cổng Uplink biên trọng yếu (hướng ingress hoặc egress). Tránh bật bừa bãi trên toàn bộ các cổng Access vì việc duy trì bảng trạng thái phiên (Stateful flow cache) sẽ làm tiêu tốn tài nguyên CPU/RAM của thiết bị ảo hóa trong GNS3/EVE-NG 11, 12. Đảm bảo cấu hình cổng đích đẩy bản tin Flow UDP (thường là UDP 2055 hoặc 9996) thông suốt tới máy chủ Flow Collector.

## 3. Xác thực & Phân quyền Quản trị AAA FreeRADIUS (Security Management)
- Authentication (Xác thực): Tạo tài khoản đúng định dạng admin_M trên file cấu hình người dùng của FreeRADIUS (users) 1, 3, 5, 21. Đảm bảo khi đăng nhập vào thiết bị mạng qua SSH/Console, thiết bị phải truy vấn về FreeRADIUS Server thay vì chỉ đối soát database cục bộ 5, 7, 21.

- Authorization (Phân quyền): Phân quyền Privilege Level cho tài khoản (ví dụ gán Level 15 hoặc phân quyền tập lệnh CLI được phép thực thi) 3, 5, 21.

- Accounting (Ghi nhật ký tác vụ): Bắt buộc bật tính năng Accounting (aaa accounting exec default start-stop group radius và aaa accounting commands 15 ...) 3, 5.

- Lưu ý kiểm tra File Log thực tế: Hãy trích xuất và chụp màn hình nội dung tệp tin log của FreeRADIUS (/var/log/freeradius/radacct/.../detail) 5. File này phải ghi rõ ràng thời gian đăng nhập, địa chỉ IP máy trạm, username admin_M và các lệnh đã thực thi để làm bằng chứng cho phần Báo cáo kỹ thuật 1, 5, 21.

- Dự phòng đăng nhập cục bộ (Fail-safe Fallback): Luôn thêm phương thức xác thực cục bộ local ở cuối chuỗi phương thức AAA (ví dụ: aaa authentication login default group radius local) để nếu máy chủ FreeRADIUS bị tắt hoặc mất mạng, bạn vẫn có thể đăng nhập bằng tài khoản enable secret cục bộ mà không bị khóa cứng toàn bộ thiết bị.

## 4. Tự động hóa Mạng NetDevOps (Python / Ansible)
- Tuân thủ tuyệt đối 2 quy tắc "sống còn" trong mã nguồn Python:
Header chú thích đầy đủ: Ở ngay đầu file script (backup_config_M.py và push_vlan_M.py), phải có block comment ghi rõ Danh sách MSSV + Họ tên đầy đủ của tất cả thành viên trong nhóm 2.

- Hàm kiểm tra Hostname an toàn (Safety Hostname Check): Trước khi thực hiện bất kỳ lệnh gửi cấu hình hay lưu trữ nào, script bắt buộc phải đọc Hostname thực tế của thiết bị (sử dụng lệnh send_command("show running-config | include hostname") hoặc qua thuộc tính của Netmiko) 2. Kiểm tra xem chuỗi Hostname có chứa hằng số \\(M\\) của nhóm mình hay không. Nếu không trùng khớp, phải gọi ngay sys.exit() và in ra đúng thông báo lỗi: "Lỗi: Thiết bị không thuộc sở hữu của Nhóm M!" 2.

- Xử lý thư mục lưu trữ Backup trên Linux: Kết quả backup bắt buộc phải được lưu vào đường dẫn dạng: /backups/Group_M/running-config_[Hostname].cfg 1, 2. Trong script Python, nên sử dụng os.makedirs('/backups/Group_M/', exist_ok=True) để tự động tạo thư mục nếu chưa tồn tại, tránh phát sinh lỗi FileNotFoundError.

- Kỹ thuật viết Script NetDevOps tin cậy: Cơ chế Try...Except: Bọc các kết nối SSH bằng khối try...except (NetmikoTimeoutException, NetmikoAuthenticationException) để khi một thiết bị gặp sự cố ngắt kết nối, script không bị crash giữa chừng mà vẫn tiếp tục xử lý các thiết bị tiếp theo trong danh sách.

- Tự động lưu cấu hình (Write Memory): Sau khi chạy script đẩy cấu hình hàng loạt (push_vlan_M.py), luôn gửi kèm lệnh copy running-config startup-config (hoặc gọi hàm save_config()) để cấu hình mới không bị mất khi khởi động lại thiết bị.






