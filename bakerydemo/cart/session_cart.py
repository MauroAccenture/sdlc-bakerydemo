from decimal import Decimal, InvalidOperation

from django.http import HttpRequest

SESSION_KEY = "cart"
MAX_QTY = 99


class Cart:
    """Shopping cart stored in the Django session (no database model).

    Stored shape: {"<page_id>": {"quantity": int, "unit_price": "4.50"}}.
    Malformed session data is treated as an empty cart.
    """

    def __init__(self, request: HttpRequest) -> None:
        self.session = request.session
        self.lines: dict[str, dict] = self._clean(self.session.get(SESSION_KEY))

    @staticmethod
    def _clean(raw: object) -> dict[str, dict]:
        if not isinstance(raw, dict):
            return {}
        lines: dict[str, dict] = {}
        for key, value in raw.items():
            if not isinstance(key, str) or not key.isdigit():
                continue
            if not isinstance(value, dict):
                continue
            quantity = value.get("quantity")
            if isinstance(quantity, bool) or not isinstance(quantity, int):
                continue
            if quantity <= 0:
                continue
            try:
                Decimal(str(value.get("unit_price")))
            except InvalidOperation:
                continue
            lines[key] = {
                "quantity": min(quantity, MAX_QTY),
                "unit_price": str(value["unit_price"]),
            }
        return lines

    def _save(self) -> None:
        self.session[SESSION_KEY] = self.lines
        self.session.modified = True

    def add(self, page) -> None:
        key = str(page.pk)
        line = self.lines.get(key)
        if line is None:
            unit_price = Decimal(page.price).quantize(Decimal("0.01"))
            self.lines[key] = {"quantity": 1, "unit_price": str(unit_price)}
        else:
            line["quantity"] = min(line["quantity"] + 1, MAX_QTY)
        self._save()

    def has(self, page_id: int) -> bool:
        return str(page_id) in self.lines

    def set_quantity(self, page_id: int, quantity: int) -> None:
        key = str(page_id)
        if key not in self.lines:
            return
        if quantity <= 0:
            del self.lines[key]
        else:
            self.lines[key]["quantity"] = min(quantity, MAX_QTY)
        self._save()

    def remove(self, page_id: int) -> None:
        if self.lines.pop(str(page_id), None) is not None:
            self._save()

    def clear_ids(self, ids) -> None:
        removed = False
        for page_id in ids:
            if self.lines.pop(str(page_id), None) is not None:
                removed = True
        if removed:
            self._save()

    def clear(self) -> None:
        self.lines = {}
        self.session.pop(SESSION_KEY, None)
        self.session.modified = True

    def count(self) -> int:
        return sum(line["quantity"] for line in self.lines.values())
