"""Mục "Sản phẩm đã xem gần đây" trên ứng dụng Tiki, dùng deque có giới hạn."""


from collections import deque
from itertools import islice


def _check_limit(limit):
    # type(...) is int để loại cả bool (True là int con) và float như 2.5, chuỗi "3"
    if type(limit) is not int or limit < 1:
        raise ValueError("Giới hạn phải là số nguyên dương")
    return limit


class RecentlyViewed:
    """Giữ tối đa limit sản phẩm đã xem gần nhất, mới nhất trước; xem lại sản phẩm đã có thì đưa nó lên đầu."""

    def __init__(self, limit):
        _check_limit(limit)
        self._items = deque(maxlen=limit)          # mới nhất ở bên trái

    def view(self, product):
        """Ghi nhận khách vừa xem product (mã đã bỏ khoảng trắng hai đầu và đổi sang chữ in hoa)."""
        code = str(product).strip().upper()
        if not code:                               # mã rỗng / toàn khoảng trắng: bỏ qua
            return
        if code in self._items:                    # đã có: gỡ khỏi chỗ cũ để không bị trùng
            self._items.remove(code)
        self._items.appendleft(code)               # đầy thì deque tự đẩy phần tử bên PHẢI (cũ nhất) ra

    def items(self):
        """List mã sản phẩm, mới nhất trước."""
        return list(self._items)

    def set_limit(self, limit):
        """Đổi giới hạn; giới hạn nhỏ hơn thì chỉ giữ các sản phẩm mới nhất."""
        _check_limit(limit)
        # Bẫy: deque(self._items, maxlen=limit) sẽ giữ limit phần tử BÊN PHẢI (cũ nhất).
        # Phải cắt lấy limit phần tử đầu (mới nhất) trước.
        self._items = deque(islice(self._items, limit), maxlen=limit)

    def clear(self):
        """Xóa toàn bộ lịch sử xem."""
        self._items.clear()


if __name__ == "__main__":
    history = RecentlyViewed(3)
    for product in ("SP01", "sp02", " SP03 ", "SP04", "SP02", "   "):
        history.view(product)
        print(f"Xem {product!r:9} -> {history.items()}")
    history.set_limit(2)
    print("Giới hạn 2:", history.items())
    history.set_limit(5)
    history.view("SP09")
    print("Giới hạn 5, xem SP09:", history.items())