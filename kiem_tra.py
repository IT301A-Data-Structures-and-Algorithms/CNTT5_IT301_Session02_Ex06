import inspect
import os
import subprocess
import sys
import time

import so_quy as module

OPENING = module.OPENING
make_book = module.make_book
make_big_book = module.make_big_book
format_money = module.format_money
running_balances = module.running_balances
final_balance = module.final_balance
parse_k = module.parse_k
recent_k = module.recent_k
add_tx = module.add_tx
totals = module.totals
top_expenses = module.top_expenses
benchmark = module.benchmark

HERE = os.path.dirname(os.path.abspath(__file__))


def codes(book):
    return [tx[0] for tx in book]


def check_sample_data():
    book = make_book()
    if codes(book) != ["GD001", "GD002", "GD003", "GD004", "GD005", "GD006"] or OPENING != 2000000:
        return False, f"make_book/OPENING sai: {codes(book)}, {OPENING}"
    book[0][2] = 1
    book.append(["GD007", "THU", 1])
    if make_book()[0][2] != 450000 or len(make_book()) != 6:
        return False, "make_book không trả về bản sao"
    for amount, expected in [(0, "0đ"), (75000, "75.000đ"), (2450000, "2.450.000đ")]:
        if format_money(amount) != expected:
            return False, f"format_money({amount}) trả về {format_money(amount)!r}, cần {expected!r}"
    source = inspect.getsource(module)
    for banned in ["input(", "print("]:
        if banned in source:
            return False, f"so_quy.py có gọi {banned}, hàm nghiệp vụ không được nhập/in"
    return True, "6 giao dịch mẫu, OPENING = 2.000.000đ, là bản sao; hàm nghiệp vụ không gọi input/print"


def check_running_balances():
    expected = [2450000, 2330000, 3310000, 3010000, 3225000, 3150000]
    if running_balances(make_book()) != expected:
        return False, f"running_balances mẫu trả về {running_balances(make_book())}, cần {expected}"
    if final_balance(make_book()) != 3150000 or final_balance([]) != OPENING:
        return False, "final_balance sai"
    big = make_big_book(40000)
    start = time.perf_counter()
    balances = running_balances(big)
    seconds = time.perf_counter() - start
    if seconds >= 1:
        return False, f"Số dư từng dòng của 40.000 giao dịch mất {seconds:.2f} giây (cần < 1 giây)"
    if len(balances) != 40000 or balances[-1] != final_balance(big):
        return False, "Số dư dòng cuối của sổ lớn không khớp số dư cuối"
    rows = benchmark()
    if [row[0] for row in rows] != [20000, 40000, 80000] or not rows[0][2] < rows[1][2] < rows[2][2]:
        return False, f"benchmark trả về {rows}"
    return True, f"Số dư từng dòng đúng; 40.000 giao dịch mất {seconds * 1000:.1f} ms"


def check_add_tx():
    book = make_book()
    if add_tx(book, "chi", "500000") != "Đã ghi GD007. Số dư: 2.650.000đ":
        return False, "Ghi CHI 500.000đ phải in 'Đã ghi GD007. Số dư: 2.650.000đ'"
    if add_tx(book, " Thu ", "100000") != "Đã ghi GD008. Số dư: 2.750.000đ":
        return False, "Ghi THU (gõ thường, thừa khoảng trắng) sai"
    snapshot = [list(tx) for tx in book]
    cases = [
        (("VAY", "1000"), "Lỗi: Loại giao dịch phải là THU hoặc CHI"),
        (("", "1000"), "Lỗi: Loại giao dịch phải là THU hoặc CHI"),
        (("THU", "0"), "Lỗi: Số tiền phải là số nguyên dương"),
        (("THU", "-5"), "Lỗi: Số tiền phải là số nguyên dương"),
        (("THU", "1.5"), "Lỗi: Số tiền phải là số nguyên dương"),
        (("CHI", "abc"), "Lỗi: Số tiền phải là số nguyên dương"),
        (("CHI", "2750001"), "Lỗi: Không đủ tiền trong quỹ: số dư 2.750.000đ"),
    ]
    for args, expected in cases:
        actual = add_tx(book, *args)
        if actual != expected:
            return False, f"add_tx{args} trả về {actual!r}, cần {expected!r}"
        if book != snapshot:
            return False, f"add_tx{args} lỗi nhưng sổ đã bị đổi"
    if add_tx(book, "CHI", "2750000") != "Đã ghi GD009. Số dư: 0đ":
        return False, "Chi đúng bằng số dư phải được, số dư về 0đ"
    return True, "Ghi đúng mã tự sinh và số dư; dữ liệu sai và chi vượt quỹ bị từ chối, sổ giữ nguyên"


def check_recent_k():
    book = make_book()
    if codes(recent_k(book, 2)) != ["GD006", "GD005"]:
        return False, "recent_k(2) phải là GD006, GD005 (mới nhất trước)"
    if codes(recent_k(book, 10)) != codes(book)[::-1]:
        return False, "k lớn hơn số giao dịch phải trả về cả sổ, mới nhất trước"
    if codes(book) != ["GD001", "GD002", "GD003", "GD004", "GD005", "GD006"]:
        return False, "recent_k đã làm đổi sổ"
    for text, expected in [("2", 2), (" 3 ", 3), ("0", None), ("-1", None), ("abc", None), ("1.5", None), ("", None)]:
        if parse_k(text) != expected:
            return False, f"parse_k({text!r}) trả về {parse_k(text)!r}, cần {expected!r}"
    source = inspect.getsource(recent_k)
    for banned in ["[::-1]", "reverse(", "reversed(", "copy("]:
        if banned in source:
            return False, f"recent_k dùng {banned} nên tạo bản sao cả sổ"
    return True, "k giao dịch gần nhất đúng thứ tự, k sai bị từ chối"


def check_report():
    book = make_book()
    if totals(book) != (1645000, 495000, 3150000):
        return False, f"totals mẫu trả về {totals(book)}, cần (1645000, 495000, 3150000)"
    if codes(top_expenses(book)) != ["GD004", "GD002", "GD006"]:
        return False, f"Top 3 mẫu trả về {codes(top_expenses(book))}, cần GD004, GD002, GD006"
    ties = [["A1", "CHI", 100], ["A2", "CHI", 300], ["A3", "THU", 900], ["A4", "CHI", 100],
            ["A5", "CHI", 300], ["A6", "CHI", 200]]
    snapshot = [list(tx) for tx in ties]
    if codes(top_expenses(ties)) != ["A2", "A5", "A6"]:
        return False, f"Khoản chi bằng nhau trả về {codes(top_expenses(ties))}, cần A2, A5, A6"
    same = [["B1", "CHI", 100], ["B2", "CHI", 100], ["B3", "CHI", 100], ["B4", "CHI", 100]]
    if codes(top_expenses(same)) != ["B1", "B2", "B3"]:
        return False, f"4 khoản chi bằng nhau trả về {codes(top_expenses(same))}, cần B1, B2, B3"
    if ties != snapshot:
        return False, "top_expenses đã làm đổi sổ"
    if top_expenses([["C1", "THU", 5]]) != [] or top_expenses([]) != []:
        return False, "Chưa có khoản chi thì top_expenses phải trả về []"
    return True, "Tổng thu chi đúng; top 3 giữ thứ tự khi bằng nhau, không đổi sổ"


def check_main_program():
    keys = [
        "1", "1",                       # toàn bộ kèm số dư
        "2", "chi", "500000",           # ghi GD007
        "1", "2", "2",                  # 2 giao dịch gần nhất
        "1", "2", "abc",                # Bẫy 2: k sai
        "1", "2", "0",                  # Bẫy 2: k = 0
        "1", "9",                       # Bẫy 5: menu phụ sai
        "2", "VAY", "1000",             # Bẫy 2: loại sai
        "2", "thu", "0",                # Bẫy 2: số tiền sai
        "2", "thu", "-5",
        "2", "thu", "1.5",
        "2", "thu", "abc",
        "2", "CHI", "9999999",          # Bẫy 1: chi vượt quỹ
        "3", "1",                       # tổng thu chi
        "3", "2",                       # top 3 khoản chi
        "3", "5",                       # Bẫy 5: menu phụ sai
        "4",                            # đo hiệu năng
        "2", "CHI", "2650000",          # Bẫy 1: chi đúng bằng số dư
        "abc", "0",                     # Bẫy 5: menu chính sai
        "5",
    ]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    result = subprocess.run(
        [sys.executable, "main.py"], cwd=HERE, input="\n".join(keys) + "\n",
        capture_output=True, text=True, encoding="utf-8", env=env, timeout=60,
    )
    output = result.stdout
    if result.returncode != 0:
        return False, f"main.py dừng với mã {result.returncode}: {result.stderr.strip()[-200:]}"
    expected_lines = [
        "===== CIRCLE K LÊ LỢI - SỔ QUỸ TRONG CA =====",
        "GD001 | THU | 450.000đ | số dư 2.450.000đ",
        "GD006 | CHI | 75.000đ | số dư 3.150.000đ",
        "Đã ghi GD007. Số dư: 2.650.000đ",
        "GD007 | CHI | 500.000đ\nGD006 | CHI | 75.000đ",
        "Lỗi: Số giao dịch phải là số nguyên dương",
        "Lựa chọn không hợp lệ.",
        "Lỗi: Loại giao dịch phải là THU hoặc CHI",
        "Lỗi: Số tiền phải là số nguyên dương",
        "Lỗi: Không đủ tiền trong quỹ: số dư 2.650.000đ",
        "Tổng thu: 1.645.000đ | Tổng chi: 995.000đ | Số dư: 2.650.000đ",
        "1. GD007 | CHI | 500.000đ\n2. GD004 | CHI | 300.000đ\n3. GD002 | CHI | 120.000đ",
        "n | tính số dư (ms) | getsizeof list sổ (byte)",
        "Đã ghi GD008. Số dư: 0đ",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Chốt ca với số dư 0đ. Tạm biệt!",
    ]
    for line in expected_lines:
        if line not in output:
            return False, f"Không thấy dòng: {line!r}"
    counts = [
        ("Lỗi: Số giao dịch phải là số nguyên dương", 2),
        ("Lỗi: Số tiền phải là số nguyên dương", 4),
        ("Lựa chọn không hợp lệ.\n", 2),
        ("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.", 2),
    ]
    for line, expected in counts:
        if output.count(line) != expected:
            return False, f"Dòng {line.strip()!r} xuất hiện {output.count(line)} lần, cần {expected}"
    return True, "main.py chạy hết kịch bản, đúng các thông báo của đề"


checks = [
    ("Mục 1 - Dữ liệu mẫu", check_sample_data),
    ("Mục 2 - Số dư từng dòng (Bẫy 3)", check_running_balances),
    ("Mục 3 - Ghi giao dịch (Bẫy 1, 2)", check_add_tx),
    ("Mục 4 - k giao dịch gần nhất", check_recent_k),
    ("Mục 5 - Báo cáo (Bẫy 4)", check_report),
    ("Mục 6 - Chạy main.py", check_main_program),
]

passed = 0
for name, check in checks:
    try:
        ok, message = check()
    except Exception as error:
        ok, message = False, f"Lỗi khi chạy: {type(error).__name__}: {error}"
    status = "ĐẠT" if ok else "CHƯA ĐẠT"
    print(f"{name}: {status} - {message}")
    if ok:
        passed += 1

print(f"Kết quả: {passed}/{len(checks)} mục đạt")
