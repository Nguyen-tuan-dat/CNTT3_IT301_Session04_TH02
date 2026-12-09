# Phân tích và thiết kế: Techcombank Savings CLI

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Nhập tiền gửi và lãi suất | Tiền gửi là số nguyên từ 1.000.000 đến 10.000.000.000; lãi suất từ 0 đến 20 (%/năm), tối đa 2 chữ số thập phân. Có thể dùng dấu phẩy hoặc dấu chấm. | `Đã lưu: gửi <tiền>, lãi <x.xx>%/năm.` | Tiền sai: `Lỗi: Số tiền phải là số nguyên từ 1.000.000 đến 10.000.000.000`; lãi suất sai: `Lỗi: Lãi suất phải từ 0 đến 20 (%/năm), tối đa 2 chữ số thập phân`. |
| 2. Số dư sau n tháng | Số tháng nguyên từ 1 đến 600 | `Sau <n> tháng: <số dư>.` | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).`; dữ liệu sai: `Lỗi: Số tháng phải là số nguyên từ 1 đến 600`. |
| 3. Số tháng để đạt mục tiêu | Mục tiêu là số nguyên trong giới hạn của `parse_money` | `Cần <k> tháng để đạt <mục tiêu>.` | Đã đạt mục tiêu: k = 0; lãi tháng bằng 0: `Lỗi: Số dư không tăng, không bao giờ đạt mục tiêu`; cần hơn 600 tháng: `Lỗi: Cần hơn 600 tháng để đạt mục tiêu`; mục tiêu sai dùng thông báo lỗi của `parse_money`. |
| 4. Bảng số dư cuối mỗi năm | Số năm nguyên từ 1 đến 50 | Mỗi năm một dòng: `Năm <i>: <tiền>` | Chưa nhập chức năng 1: `Chưa nhập tiền gửi và lãi suất (chức năng 1).`; dữ liệu sai: `Lỗi: Số năm phải là số nguyên từ 1 đến 50`. |
| 5. Thoát | Chọn `5` | `Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!` | Chọn ngoài 1–5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hiện lại menu. |

Quy tắc tính lãi là (đồng, số nguyên):

```text
lãi một tháng = số dư * lãi suất (điểm cơ bản) // 120000
số dư tháng sau = số dư tháng này + lãi một tháng
```

Ví dụ 6,5%/năm tương ứng 650 điểm cơ bản. Lãi được nhập vào gốc mỗi tháng; phép chia `//` làm tròn xuống số nguyên.

## 2. Luồng chương trình

1. Khởi tạo trạng thái tiền gửi và lãi suất là chưa có.
2. In menu, nhận lựa chọn từ 1 đến 5.
3. Với lựa chọn 1, đọc tiền gửi và lãi suất, gọi `parse_money` và `parse_rate`. Chỉ lưu dữ liệu sau khi cả hai hợp lệ; nếu sai thì in `Lỗi: ...` và quay lại menu.
4. Với lựa chọn 2, 3 hoặc 4 khi chưa có dữ liệu, in `Chưa nhập tiền gửi và lãi suất (chức năng 1).`.
5. Với lựa chọn 2, đọc số tháng 1–600, gọi `balance_after`, rồi in số dư cuối kỳ.
6. Với lựa chọn 3, đọc mục tiêu, gọi `months_to_reach`; hàm trả số tháng, hoặc phát sinh `ValueError` nếu không tăng hoặc cần hơn 600 tháng.
7. Với lựa chọn 4, đọc số năm 1–50, gọi `yearly_table`, rồi in từng phần tử theo thứ tự năm.
8. Với lựa chọn 5, in lời cảm ơn và kết thúc. Lựa chọn không hợp lệ in thông báo và quay lại menu.

## 3. Ba hàm đệ quy

| Hàm | Trường hợp cơ sở | Bước đệ quy | Vì sao dừng |
|---|---|---|---|
| `balance_after(principal, rate_bp, months)` | `months <= 0`: trả về số dư hiện tại | Tính lãi tháng hiện tại, cộng vào gốc và gọi lại với `months - 1` | Mỗi lần gọi giảm số tháng đi 1; sau hữu hạn lần sẽ về 0. |
| `months_to_reach(principal, rate_bp, target, months=0)` | Nếu `principal >= target`, trả về số tháng đã dùng | Tính lãi tháng. Nếu lãi bằng 0 thì báo lỗi ngay; nếu còn tăng và chưa vượt giới hạn, gọi lại với số dư mới và `months + 1` | Hoặc đã đạt mục tiêu, hoặc lãi tháng bằng 0 nên dừng ngay, hoặc chạm giới hạn 600 tháng và báo lỗi. Không có nhánh gọi mãi khi số dư không tăng. |
| `yearly_table(principal, rate_bp, years)` | `years <= 0`: trả về danh sách rỗng | Tính số dư sau 12 tháng, đặt số dư đó ở đầu danh sách và gọi lại với số dư mới, `years - 1` | Mỗi lần gọi giảm số năm đi 1; tối đa 50 năm nên kết thúc. |

### Chuỗi tiến triển của `balance_after(100000000, 650, 2)`

```text
balance_after(100000000, 650, 2)
  lãi tháng 1 = 100000000 * 650 // 120000 = 541666
  = balance_after(100541666, 650, 1)
      lãi tháng 2 = 100541666 * 650 // 120000 = 544768
      = balance_after(101086434, 650, 0)
          trả về 101086434
```

## 4. Bẫy lãi suất 0% và số dư không tăng

Lãi suất bằng 0 không nhất thiết là trường hợp duy nhất làm số dư không tăng. Do phép chia lấy phần nguyên, một số dư nhỏ hoặc lãi suất thấp cũng có thể cho:

```text
số dư * lãi suất // 120000 = 0
```

Trong `months_to_reach`, sau khi kiểm tra mục tiêu chưa đạt, chương trình tính lãi tháng. Nếu lãi tháng bằng 0 thì lập tức phát sinh `ValueError("Số dư không tăng, không bao giờ đạt mục tiêu")`; không gọi đệ quy tiếp. Vì vậy chương trình không bị treo.

## 5. Giới hạn 600 tháng và độ sâu đệ quy

`months_to_reach` chỉ gọi bước tiếp theo khi số dư tăng và `months < 600`. Trạng thái đệ quy có bộ đếm từ 0 đến tối đa 600; vì vậy có nhiều nhất **601 tầng lời gọi đang xét** (lời gọi ban đầu ở tháng 0 và trạng thái kiểm tra ở tháng 600). Ở trạng thái tháng 600, nếu mục tiêu chưa đạt thì hàm báo `Cần hơn 600 tháng để đạt mục tiêu` thay vì gọi thêm.

Mức sâu 601 thấp hơn giới hạn đệ quy mặc định thường gặp của Python (khoảng 1.000), do đó tránh được `RecursionError` trong trường hợp được giới hạn này. `balance_after` cũng bị giới hạn đầu vào CLI tối đa 600 tháng; `yearly_table` tối đa 50 năm và mỗi năm tính 12 tháng. Các giới hạn này giữ độ sâu đệ quy trong phạm vi an toàn của bài tập.
