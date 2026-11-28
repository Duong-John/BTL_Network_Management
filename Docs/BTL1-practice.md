# Những Best-pratice cho BTL1:
> Note: Được Gemini NotebookLLM trích xuất từ các slide lý thuyết, chỉ mang tính tham khảo, cần được xác minh thêm 1 lần nữa và mapping vào khi làm BTL1

1. Đồng bộ hóa RSTP Root Bridge và HSRP Active Gateway: Slide Chương 2 & 3 chỉ rõ ở tầng Distribution phải cấu hình Rapid PVST+ cân bằng tải theo VLAN. Cụ thể: Nếu SW-D1-96 là HSRP Active cho VLAN 10, 99 thì nó bắt buộc phải là RSTP Root Bridge Primary cho VLAN 10, 99; tương tự SW-D2-96 là HSRP Active và RSTP Root Bridge Primary cho VLAN 20, 30. Nếu lệch nhau, lưu lượng L2 sẽ phải đi vòng qua đường EtherChannel giữa 2 Switch Distribution trước khi ra khỏi Gateway.

2. Bảo vệ vùng biên Lớp 2 (Access Layer Security): Slide Chương 2 ("Tình huống nhân viên cắm nhầm dây") và Chương 3 nhấn mạnh việc cấu hình PortFast và BPDU Guard trên toàn bộ cổng Access nối xuống PC/Server, và Root Guard trên các cổng Downlink từ Distribution xuống Access để chống Rogue Switch cướp quyền Root.

3. Phòng tránh lỗi LACP Err-Disabled: Slide Chương 2 cảnh báo lỗi lệch mode (Active vs On) gây mất kết nối. Cần thống nhất dùng channel-group X mode active (LACP chuẩn) trên cả hai đầu và đảm bảo đồng nhất cấu hình Trunk/Native VLAN.

4. Bẫy đứt cáp Uplink L3 (Tình huống War Room #1 - Chương 3): Khi cáp nối từ SW-D1 lên R-Border1 bị đứt, nếu không có HSRP Interface Tracking (standby 96 track ... decrement ...) và standby 96 preempt, SW-D1 vẫn giữ quyền Active khiến toàn bộ VLAN do nó quản lý mất kết nối Internet (Blackhole). Đây là điểm ăn điểm tuyệt đối khi làm Failover Test!

5. Ranh giới Lớp 2 và Lớp 3: Từ SW-D1/D2 lên R-Border1/2 phải là các cổng Routed Port (no switchport) chạy định tuyến động (OSPF) thay vì kéo giãn VLAN lên tới Router.
