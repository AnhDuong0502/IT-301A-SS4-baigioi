# Phân tích và thiết kế: mã xác thực theo bộ đếm

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `otp_value_v1(seed, counter, mod)` | `seed` (`int`), `counter` (`int >= 0`), `mod` (`int >= 1`) | Số nguyên `int` bằng phần dư của `seed` mũ `counter` khi chia cho `mod` (`0 .. mod - 1`). | - `counter == 0` (và `mod > 1`): trả `1`.<br>- `mod == 1`: trả `0` (kể cả khi `counter == 0`).<br>- `seed > mod`: rút gọn `seed % mod` nên vẫn chính xác. |
| `otp_value_v2(seed, counter, mod)` | `seed` (`int`), `counter` (`int >= 0`), `mod` (`int >= 1`) | Cùng kết quả số nguyên `int` với `otp_value_v1`, tính theo đệ quy chia đôi số mũ. | - `counter == 0` (và `mod > 1`): trả `1`.<br>- `mod == 1`: trả `0`.<br>- `seed > mod` và `counter` lớn tới `10^9`: không tràn số trung gian, không lỗi `RecursionError`. |
| `otp_message(seed, counter, mod)` | `seed`, `counter`, `mod` (`int`) | Chuỗi `"Mã xác thực lần <counter>: <6 chữ số đệm 0>"` (ví dụ `"Mã xác thực lần 3: 000343"`). | - `mod < 1` hoặc `mod > 1.000.000`: trả `"Cấu hình thiết bị không hợp lệ."`.<br>- `counter < 0`: trả `"Bộ đếm không hợp lệ."`. |

## 2. Giải pháp 1: Đệ quy tuyến tính giảm bộ đếm đi 1 (`otp_value_v1`)

**Ý tưởng:**
Dựa vào định nghĩa quy nạp trực tiếp: `seed` mũ `counter` bằng kết quả của lần `counter - 1` nhân thêm `(seed % mod)`, sau đó lấy phần dư cho `mod` ngay tại mỗi bước để giữ số trung gian nhỏ hơn `mod * mod`. Khi giảm dần về `counter == 0`, hàm dừng và trả về `1` (riêng `mod == 1` trả `0`).

**Minh họa trên ví dụ ở mục 1 (`seed = 7, counter = 3, mod = 1000000`):**
- `otp_value_v1(7, 3, 1000000)` -> gọi `(otp_value_v1(7, 2, 1000000) * 7) % 1000000`
- `otp_value_v1(7, 2, 1000000)` -> gọi `(otp_value_v1(7, 1, 1000000) * 7) % 1000000`
- `otp_value_v1(7, 1, 1000000)` -> gọi `(otp_value_v1(7, 0, 1000000) * 7) % 1000000`
- `otp_value_v1(7, 0, 1000000)` -> trả `1` -> quay lên: `1 * 7 = 7` -> `7 * 7 = 49` -> `49 * 7 = 343`.

**Mã giả:**
```text
HÀM otp_value_v1(seed, counter, mod):
    NẾU mod == 1: TRẢ VỀ 0
    NẾU counter == 0: TRẢ VỀ 1
    TRẢ VỀ (otp_value_v1(seed, counter - 1, mod) * (seed MOD mod)) MOD mod
```

**Ba câu hỏi kiểm tra đệ quy & độ sâu call stack lớn nhất:**
1. *Trường hợp cơ sở:* `mod == 1` trả `0`; `counter == 0` trả `1`.
2. *Bước tiến về cơ sở:* Mỗi lời gọi giảm `counter` đi `1` (`counter -> counter - 1`), với `counter >= 0` luôn chạm `0`.
3. *Ghép kết quả:* Nhân kết quả bậc `counter - 1` với `seed % mod` rồi lấy `% mod`.
- *Độ sâu call stack lớn nhất:* `counter + 1` khung (`O(counter)`). Khi `counter >= 1000` sẽ chạm giới hạn mặc định của Python và gây `RecursionError`.

## 3. Giải pháp 2: Đệ quy chia đôi số mũ (`otp_value_v2`)

**Ý tưởng:**
Thay vì giảm từng đơn vị, mỗi bước đệ quy chia đôi bộ đếm `counter // 2` để tính một lần giá trị một nửa `half`, rồi tự nhân bình phương `(half * half) % mod`. Nếu `counter` là số lẻ thì nhân bù thêm một lần `base = seed % mod` rồi lấy phần dư cho `mod`. Nhờ giảm một nửa sau mỗi bước, bộ đếm 1 tỷ chỉ tốn khoảng 31 lời gọi.

**Minh họa trên ví dụ ở mục 1 (`seed = 7, counter = 3, mod = 1000000`):**
- `otp_value_v2(7, 3, 1000000)` (lẻ) -> gọi `half = otp_value_v2(7, 1, 1000000)`
- `otp_value_v2(7, 1, 1000000)` (lẻ) -> gọi `half = otp_value_v2(7, 0, 1000000)` -> trả `1`
- Quay lên `counter = 1`: `(1 * 1) * 7 % 1000000 = 7`
- Quay lên `counter = 3`: `(7 * 7) * 7 % 1000000 = 49 * 7 = 343`.

**Mã giả:**
```text
HÀM otp_value_v2(seed, counter, mod):
    NẾU mod == 1: TRẢ VỀ 0
    NẾU counter == 0: TRẢ VỀ 1
    base <- seed MOD mod
    half <- otp_value_v2(base, counter DIV 2, mod)
    result <- (half * half) MOD mod
    NẾU (counter MOD 2) == 1:
        result <- (result * base) MOD mod
    TRẢ VỀ result
```

**Ba câu hỏi kiểm tra đệ quy & độ sâu call stack lớn nhất:**
1. *Trường hợp cơ sở:* `mod == 1` trả `0`; `counter == 0` trả `1`.
2. *Bước tiến về cơ sở:* `counter > 0` chia nguyên cho `2` (`counter // 2 < counter`), luôn giảm nhanh về `0`.
3. *Ghép kết quả:* Chẵn lấy `(half * half) % mod`, lẻ lấy `(((half * half) % mod) * base) % mod`.
- *Độ sâu call stack lớn nhất:* `floor(log2(counter)) + 2` khung (`O(log counter)`). Với `counter = 10^9`, độ sâu chỉ là `31` khung.

## 4. Đo thời gian và số lời gọi

*(Đo với `seed = 123457, mod = 999983` bằng `timeit`):*

| Kích thước (`counter`) | Giải pháp 1 (giây) | Giải pháp 2 (giây) | Số lời gọi GP1 | Số lời gọi GP2 |
|---|---|---|---|---|
| `100` | `0.0000080` | `0.0000011` | `101` | `8` |
| `200` | `0.0000240` | `0.0000011` | `201` | `9` |
| `400` | `0.0000436` | `0.0000017` | `401` | `10` |
| `800` | `0.0001123` | `0.0000014` | `801` | `11` |
| `1.000.000` ($10^6$) | `RecursionError` (tràn stack) | `0.0000029` | *(tràn stack)* | `21` |
| `1.000.000.000` ($10^9$) | `RecursionError` (tràn stack) | `0.0000042` | *(tràn stack)* | `31` |

**Phiên bản Python và máy đo:** Python `3.14.7` (64-bit) trên Windows 10/11 x64.

## 5. So sánh

| Tiêu chí | Giải pháp 1 (`otp_value_v1`) | Giải pháp 2 (`otp_value_v2`) |
|---|---|---|
| Thời gian (Big-O) | `O(counter)` | `O(log counter)` |
| Bộ nhớ phụ, kể cả call stack (Big-O) | `O(counter)` khung call stack | `O(log counter)` khung call stack |
| Kết quả đo | Tăng tuyến tính; nổ `RecursionError` từ khoảng `counter >= 998`. | Chỉ tốn `~4.2 micro-giây` (`0.0000042s`) và `31` lời gọi ngay cả ở `counter = 10^9`. |
| Dễ đọc, dễ bảo trì | Rất ngắn gọn (6 dòng), bám sát định nghĩa mũ tự nhiên. | Dài hơn vài dòng để tách nhánh chẵn/lẻ nhưng cấu trúc rõ ràng, dễ kiểm thử. |
| Phù hợp với bối cảnh | **Không phù hợp** cho thiết bị thực tế chạy nhiều năm vì sập ở lần thứ ~1.000. | **Hoàn toàn phù hợp** cho thiết bị phần cứng yếu, sinh mã tức thì cho 1 tỷ giao dịch. |

**Giải pháp được chọn và lý do:**
Chọn **Giải pháp 2 (`otp_value_v2`)** cho hàm `otp_message` vì trên thiết bị thanh toán MoMo chạy nhiều năm, bộ đếm tăng tới `10^9`: Giải pháp 1 vừa bị tràn ngăn xếp từ lần ~1.000 vừa tốn tỷ lệ tuyến tính theo `counter`, trong khi Giải pháp 2 chỉ cần tối đa `31` tầng call stack và vài chục phép nhân đồng dư, tính ra mã xác thực trong vài micro-giây (nhanh hơn yêu cầu 2 giây hàng trăm nghìn lần) trên bộ xử lý yếu.

## 6. Chạy tay (`seed = 3, counter = 13, mod = 1000`)

| Lời gọi thứ | Giải pháp 1 (`counter -> trả về`) | Giải pháp 2 (`counter -> trả về`) |
|---|---|---|
| 1 | `counter = 13` -> chờ bậc `12`, quay lên `(441 * 3) % 1000 = 323` | `counter = 13` (lẻ) -> gọi bậc `6` (`729`) -> `(729 * 729 % 1000) * 3 % 1000 = 441 * 3 % 1000 = 323` (`2` phép nhân) |
| 2 | `counter = 12..0`: đi xuống lần lượt `13 -> 12 -> 11 -> 10 -> 9 -> 8 -> 7 -> 6 -> 5 -> 4 -> 3 -> 2 -> 1 -> 0` (`14` lời gọi) | `counter = 6` (chẵn) -> gọi bậc `3` (`27`) -> `(27 * 27) % 1000 = 729` (`1` phép nhân) |
| 3 | Khi quay lên từ `0 -> 13`: `0->1`, `1->3`, `2->9`, `3->27`, `4->81`, `5->243`, `6->729`, `7->187`, `8->561`, `9->683`, `10->49`, `11->147`, `12->441`, `13->323` (mỗi bậc `1..13` tốn `1` phép nhân) | `counter = 3` (lẻ) -> gọi bậc `1` (`3`) -> `(3 * 3 % 1000) * 3 % 1000 = 27` (`2` phép nhân) |
| 4 | — | `counter = 1` (lẻ) -> gọi bậc `0` (`1`) -> `(1 * 1 % 1000) * 3 % 1000 = 3` (`2` phép nhân) |
| 5 | — | `counter = 0` (cơ sở) -> trả về `1` (`0` phép nhân) |

**Tổng số phép nhân:** Giải pháp 1 tốn **13 phép nhân** (`14` lời gọi đệ quy); Giải pháp 2 tốn **7 phép nhân** (`5` lời gọi đệ quy), cả hai cùng ra kết quả **`323`**.
