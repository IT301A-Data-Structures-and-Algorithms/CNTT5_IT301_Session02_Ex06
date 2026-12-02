import sys
import timeit

DIGITS = "0123456789"
OPENING = 2000000
TOP_EXPENSES = 3

BOOK = [
    ["GD001", "THU", 450000],
    ["GD002", "CHI", 120000],
    ["GD003", "THU", 980000],
    ["GD004", "CHI", 300000],
    ["GD005", "THU", 215000],
    ["GD006", "CHI", 75000],
]


def make_book():
    # Có sẵn: bản sao 6 giao dịch mẫu, mỗi giao dịch là [mã, loại, số tiền]
    return [list(tx) for tx in BOOK]


def make_big_book(n):
    # Có sẵn: sổ giả lập n giao dịch, xen kẽ THU 100.000đ và CHI 50.000đ nên số dư không bao giờ âm
    book = []
    for i in range(1, n + 1):
        if i % 2 == 1:
            book.append([f"GD{i:03d}", "THU", 100000])
        else:
            book.append([f"GD{i:03d}", "CHI", 50000])
    return book


def format_money(amount):
    # Có sẵn: 2450000 -> "2.450.000đ"
    return f"{amount:,}".replace(",", ".") + "đ"


def format_tx(tx):
    # "GD001 | THU | 450.000đ"
    return f"{tx[0]} | {tx[1]} | {format_money(tx[2])}"


def apply_tx(balance, tx):
    # Số dư sau một giao dịch: THU cộng vào, CHI trừ ra
    if tx[1] == "THU":
        return balance + tx[2]
    return balance - tx[2]


def running_balances(book, opening=OPENING):
    # Số dư sau từng giao dịch, tính trong MỘT lượt duyệt:
    # số dư dòng i = số dư dòng i - 1 +/- số tiền dòng i, không cộng lại từ đầu sổ.
    balances = []
    balance = opening
    for tx in book:
        balance = apply_tx(balance, tx)
        balances.append(balance)
    return balances


def final_balance(book, opening=OPENING):
    # Số dư cuối: một lượt duyệt, chỉ giữ 1 biến balance nên bộ nhớ phụ O(1)
    balance = opening
    for tx in book:
        balance = apply_tx(balance, tx)
    return balance


def parse_k(text):
    # Số giao dịch cần xem: số nguyên dương, sai thì trả về None
    text = text.strip()
    if text == "" or not all(char in DIGITS for char in text):
        return None
    k = int(text)
    if k == 0:
        return None
    return k


def recent_k(book, k):
    # k giao dịch gần nhất, mới nhất trước. Đi ngược từ cuối sổ, chỉ tạo list k phần tử,
    # không dùng lát cắt đảo ngược (sẽ tạo bản sao cả sổ).
    result = []
    i = len(book) - 1
    while i >= 0 and len(result) < k:
        result.append(book[i])
        i -= 1
    return result


def next_code(book):
    # Mã tự sinh: số của mã cuối + 1, sổ rỗng thì GD001
    if len(book) == 0:
        return "GD001"
    return f"GD{int(book[-1][0][2:]) + 1:03d}"


def parse_amount(text):
    # Số tiền: số nguyên dương (chỉ gồm chữ số, khác 0), sai thì trả về None
    text = str(text).strip()
    if text == "" or not all(char in DIGITS for char in text):
        return None
    amount = int(text)
    if amount == 0:
        return None
    return amount


def add_tx(book, kind, amount):
    """Ghi thêm một giao dịch vào cuối sổ, mã tự sinh tiếp theo.

    Trả về một chuỗi thông báo:
    - Thành công: "Đã ghi <mã>. Số dư: <tiền>"
    - Loại sai: "Lỗi: Loại giao dịch phải là THU hoặc CHI"
    - Số tiền sai (0, số âm, số thập phân, chữ): "Lỗi: Số tiền phải là số nguyên dương"
    - Chi lớn hơn số dư: "Lỗi: Không đủ tiền trong quỹ: số dư <tiền>"
    Khi lỗi, sổ giữ nguyên. Chi đúng bằng số dư thì được, số dư về 0.
    """
    kind = kind.strip().upper()
    if kind != "THU" and kind != "CHI":
        return "Lỗi: Loại giao dịch phải là THU hoặc CHI"
    amount = parse_amount(amount)
    if amount is None:
        return "Lỗi: Số tiền phải là số nguyên dương"
    balance = final_balance(book)
    if kind == "CHI" and amount > balance:
        return f"Lỗi: Không đủ tiền trong quỹ: số dư {format_money(balance)}"
    tx = [next_code(book), kind, amount]
    book.append(tx)
    return f"Đã ghi {tx[0]}. Số dư: {format_money(apply_tx(balance, tx))}"


def totals(book, opening=OPENING):
    # Tổng thu, tổng chi và số dư trong một lượt duyệt
    total_in = 0
    total_out = 0
    for tx in book:
        if tx[1] == "THU":
            total_in += tx[2]
        else:
            total_out += tx[2]
    return total_in, total_out, opening + total_in - total_out


def top_expenses(book, k=TOP_EXPENSES):
    # Top k khoản chi lớn nhất, không sắp xếp và không sửa sổ.
    # top luôn xếp giảm dần, nhiều nhất k phần tử. Khoản chi mới chỉ đứng trước
    # khoản đang có khi LỚN HƠN hẳn, nên bằng nhau thì khoản đến trước (trong sổ) đứng trước.
    top = []
    for tx in book:
        if tx[1] != "CHI":
            continue
        position = len(top)
        while position > 0 and tx[2] > top[position - 1][2]:
            position -= 1
        if position < k:
            top.insert(position, tx)
            if len(top) > k:
                top.pop()
    return top


def benchmark(sizes=(20000, 40000, 80000)):
    # Với mỗi n: thời gian (ms) một lần tính số dư cuối, đo bằng timeit
    # (lấy lần nhanh nhất trong 5 lần đo để bớt nhiễu), và sys.getsizeof của list sổ.
    rows = []
    for n in sizes:
        book = make_big_book(n)
        seconds = min(timeit.repeat(lambda: final_balance(book), number=1, repeat=5))
        rows.append((n, seconds * 1000, sys.getsizeof(book)))
    return rows
