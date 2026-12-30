"""Bảng kê bưu phẩm trong ngày của Viettel Post: trộn danh sách đã xếp của nhiều bưu cục thành một bảng kê."""


def make_offices():
    """Có sẵn. Dữ liệu mẫu: list các cặp (tên bưu cục, list (giờ nhận, mã bưu phẩm) đã xếp theo giờ)."""
    return [("Cầu Giấy", [("07:10", "VP1001"), ("08:40", "VP1004"), ("10:05", "VP1007")]),
            ("Hà Đông", [("07:10", "VP1002"), ("09:00", "VP1005")]),
            ("Long Biên", [("06:55", "VP1003"), ("08:40", "VP1006"), ("11:30", "VP1008")])]


def check_time(text):
    """Có sẵn. Giờ dạng HH:MM từ 06:00 đến 21:00; sai thì ValueError."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "06:00" <= t <= "21:00":
        raise ValueError("Giờ phải có dạng HH:MM từ 06:00 đến 21:00")
    return t


def add_parcel(offices, office_text, code, time_text):
    """Thêm bưu phẩm vào cuối bưu cục thứ office_text (đếm từ 1); trả (mã, tên bưu cục).

    Kiểm tra theo thứ tự: số bưu cục, mã (VP và 4 chữ số, không trùng ở mọi bưu cục), giờ, giờ không sớm hơn bưu phẩm cuối.
    """
    office_raw = office_text.strip()
    # Kiểm tra số bưu cục hợp lệ (1 đến số lượng bưu cục hiện có)
    try:
        office_idx = int(office_raw)
    except ValueError:
        raise ValueError(f"Bưu cục phải từ 1 đến {len(offices)}")
    if not (1 <= office_idx <= len(offices)):
        raise ValueError(f"Bưu cục phải từ 1 đến {len(offices)}")

    # Chuẩn hóa và kiểm tra định dạng mã bưu phẩm: VP + 4 chữ số ASCII
    normalized_code = code.strip().upper()
    if len(normalized_code) != 6 or not normalized_code.startswith("VP") or not (
        normalized_code[2:].isascii() and normalized_code[2:].isdigit()
    ):
        raise ValueError("Mã bưu phẩm phải có dạng VP và 4 chữ số")

    # Kiểm tra trùng mã trên tất cả các bưu cục
    for _, parcels in offices:
        for _, existing_code in parcels:
            if existing_code.upper() == normalized_code:
                raise ValueError(f"Mã bưu phẩm đã có: {normalized_code}")

    # Kiểm tra định dạng giờ và khoảng 06:00 - 21:00
    valid_time = check_time(time_text)

    # Kiểm tra giờ nhận không sớm hơn bưu phẩm cuối của bưu cục được chọn
    office_name, target_parcels = offices[office_idx - 1]
    if target_parcels and valid_time < target_parcels[-1][0]:
        raise ValueError(
            f"Giờ nhận không được sớm hơn bưu phẩm cuối của bưu cục ({target_parcels[-1][0]})"
        )

    target_parcels.append((valid_time, normalized_code))
    return normalized_code, office_name


def merge_two(left, right):
    """Trộn hai list đã xếp theo giờ thành list MỚI; cùng giờ lấy left trước; trả (list, số phép so sánh)."""
    merged = []
    i = 0
    j = 0
    comparisons = 0
    len_left = len(left)
    len_right = len(right)

    while i < len_left and j < len_right:
        comparisons += 1
        # Dùng <= để khi cùng giờ luôn ưu tiên phần tử bên left (bưu cục đứng trước)
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    if i < len_left:
        merged.extend(left[i:])
    if j < len_right:
        merged.extend(right[j:])

    return merged, comparisons


def merge_all(offices):
    """Bảng kê chung: trộn lần lượt từng bưu cục vào kết quả (bắt đầu từ list rỗng); trả (list MỚI, tổng số phép so sánh).

    Cùng giờ thì bưu phẩm của bưu cục đứng trước trong danh sách đi trước. Không sửa dữ liệu bưu cục.
    """
    result = []
    total_comparisons = 0

    for _, parcels in offices:
        result, step_comparisons = merge_two(result, parcels)
        total_comparisons += step_comparisons

    return result, total_comparisons


def in_window(offices, start_text, end_text):
    """Các bưu phẩm của bảng kê chung có giờ nhận từ start đến end (tính cả hai đầu)."""
    start_time = check_time(start_text)
    end_time = check_time(end_text)
    if start_time > end_time:
        raise ValueError("Giờ bắt đầu không được muộn hơn giờ kết thúc")

    all_rows, _ = merge_all(offices)
    return [item for item in all_rows if start_time <= item[0] <= end_time]
