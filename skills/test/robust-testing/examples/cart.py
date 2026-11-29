class Cart:
    def __init__(self, tax=0.1):
        self._items, self.tax = [], tax

    def add(self, name, price, qty=1):
        if price < 0 or qty < 1:
            raise ValueError("price must be >= 0 and qty >= 1")
        self._items.append((name, price, qty))

    def total(self):
        return round(sum(p * q for _, p, q in self._items) * (1 + self.tax))
