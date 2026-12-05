# Sản phẩm 2 - Ảnh chứng minh đủ 3 trụ cột AAA (Trần Trung Kiên - 2311744)

## 1. Authentication (Xác thực) - "Bạn là ai?"
| Ảnh | Chứng minh |
|---|---|
| `A1_Radtest_admin96_Accept.png` | FreeRADIUS chấp nhận admin_96 đúng mật khẩu (Access-Accept) |
| `A2_Radtest_operator96_Accept.png` | FreeRADIUS chấp nhận operator_96 (Access-Accept) |
| `A3_Radtest_WrongPassword_Reject.png` | Sai mật khẩu bị từ chối (Access-Reject) |
| `A4_ASW4_Test_AAA_RADIUS_TACACS.png` | Thiết bị Cisco xác thực được với cả RADIUS và TACACS+ |
| `A5_SSH_Login_admin96_operator96_qua_RADIUS.png` | **Đăng nhập admin_96** qua SSH; operator_96 không có tài khoản local trên switch vẫn đăng nhập được → xác thực đi qua RADIUS |
| `A6_Fallback_Local_Khi_Server_Chet.png` | Server AAA tắt: admin_96 vẫn vào bằng tài khoản local, operator_96 bị từ chối (fallback `local`) |

## 2. Authorization (Phân quyền) - "Bạn được làm gì?"
| Ảnh | Chứng minh |
|---|---|
| `Z1_Truoc_AAA_admin96_Local_priv1.png` | Trước AAA: admin_96 (local) chỉ priv 1 |
| `Z2_Sau_AAA_admin96_priv15_operator96_priv1.png` | Sau AAA: RADIUS cấp priv 15 cho admin_96, priv 1 cho operator_96 (`Cisco-AVPair shell:priv-lvl`) |
| `Z3_operator96_Bi_Tu_Choi_Lenh.png` | **User quyền thấp bị từ chối lệnh**: `show clock`, `enable` → "Command authorization failed." (TACACS+) |
| `Z4_admin96_Duoc_Cau_Hinh.png` | admin_96 được vào cấu hình, đổi description interface |

## 3. Accounting (Ghi nhận) - "Bạn đã làm gì?"
| Ảnh | Chứng minh |
|---|---|
| `C1_Radacct_Detail_Start_Stop.png` | **Nội dung `/var/log/freeradius/radacct/10.96.99.14/detail-20261203`**: bản ghi Start/Stop, User-Name, NAS-IP-Address, thời gian, độ dài phiên |
| `C2_Radacct_Du_8_Thiet_Bi.png` | radacct có thư mục cho đủ 8 thiết bị |
| `C3_TACACS_Log_Tung_Lenh.png` | `/var/log/tac_plus.acct`: từng lệnh CLI kèm thời gian, thiết bị, user, IP nguồn, priv-lvl |
| `C4_TACACS_Log_Du_8_Thiet_Bi.png` | Log lệnh có đủ 8 thiết bị |
