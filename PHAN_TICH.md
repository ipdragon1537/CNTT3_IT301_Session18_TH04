# Phân tích và thiết kế: bảng kê bưu phẩm Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem các bưu cục** | Chọn menu `1` (`str`) | Danh sách từng bưu cục theo dạng `<stt>. <tên>: <số lượng> bưu phẩm` | Nếu bưu cục rỗng thì vẫn in `<stt>. <tên>: 0 bưu phẩm` |
| **2. Nhận bưu phẩm** | Số bưu cục (`str`), Mã bưu phẩm (`str`), Giờ nhận (`str`, `HH:MM`) | `Đã nhận <MÃ> tại bưu cục <tên>` (mã được chuẩn hóa chữ hoa, thêm vào cuối danh sách bưu cục) | Kiểm tra theo đúng thứ tự:<br>1. Sai số bưu cục (kể cả khi mã và giờ đều sai): `Lỗi: Bưu cục phải từ 1 đến <k>`<br>2. Sai định dạng mã: `Lỗi: Mã bưu phẩm phải có dạng VP và 4 chữ số`<br>3. Trùng mã ở bất kỳ bưu cục nào (không phân biệt hoa/thường): `Lỗi: Mã bưu phẩm đã có: <MÃ>`<br>4. Sai định dạng giờ hoặc ngoài 06:00–21:00: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`<br>5. Giờ sớm hơn bưu phẩm cuối của bưu cục đó: `Lỗi: Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục (<giờ>)` |
| **3. Xem bảng kê chung** | Chọn menu `3` (`str`) | Các dòng `<stt>. <giờ> \| <mã>` xếp tăng dần theo giờ, cuối cùng in `Tổng <n> bưu phẩm, <c> phép so sánh` | - **Cùng giờ**: bưu cục đứng trước trong danh sách đi trước.<br>- **Không bưu cục / mọi bưu cục rỗng**: không có dòng nào, in `Tổng 0 bưu phẩm, 0 phép so sánh`.<br>- **Một bưu cục**: trả về danh sách mới (không tham chiếu trực tiếp list của bưu cục), 0 phép so sánh.<br>- **Không sửa dữ liệu gốc**: danh sách ở từng bưu cục giữ nguyên sau khi xem. |
| **4. Xem bưu phẩm trong khung giờ** | Giờ bắt đầu (`str`, `HH:MM`), Giờ kết thúc (`str`, `HH:MM`) | Các bưu phẩm trong bảng kê chung có giờ thuộc `[start, end]` (tính cả hai đầu) theo dạng `<stt>. <giờ> \| <mã>` | - Sai định dạng/khoảng giờ: `Lỗi: Giờ phải có dạng HH:MM từ 06:00 đến 21:00`<br>- Giờ bắt đầu > giờ kết thúc: `Lỗi: Giờ bắt đầu không được muộn hơn giờ kết thúc`<br>- Không có bưu phẩm nào thỏa mãn: `Không có bưu phẩm trong khung giờ này` |
| **5. Thoát** | Chọn menu `5` (`str`) | In `Tạm biệt!` và kết thúc chương trình | Nhập lựa chọn ngoài `1`–`5`: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại menu |

---

## 2. Luồng chương trình

1. Khởi tạo dữ liệu mẫu `offices = make_offices()`.
2. Lặp vô hạn:
   - In menu chính (`show_menu()`).
   - Đọc chuỗi lựa chọn `choice` từ người dùng (bỏ khoảng trắng hai đầu).
   - Nếu `choice == "1"`: duyệt `offices`, in số thứ tự, tên bưu cục và số lượng bưu phẩm.
   - Nếu `choice == "2"`: đọc số bưu cục, mã bưu phẩm, giờ nhận; gọi `add_parcel(...)` trong khối `try...except ValueError`. Thành công thì in xác nhận; có lỗi thì in `Lỗi: <thông báo>` và không dừng chương trình.
   - Nếu `choice == "3"`: gọi `merge_all(offices)`, in các dòng bằng `show_rows(...)`, sau đó in dòng tổng số bưu phẩm và tổng số phép so sánh.
   - Nếu `choice == "4"`: đọc giờ bắt đầu và giờ kết thúc; gọi `in_window(...)` trong khối `try...except ValueError`. Nếu danh sách kết quả khác rỗng thì in bằng `show_rows(...)`, ngược lại in `Không có bưu phẩm trong khung giờ này`; nếu lỗi thì in `Lỗi: <thông báo>`.
   - Nếu `choice == "5"`: in `Tạm biệt!` và thoát vòng lặp (`break`).
   - Trường hợp khác: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

---

## 3. Trộn lần lượt: giải thuật, lưu đồ, chạy tay

### Giải thuật `merge_two(left, right)`
1. Khởi tạo `merged = []`, hai chỉ số `i = 0`, `j = 0`, và biến đếm `comparisons = 0`.
2. Khi `i < len(left)` và `j < len(right)`:
   - Tăng `comparisons` thêm 1.
   - Nếu `left[i][0] <= right[j][0]`: thêm `left[i]` vào `merged`, tăng `i` thêm 1.
   - Ngược lại: thêm `right[j]` vào `merged`, tăng `j` thêm 1.
3. Nối phần còn lại của `left[i:]` (nếu có) và `right[j:]` (nếu có) vào `merged`.
4. Trả về `(merged, comparisons)`.

### Giải thuật `merge_all(offices)`
1. Khởi tạo `result = []` và `total_comparisons = 0`.
2. Duyệt từng `(tên_bưu_cục, parcels)` trong `offices` theo thứ tự từ đầu đến cuối:
   - Gọi `result, step_comparisons = merge_two(result, parcels)`.
   - Cộng dồn `total_comparisons += step_comparisons`.
3. Trả về `(result, total_comparisons)`.

### Lưu đồ `merge_all`

```mermaid
flowchart TD
    A(["Bắt đầu merge_all(offices)"]) --> B["result = []<br/>total_comparisons = 0"]
    B --> C{"Còn bưu cục<br/>chưa trộn?"}
    C -- "Không" --> D(["Trả về (result, total_comparisons)"])
    C -- "Có" --> E["Lấy parcels của bưu cục tiếp theo"]
    E --> F["result, step_cmp = merge_two(result, parcels)"]
    F --> G["total_comparisons += step_cmp"]
    G --> C
```

### Chạy tay trên dữ liệu mẫu `make_offices()`

Dữ liệu ban đầu:
- **Bưu cục 1 — Cầu Giấy**: `[("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]`
- **Bưu cục 2 — Hà Đông**: `[("07:10", "VP1002"), ("09:00", "VP1005")]`
- **Bưu cục 3 — Long Biên**: `[("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")]`

Quá trình trộn lần lượt:
1. **Sau bưu cục 1 (Cầu Giấy)**:
   - Trộn `result = []` với Cầu Giấy: vì `result` rỗng nên vòng lặp `while` không chạy, chép thẳng 3 phần tử vào danh sách mới.
   - Kết quả: `[("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]`
   - Số phép so sánh bước này: `0` -> Tổng: **`0`**.
2. **Sau bưu cục 2 (Hà Đông)**:
   - So sánh `07:10 (VP1001) <= 07:10 (VP1002)` -> Đúng (1) -> lấy `VP1001`.
   - So sánh `08:40 (VP1004) <= 07:10 (VP1002)` -> Sai (2) -> lấy `VP1002`.
   - So sánh `08:40 (VP1004) <= 09:00 (VP1005)` -> Đúng (3) -> lấy `VP1004`.
   - So sánh `10:05 (VP1007) <= 09:00 (VP1005)` -> Sai (4) -> lấy `VP1005`.
   - Hết Hà Đông, nối phần còn lại `("10:05", "VP1007")`.
   - Kết quả: `[("07:10", "VP1001"), ("07:10", "VP1002"), ("08:40", "VP1004"), ("09:00", "VP1005"), ("10:05", "VP1007")]`
   - Số phép so sánh bước này: `4` -> Tổng: `0 + 4` = **`4`**.
3. **Sau bưu cục 3 (Long Biên)**:
   - `07:10 (VP1001) <= 06:55 (VP1003)` -> Sai (1) -> lấy `VP1003`.
   - `07:10 (VP1001) <= 08:40 (VP1006)` -> Đúng (2) -> lấy `VP1001`.
   - `07:10 (VP1002) <= 08:40 (VP1006)` -> Đúng (3) -> lấy `VP1002`.
   - `08:40 (VP1004) <= 08:40 (VP1006)` -> Đúng (4) -> lấy `VP1004`.
   - `09:00 (VP1005) <= 08:40 (VP1006)` -> Sai (5) -> lấy `VP1006`.
   - `09:00 (VP1005) <= 11:30 (VP1008)` -> Đúng (6) -> lấy `VP1005`.
   - `10:05 (VP1007) <= 11:30 (VP1008)` -> Đúng (7) -> lấy `VP1007`.
   - Hết `result`, nối phần còn lại `("11:30", "VP1008")`.
   - Kết quả cuối cùng:
     `[("06:55", "VP1003"), ("07:10", "VP1001"), ("07:10", "VP1002"), ("08:40", "VP1004"), ("08:40", "VP1006"), ("09:00", "VP1005"), ("10:05", "VP1007"), ("11:30", "VP1008")]`
   - Số phép so sánh bước này: `7` -> Tổng: `4 + 7` = **`11`**.

---

## 4. Quy định cùng giờ

- Khi trộn `merge_two(left, right)`, điều kiện so sánh là `left[i][0] <= right[j][0]` (dấu `<=` thay vì `<`). Nhờ vậy, mỗi khi hai bưu phẩm ở `left` và `right` có cùng giờ nhận, phần tử ở `left` luôn được chọn đưa vào kết quả trước.
- Trong `merge_all(offices)`, ta trộn **lần lượt theo thứ tự bưu cục từ 1 đến k**, trong đó `result` (chứa các bưu cục đã trộn trước đó) luôn đóng vai trò là `left`, còn bưu cục tiếp theo là `right`.
- Do tính chất ổn định (stable) của `merge_two` kết hợp với thứ tự trộn tuần tự từ trước ra sau, mọi bưu phẩm có cùng giờ nhận thuộc bưu cục đứng trước trong `offices` luôn nằm trước bưu phẩm cùng giờ của bưu cục đứng sau, và thứ tự giữa các lần in luôn cố định, không bị xáo trộn.

---

## 5. Chi phí khi có k bưu cục

- Giả sử có $k$ bưu cục, mỗi bưu cục có $m$ bưu phẩm.
- Khi trộn lần lượt từ bưu cục 1 đến bưu cục $k$:
  - Lần 1 (trộn `[]` với bưu cục 1): chép $m$ phần tử.
  - Lần 2 (trộn $m$ với $m$): tạo danh sách dài $2m$.
  - Lần $i$ ($i = 1 \dots k$): tạo danh sách dài $i \cdot m$.
  - Tổng số phần tử được chép qua $k$ lần trộn là:
    $$m + 2m + 3m + \dots + km = m \cdot \frac{k(k+1)}{2} \approx \frac{k^2 \cdot m}{2}$$
  - Chi phí thời gian và số phép so sánh tăng bậc hai theo $k$, tức $O(k^2 \cdot m)$.
- **Gợi ý cách trộn khác tốn ít hơn**:
  1. **Trộn theo cặp (chia để trị / cây nhị phân)**: ghép từng cặp 2 bưu cục trộn với nhau ở tầng 1 (tạo $k/2$ danh sách dài $2m$), rồi tiếp tục ghép cặp ở các tầng sau qua $\lceil \log_2 k \rceil$ tầng. Mỗi tầng chép tổng cộng $k \cdot m$ phần tử nên tổng số phần tử phải chép chỉ còn cỡ $k \cdot m \cdot \log_2 k$ (tốt hơn nhiều so với $k^2 \cdot m / 2$ khi $k$ lớn), đồng thời vẫn giữ nguyên quy định cùng giờ nếu luôn đặt nhánh có chỉ số bưu cục nhỏ hơn làm `left`.
  2. **Trộn $k$ đường bằng hàng đợi ưu tiên (min-heap)**: duy trì một heap kích thước tối đa $k$ chứa phần tử đầu chưa lấy của mỗi bưu cục theo khóa `(giờ nhận, chỉ số bưu cục, chỉ số phần tử)`, mỗi lần rút phần tử nhỏ nhất chỉ tốn $O(\log k)$, tổng chi phí toàn bộ là $O(k \cdot m \cdot \log k)$ và chỉ chép mỗi phần tử đúng 1 lần vào kết quả cuối cùng.
