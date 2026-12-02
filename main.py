from so_quy import (
    add_tx,
    benchmark,
    final_balance,
    format_money,
    format_tx,
    make_book,
    parse_k,
    recent_k,
    running_balances,
    top_expenses,
    totals,
)

MENU = """===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====
1. Xem sổ quỹ
2. Ghi giao dịch
3. Báo cáo
4. Đo hiệu năng
5. Thoát"""


def view_book(book):
    # Chức năng 1: menu phụ xem toàn bộ kèm số dư / k giao dịch gần nhất
    print("1. Toàn bộ kèm số dư  2. k giao dịch gần nhất")
    choice = input("Chọn cách xem: ").strip()
    if choice == "1":
        # Số dư từng dòng tính sẵn trong một lượt duyệt rồi in song song với sổ
        balances = running_balances(book)
        for i in range(len(book)):
            print(f"{format_tx(book[i])} | số dư {format_money(balances[i])}")
    elif choice == "2":
        k = parse_k(input("Số giao dịch: "))
        if k is None:
            print("Lỗi: Số giao dịch phải là số nguyên dương")
            return
        for tx in recent_k(book, k):
            print(format_tx(tx))
    else:
        print("Lựa chọn không hợp lệ.")


def record_tx(book):
    # Chức năng 2: nhập loại và số tiền, add_tx kiểm tra rồi ghi
    kind = input("Loại (THU/CHI): ")
    amount = input("Số tiền (đồng): ")
    print(add_tx(book, kind, amount))


def report(book):
    # Chức năng 3: menu phụ tổng thu chi / top 3 khoản chi
    print("1. Tổng thu chi  2. Top 3 khoản chi lớn nhất")
    choice = input("Chọn báo cáo: ").strip()
    if choice == "1":
        total_in, total_out, balance = totals(book)
        print(f"Tổng thu: {format_money(total_in)} | Tổng chi: {format_money(total_out)} | Số dư: {format_money(balance)}")
    elif choice == "2":
        top = top_expenses(book)
        if len(top) == 0:
            print("Chưa có khoản chi nào.")
        for rank in range(len(top)):
            print(f"{rank + 1}. {format_tx(top[rank])}")
    else:
        print("Lựa chọn không hợp lệ.")


def show_benchmark(book):
    # Chức năng 4: bảng số đo, cột thời gian kèm tỉ lệ so với dòng trên
    print("n | tính số dư (ms) | getsizeof list sổ (byte)")
    previous_ms = None
    for n, ms, size in benchmark():
        if previous_ms is None:
            print(f"{n} | {ms:.2f} | {size}")
        else:
            print(f"{n} | {ms:.2f} (x{ms / previous_ms:.1f}) | {size}")
        previous_ms = ms


def close_shift(book):
    print(f"Chốt ca với số dư {format_money(final_balance(book))}. Tạm biệt!")


def main():
    book = make_book()
    actions = {
        "1": view_book,
        "2": record_tx,
        "3": report,
        "4": show_benchmark,
    }
    while True:
        print(MENU)
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
            if choice == "5":
                close_shift(book)
                break
            if choice in actions:
                actions[choice](book)
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except EOFError:
            # Hết dữ liệu nhập (ví dụ khi chạy tự động) thì chốt ca, không báo lỗi
            print()
            close_shift(book)
            break
        except Exception as error:
            # Lỗi bất ngờ ở một thao tác không được làm dừng cả chương trình
            print(f"Lỗi: {error}")
        print()


if __name__ == "__main__":
    main()
