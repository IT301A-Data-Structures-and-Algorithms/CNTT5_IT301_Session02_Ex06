Phân tích và thiết kế:

1. Input/Output của từng chức năng, trong trường hợp thường và trong từng bẫy.
=>
    * Dữ liệu dùng chung: book là list các list con [mã, loại, số tiền], xếp theo thứ tự ghi; OPENING = 2.000.000đ là số dư đầu ca.
        + make_book() trả về bản sao 6 giao dịch GD001 đến GD006.
        + Tổng thu mẫu: 450.000 + 980.000 + 215.000 = 1.645.000đ; tổng chi: 120.000 + 300.000 + 75.000 = 495.000đ.
        + Số dư cuối mẫu: 2.000.000 + 1.645.000 - 495.000 = 3.150.000đ.
    * Chức năng 1 - Xem sổ quỹ (running_balances, recent_k, parse_k):
        + Đầu vào: lựa chọn menu phụ "1"/"2"; với "2" nhập thêm k là chuỗi str
        + Đầu ra "1": mỗi dòng "<mã> | <loại> | <tiền> | số dư <tiền>", ví dụ "GD001 | THU | 450.000đ | số dư 2.450.000đ"
        + Đầu ra "2": k dòng "<mã> | <loại> | <tiền>", mới nhất trước; k = 2 sau khi ghi GD007 -> GD007, GD006
        + k lớn hơn số giao dịch: in cả sổ, mới nhất trước, không báo lỗi
        + Bẫy 2 (k sai): "abc", "0", "-1", "1.5", "" -> "Lỗi: Số giao dịch phải là số nguyên dương"
        + Bẫy 5 (menu phụ sai): "9" -> "Lựa chọn không hợp lệ."
    * Chức năng 2 - Ghi giao dịch (add_tx(book, kind, amount)):
        + Đầu vào: kind, amount là chuỗi str người dùng gõ
        + Đầu ra: chuỗi thông báo str; thành công thì sổ có thêm 1 giao dịch ở cuối với mã tự sinh
        + Trường hợp thường: "chi", "500000" -> "Đã ghi GD007. Số dư: 2.650.000đ" (gõ thường được viết hoa thành CHI)
        + Bẫy 1 (chi vượt quỹ): số dư 2.650.000đ, chi 9.999.999 -> "Lỗi: Không đủ tiền trong quỹ: số dư 2.650.000đ", sổ giữ nguyên
        + Bẫy 1 (chi đúng bằng số dư): chi 2.650.000 -> "Đã ghi GD008. Số dư: 0đ" (được phép, vì chỉ từ chối khi chi > số dư)
        + Bẫy 2 (loại sai): "VAY", "" -> "Lỗi: Loại giao dịch phải là THU hoặc CHI"
        + Bẫy 2 (số tiền sai): "0", "-5", "1.5", "abc" -> "Lỗi: Số tiền phải là số nguyên dương"
        + Mọi trường hợp lỗi đều return trước append nên sổ giữ nguyên, mã tự sinh không bị nhảy số
    * Chức năng 3 - Báo cáo (totals, top_expenses):
        + Đầu vào: lựa chọn menu phụ "1"/"2"
        + Đầu ra "1": "Tổng thu: 1.645.000đ | Tổng chi: 495.000đ | Số dư: 3.150.000đ"
        + Đầu ra "2": tối đa 3 dòng "<hạng>. <mã> | CHI | <tiền>", ví dụ mẫu: GD004 300.000đ, GD002 120.000đ, GD006 75.000đ
        + Bẫy 4 (chi bằng nhau): A2 = 300, A5 = 300, A6 = 200, A1 = A4 = 100 -> A2, A5, A6 (A2 ghi trước A5 nên đứng trước)
        + Bẫy 4 (chưa có khoản chi): sổ toàn THU hoặc sổ rỗng -> "Chưa có khoản chi nào."
        + Không làm đổi sổ: top_expenses chỉ đọc book, tạo list top riêng nhiều nhất 3 phần tử
        + Bẫy 5: menu phụ "5" -> "Lựa chọn không hợp lệ."
    * Chức năng 4 - Đo hiệu năng (benchmark()):
        + Đầu vào: không có (mặc định n = 20.000, 40.000, 80.000)
        + Đầu ra: list các bộ (n, ms, byte); main.py in thành bảng kèm tỉ lệ (xa.b) so với dòng trên
    * Chức năng 5 - Thoát: "Chốt ca với số dư <tiền>. Tạm biệt!", ví dụ "Chốt ca với số dư 3.150.000đ. Tạm biệt!"
    * Bẫy 5 (menu chính sai): "abc", "0", "6" -> "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
--------------------------------------------------------------
2. Luồng chương trình (mã giả).
=>
    book = make_book()
    lặp mãi:
        in menu chính
        choice = nhập "Chọn chức năng (1-5): "
        nếu choice = "5": in "Chốt ca với số dư ...", thoát vòng lặp
        nếu choice là "1".."4": gọi chức năng tương ứng
        ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
        nếu có lỗi bất ngờ: in "Lỗi: ..." rồi quay lại menu (không dừng chương trình)
        in dòng trống

    running_balances(book):
        balance = OPENING, balances = []
        với mỗi tx trong book:
            balance = balance + tx.tiền nếu THU, balance - tx.tiền nếu CHI
            thêm balance vào balances
        trả balances

    add_tx(book, kind, amount):
        kind = kind.strip().upper(); khác THU/CHI -> trả lỗi loại
        amount không phải số nguyên dương -> trả lỗi số tiền
        balance = final_balance(book)
        nếu CHI và amount > balance -> trả lỗi không đủ tiền
        book.append([next_code(book), kind, amount])
        trả "Đã ghi <mã>. Số dư: <tiền>"

    top_expenses(book):
        top = [] (luôn giảm dần, tối đa 3 phần tử)
        với mỗi tx là CHI:
            position = len(top)
            lùi position khi tx.tiền > top[position - 1].tiền (dấu > nên bằng nhau thì đứng sau)
            nếu position < 3: chèn tx vào top[position], top dài hơn 3 thì bỏ phần tử cuối
        trả top

    * Hàm nghiệp vụ trong so_quy.py chỉ nhận tham số và trả về giá trị; mọi input()/print() nằm trong main.py.
--------------------------------------------------------------
3. So sánh hai cách tính số dư từng dòng: cộng lại từ đầu cho mỗi dòng và một lượt duyệt: số phép cộng theo n, Big-O, thời gian ước tính với 40.000 giao dịch.
=>
    * Cách 1 - cộng lại từ đầu cho mỗi dòng (bản thử đầu tiên):
        + Dòng 1 cộng 1 lần, dòng 2 cộng 2 lần, ..., dòng n cộng n lần.
        + Tổng: 1 + 2 + ... + n = n(n + 1) / 2 phép cộng -> O(n²).
        + 40.000 giao dịch: 40.000 × 40.001 / 2 ≈ 800.000.000 phép cộng.
    * Cách 2 - một lượt duyệt (running_balances):
        + Số dư dòng i = số dư dòng i - 1 ± số tiền dòng i, dùng lại kết quả dòng trước.
        + Mỗi dòng đúng 1 phép cộng/trừ: tổng n phép -> O(n).
        + 40.000 giao dịch: 40.000 phép cộng.
    * Đo thử trên máy (Python 3.14):
        + Cách 1 với 2.000 dòng mất khoảng 125 ms (≈ 2.000.000 phép cộng).
        + 40.000 dòng gấp 20 lần số dòng -> gấp 20² = 400 lần số phép cộng -> ước tính 125 ms × 400 ≈ 50 giây: màn hình "đứng hình".
        + Cách 2 với 40.000 dòng đo được khoảng 2,4 ms, đạt Bẫy 3 (< 1 giây) rất xa.
    | Cách tính | Số phép cộng | Big-O | 40.000 giao dịch |
    |---|---|---|---|
    | Cộng lại từ đầu mỗi dòng | n(n + 1) / 2 | O(n²) | ≈ 800 triệu phép, ≈ 50 giây |
    | Một lượt duyệt | n | O(n) | 40.000 phép, ≈ 2,4 ms |
    -> Khi n gấp đôi: cách 1 chậm gấp 4, cách 2 chỉ chậm gấp 2.
--------------------------------------------------------------
4. Bảng số đo của chức năng 4 trên máy bạn; thời gian và getsizeof tăng bao nhiêu lần khi n gấp đôi? getsizeof của list sổ có tính các list con không?
=>
    * Số đo trên máy em (Python 3.14.7, Windows 11):
    | n | tính số dư (ms) | getsizeof list sổ (byte) |
    |---|---|---|
    | 20000 | 0.80 | 173016 |
    | 40000 | 1.56 (x1.9) | 351064 |
    | 80000 | 3.27 (x2.1) | 711960 |
    * Khi n gấp đôi:
        + Thời gian tăng khoảng x2 (x1.9, x2.1) -> đúng với O(n) của final_balance. Lệch một chút vì nhiễu của máy (bộ nhớ đệm, tiến trình khác).
        + getsizeof tăng khoảng x2 (351064 / 173016 ≈ 2,03; 711960 / 351064 ≈ 2,03) -> bộ nhớ list sổ là O(n).
        + Không đúng x2 tuyệt đối vì list tạo bằng append được Python cấp dư chỗ trước (over-allocation) để append sau nhanh hơn.
    * getsizeof của list sổ KHÔNG tính các list con:
        + List chỉ lưu n con trỏ (mỗi con trỏ 8 byte trên máy 64-bit) cộng phần đầu cố định khoảng 56 byte: 20.000 × 8 ≈ 160.000, cộng phần cấp dư ≈ 173.016 byte.
        + Mỗi list con [mã, loại, số tiền] là một đối tượng riêng: riêng phần list con đã khoảng 88 byte (sys.getsizeof(["GD001", "THU", 450000])), chưa kể chuỗi mã và số nguyên bên trong.
        -> Bộ nhớ thật của sổ lớn hơn nhiều so với getsizeof; muốn đo đủ phải cộng thêm getsizeof của từng list con và từng phần tử (hoặc dùng tracemalloc).
--------------------------------------------------------------
5. Bảng độ phức tạp các hàm.
=>
    | Hàm | Thời gian | Bộ nhớ phụ |
    |---|---|---|
    | `running_balances` | O(n): một lượt duyệt | O(n): list n số dư để in kèm từng dòng |
    | `final_balance` | O(n): một lượt duyệt | O(1): chỉ 1 biến balance |
    | `recent_k` | O(k): đi ngược từ cuối, dừng sau k bước | O(k): list kết quả k phần tử, không bản sao cả sổ |
    | `add_tx` | O(n): tính số dư cuối để kiểm tra chi vượt quỹ; append O(1) | O(1) |
    | `totals` | O(n): một lượt duyệt | O(1): 2 biến cộng dồn |
    | `top_expenses` | O(n): mỗi khoản chi so tối đa 3 lần | O(1): list top tối đa 3 phần tử |
    | `benchmark` | O(n) cho mỗi kích thước n | O(n): sổ giả lập n giao dịch |
    * top_expenses không dùng sorted(book) (O(n log n), tạo bản sao O(n)) mà giữ top 3 trong lúc duyệt, nên không đổi sổ và vẫn giữ thứ tự khi bằng nhau.
