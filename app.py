"""Stockroom - Inventory levels, movements and reorder alerts"""
from flask import Response, flash, redirect, request, session, url_for
import kit
from kit import create_app as _create_app, execute, get_row, insert, money, one, page, query, rows, update_row

SPEC = {'title': 'Stockroom', 'subtitle': 'Inventory levels, movements and reorder alerts', 'tables': {'products': {'label': 'Products', 'display': 'name', 'columns': {'sku': {'label': 'SKU', 'type': 'text', 'required': True}, 'name': {'label': 'Name', 'type': 'text', 'required': True}, 'category': {'label': 'Category', 'type': 'text'}, 'qty': {'label': 'Quantity', 'type': 'integer', 'required': True}, 'reorder': {'label': 'Reorder at', 'type': 'integer', 'required': True}, 'unit_price': {'label': 'Unit price', 'type': 'money'}}}, 'movements': {'label': 'Movements', 'columns': {'product_id': {'label': 'Product', 'type': 'relation', 'relation': 'products', 'display': 'name'}, 'kind': {'label': 'Kind', 'type': 'select', 'options': ['in', 'out']}, 'qty': {'label': 'Qty', 'type': 'integer'}, 'note': {'label': 'Note', 'type': 'text'}, 'date': {'label': 'Date', 'type': 'date'}}}}, 'stats': [{'label': 'Units in stock', 'sql': 'SELECT COALESCE(SUM(qty),0) FROM products'}, {'label': 'Inventory value', 'sql': 'SELECT COALESCE(SUM(qty*unit_price),0) FROM products', 'money': True}, {'label': 'Low stock', 'sql': 'SELECT COUNT(*) FROM products WHERE qty <= reorder'}], 'seed': {'products': [{'sku': 'RICE-25', 'name': 'Rice 25kg', 'category': 'Food', 'qty': 14, 'reorder': 5, 'unit_price': 32000}, {'sku': 'OIL-5', 'name': 'Cooking oil 5L', 'category': 'Food', 'qty': 3, 'reorder': 4, 'unit_price': 18000}, {'sku': 'SOAP-01', 'name': 'Laundry soap', 'category': 'Home', 'qty': 40, 'reorder': 10, 'unit_price': 1200}]}}

def create(db_path=None):
    app = _create_app(SPEC, db_path=db_path)
    @app.route("/products/<int:pid>/adjust", methods=["POST"])
    def adjust(pid):
        product = get_row("products", pid)
        if not product:
            return page("Not found", "<p>Product not found.</p>"), 404
        kind = request.form.get("kind", "in")
        note = request.form.get("note", "").strip()
        try:
            qty = int(request.form.get("qty", "0"))
        except ValueError:
            qty = 0
        if qty <= 0:
            flash("Quantity must be a positive number.", "error")
        elif kind == "out" and qty > product["qty"]:
            flash("Cannot remove more than the %d in stock." % product["qty"], "error")
        else:
            delta = qty if kind == "in" else -qty
            execute("UPDATE products SET qty = qty + ? WHERE id = ?", (delta, pid))
            insert("movements", {"product_id": pid, "kind": kind, "qty": qty, "note": note,
                                 "date": kit.today_iso()})
            flash("Stock updated.", "success")
        return redirect("/products")


    @app.route("/products")
    def products_page():
        items = rows("products")
        body = "<div class='grid'>"
        for p in items:
            state = "low" if p["qty"] <= p["reorder"] else "ok"
            body += ("<div class='card'><h2>%s</h2><p class='muted'>%s - %s</p>"
                     "<p><span class='badge'>%s</span> %d in stock (reorder at %d)</p>"
                     "<form method='post' action='/products/%d/adjust' class='toolbar'>"
                     "<select name='kind'><option value='in'>Stock in</option><option value='out'>Stock out</option></select>"
                     "<input name='qty' type='number' min='1' value='1' style='max-width:90px'>"
                     "<input name='note' placeholder='Note'>"
                     "<button class='btn' type='submit'>Apply</button></form></div>") % (
                kit.esc(p["name"]), kit.esc(p["sku"]), kit.esc(p["category"] or ""),
                state, p["qty"], p["reorder"], p["id"])
        body += "</div>"
        return page("Products", body, "Every change is logged as a movement.")


    @app.route("/low-stock")
    def low_stock():
        items = query("SELECT * FROM products WHERE qty <= reorder ORDER BY qty")
        body = "<table><thead><tr><th>Product</th><th>Qty</th><th>Reorder at</th></tr></thead><tbody>"
        for p in items:
            body += "<tr><td>%s</td><td>%d</td><td>%d</td></tr>" % (kit.esc(p["name"]), p["qty"], p["reorder"])
        body += "</tbody></table>"
        return page("Low stock", body, "%d product(s) need attention." % len(items))
    return app

app = create()

if __name__ == "__main__":
    app.run(debug=True)
