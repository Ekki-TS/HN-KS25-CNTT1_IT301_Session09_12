# Phân tích và thiết kế: sản phẩm đã xem gần đây

## 1. Input / Output

| Phương thức | Đầu vào | Trả về / tác dụng | Trong các bẫy |
|---|---|---|---|
| `RecentlyViewed(limit)` | `limit`: số nguyên dương | Tạo lịch sử rỗng, `deque(maxlen=limit)` | `0`, `-1`, `2.5`, `"3"`, `True` → `ValueError("Giới hạn phải là số nguyên dương")` |
| `view(product)` | `product`: chuỗi mã sản phẩm | `None`; đưa mã (đã `strip().upper()`) lên đầu | `" sp01 "` → `"SP01"`; `""`, `"   "` → bỏ qua; mã đã có → gỡ chỗ cũ rồi đưa lên đầu (không trùng); đầy → bỏ mã cũ nhất |
| `items()` | – | `list` mã, mới nhất trước | Lịch sử rỗng → `[]`; trả bản sao nên sửa list không làm hỏng lịch sử |
| `set_limit(limit)`, `clear()` | `limit` như trên / – | Đổi giới hạn, giữ các mã **mới nhất** / xóa hết | `set_limit(0)` → `ValueError`; giảm giới hạn phải giữ đầu trái, không phải đầu phải; tăng giới hạn giữ nguyên dữ liệu |

## 2. Đầu nào là mới nhất; maxlen bỏ phía nào

- Quy ước: **bên trái là mới nhất**, nên thêm bằng `appendleft`.
- Với `deque(maxlen=k)`: khi đã đầy, `appendleft(x)` tự bỏ phần tử ở **bên phải** (đầu đối diện) — chính là mã cũ nhất. Đúng ý muốn, không phải tự xóa.
- (Nếu dùng `append` thì deque bỏ bên trái — tức là phải đặt mới nhất ở bên phải và đảo lại khi `items()`. Chọn `appendleft` để `items()` chỉ cần `list(...)`.)

```
maxlen = 3, trạng thái [C, B, A], xem D:
appendleft(D) →  [D, C, B] A   ← A (cũ nhất, bên phải) bị đẩy ra
```

## 3. Các bước của view; chạy tay

1. `code = str(product).strip().upper()`
2. Nếu `code` rỗng → dừng.
3. Nếu `code` đã có trong deque → `remove(code)` (tránh trùng).
4. `appendleft(code)`; nếu đầy, deque tự bỏ phần tử bên phải.

Chạy tay với `RecentlyViewed(3)`:

| Lượt xem | Danh sách sau lượt |
|---|---|
| `"SP01"` | `[SP01]` |
| `"sp02"` | `[SP02, SP01]` (đổi in hoa) |
| `" SP03 "` | `[SP03, SP02, SP01]` (bỏ khoảng trắng) |
| `"SP04"` | `[SP04, SP03, SP02]` (đầy → SP01 bị đẩy ra bên phải) |
| `"SP02"` | `[SP02, SP04, SP03]` (đã có → gỡ ra, đưa lên đầu) |
| `"   "` | `[SP02, SP04, SP03]` (rỗng → bỏ qua) |
| `set_limit(2)` | `[SP02, SP04]` (giữ 2 mã mới nhất) |
| `set_limit(5)`, xem `"SP09"` | `[SP09, SP02, SP04]` |

## 4. set_limit

Không thể đổi `maxlen` của deque có sẵn, nên phải tạo deque mới. **Bẫy:**

```python
deque(self._items, maxlen=2)   # SAI: duyệt [D, C, B, A] rồi append từng cái,
                               # maxlen bỏ bên trái → còn [B, A] (cũ nhất!)
```

Cách đúng: cắt lấy `limit` phần tử đầu (mới nhất) trước rồi mới dựng deque:

```python
self._items = deque(islice(self._items, limit), maxlen=limit)   # [D, C]
```

Giới hạn lớn hơn: `islice` lấy hết, dữ liệu giữ nguyên, chỉ có thêm chỗ trống.

## 5. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| limit 3; xem A, B, C, D | `["D","C","B"]` | `["D","C","B"]` ✓ |
| limit 3; xem A, B, C, A | `["A","C","B"]` | `["A","C","B"]` ✓ |
| limit 3; xem `"sp01"`, `" SP01 "`, `"   "`, `""` | `["SP01"]` | `["SP01"]` ✓ |
| limit 1; xem A, B | `["B"]` | `["B"]` ✓ |
| limit 4; ABCD; `set_limit(2)` | `["D","C"]` | `["D","C"]` ✓ |
| … `set_limit(3)`; xem E, F | `["F","E","D"]` | `["F","E","D"]` ✓ |
| `RecentlyViewed(0 / -1 / 2.5 / "3")`, `set_limit(0)` | `ValueError` | `ValueError` ✓ |
| limit 2; xem A; `clear()`; xem B | `[]` rồi `["B"]` | `[]` rồi `["B"]` ✓ |
| limit 20; 200.000 lượt xem `SP{k%50}` | 2 mã đầu `["SP49","SP48"]`, < 2 giây | ✓ (cả bộ test 14/14 đạt trong 0,08 giây) |

## 6. Độ phức tạp

Gọi k = `limit`, n = số lượt xem.

| Thao tác | Thời gian | Ghi chú |
|---|---|---|
| `view` | O(k) | `in` và `remove` duyệt tối đa k phần tử; `appendleft` O(1) |
| `items` | O(k) | sao chép ra list |
| `set_limit` | O(k) | `islice` + tạo deque mới |
| `clear` | O(k) | |
| n lượt `view` | O(n·k) | k nhỏ (20) nên 200.000 lượt rất nhanh |
| Bộ nhớ | O(k) | không bao giờ giữ quá k mã |

(Nếu k rất lớn có thể dùng thêm `set` hoặc `OrderedDict` để kiểm tra tồn tại O(1), nhưng với mục "đã xem gần đây" k chỉ vài chục nên deque là đủ và đơn giản.)