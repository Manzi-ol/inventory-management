import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()

class InventoryTests(AppCase):
    def test_adjust_stock_in(self):
        self.c.post("/products/2/adjust", data={"kind": "in", "qty": "5", "note": "Delivery"})
        self.assertIn(b"8 in stock", self.c.get("/products").data)

    def test_stock_out_rejected_above_available(self):
        self.c.post("/products/1/adjust", data={"kind": "out", "qty": "99"})
        self.assertIn(b"Cannot remove more", self.c.get("/products").data)
        self.assertIn(b"14 in stock", self.c.get("/products").data)

    def test_movement_is_logged(self):
        self.c.post("/products/3/adjust", data={"kind": "out", "qty": "2", "note": "Sale"})
        page_html = self.c.get("/t/movements/").data
        self.assertIn(b"Sale", page_html)
        self.assertIn(b"38", self.c.get("/products").data)

    def test_low_stock_page(self):
        r = self.c.get("/low-stock")
        self.assertIn(b"Cooking oil", r.data)

    def test_dashboard_value(self):
        r = self.c.get("/")
        self.assertIn(b"550,000.00", r.data)
