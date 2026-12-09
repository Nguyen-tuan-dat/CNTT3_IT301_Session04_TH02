"""Chương trình menu dòng lệnh tiết kiệm tích lũy Techcombank. Chạy: python main.py"""
from tiet_kiem import money, parse_money, parse_rate, balance_after, months_to_reach, yearly_table


def show_menu():
    """In menu chính."""
    print()
    print("===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====")
    print("1. Nhập tiền gửi và lãi suất")
    print("2. Số dư sau n tháng")
    print("3. Số tháng để đạt mục tiêu")
    print("4. Bảng số dư cuối mỗi năm")
    print("5. Thoát")


def read_count(prompt, low, high, message):
    """Đọc một số nguyên từ low đến high; sai báo ValueError(message)."""
    raw_value = input(prompt).strip()
    if not raw_value.isdecimal():
        raise ValueError(message)
    value = int(raw_value)
    if not low <= value <= high:
        raise ValueError(message)
    return value


def main():
    """Vòng lặp menu. Chức năng 2-4 cần nhập thông tin ở chức năng 1 trước."""
    savings = None
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            try:
                principal = parse_money(input("Tiền gửi (đồng): "))
                rate_bp = parse_rate(input("Lãi suất (%/năm): "))
                # Chỉ cập nhật khi cả tiền gửi và lãi suất đều hợp lệ.
                savings = (principal, rate_bp)
                rate_text = f"{rate_bp // 100}.{rate_bp % 100:02d}"
                print(f"Đã lưu: gửi {money(principal)}, lãi {rate_text}%/năm.")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice in ("2", "3", "4"):
            if savings is None:
                print("Chưa nhập tiền gửi và lãi suất (chức năng 1).")
                continue

            principal, rate_bp = savings
            if choice == "2":
                try:
                    months = read_count(
                        "Số tháng: ", 1, 600,
                        "Số tháng phải là số nguyên từ 1 đến 600",
                    )
                    final_balance = balance_after(principal, rate_bp, months)
                    print(f"Sau {months} tháng: {money(final_balance)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            elif choice == "3":
                try:
                    target = parse_money(input("Mục tiêu (đồng): "))
                    months = months_to_reach(principal, rate_bp, target)
                    print(f"Cần {months} tháng để đạt {money(target)}.")
                except ValueError as error:
                    print(f"Lỗi: {error}")

            else:
                try:
                    years = read_count(
                        "Số năm: ", 1, 50,
                        "Số năm phải là số nguyên từ 1 đến 50",
                    )
                    balances = yearly_table(principal, rate_bp, years)
                    for year_number, amount in enumerate(balances, start=1):
                        print(f"Năm {year_number}: {money(amount)}")
                except ValueError as error:
                    print(f"Lỗi: {error}")

        elif choice == "5":
            print("Cảm ơn quý khách đã sử dụng dịch vụ Techcombank!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
