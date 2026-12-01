class InventoryError(Exception):
    pass


class UnknownItemError(InventoryError, LookupError):
    def __init__(self, sku):
        self.sku = sku
        super().__init__(f"Unknown item: {sku}")


class InsufficientStockError(InventoryError):
    def __init__(self, sku, requested, available):
        self.sku = sku
        self.requested = requested
        self.available = available
        super().__init__(f"Not enough {sku}")

    @property
    def shortage(self):
        return self.requested - self.available


class InvalidQuantityError(InventoryError, ValueError):
    pass


class Inventory:
    def __init__(self):
        self.items = {}

    def add(self, sku, qty):
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise InvalidQuantityError

        self.items[sku] = self.items.get(sku, 0) + qty

    def remove(self, sku, qty):
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise InvalidQuantityError

        if sku not in self.items:
            raise UnknownItemError(sku)

        if qty > self.items[sku]:
            raise InsufficientStockError(sku, qty, self.items[sku])

        self.items[sku] -= qty

    def quantity(self, sku):
        if sku not in self.items:
            raise UnknownItemError(sku)

        return self.items[sku]

    def transaction(self):
        return Transaction(self)


class Transaction:
    def __init__(self, inventory):
        self.inventory = inventory

    def __enter__(self):
        self.saved_items = self.inventory.items.copy()
        return self.inventory

    def __exit__(self, exc_type, exc_value, traceback):
        if exc_type is not None:
            self.inventory.items = self.saved_items
        return False

#UnknownItemError наследуется от LookupError, потому что это ошибка поиска товара, и её можно обрабатывать как обычную ошибку поиска. InsufficientStockError не наследуется от LookupError, т.к. товар существует, просто его количество недостаточно.
