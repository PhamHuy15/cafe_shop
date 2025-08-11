import os
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-key")

# PostgreSQL connection string
DB_URL = os.environ.get(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:yourpassword@localhost:5432/cafeshop"
)
app.config["SQLALCHEMY_DATABASE_URI"] = DB_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ===== Models =====
class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Numeric(12,2), nullable=False)
    description = db.Column(db.Text, default="")
    image = db.Column(db.String(255), default="")

class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(120), nullable=False)
    customer_phone = db.Column(db.String(50), nullable=False)
    total = db.Column(db.Numeric(12,2), nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class OrderItem(db.Model):
    __tablename__ = "order_items"
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    price = db.Column(db.Numeric(12,2), nullable=False)

# ===== Helpers =====
def init_products():
    if Product.query.count() == 0:
        demo = [
            ("Cà phê đen", 25000, "Đậm vị, truyền thống", ""),
            ("Cà phê sữa", 30000, "Béo nhẹ, dễ uống", ""),
            ("Bạc xỉu",     32000, "Nhiều sữa, ít cà", ""),
            ("Latte",       45000, "Êm mượt với sữa", ""),
        ]
        for n, p, d, img in demo:
            db.session.add(Product(name=n, price=p, description=d, image=img))
        db.session.commit()

def cart_get():
    return session.get("cart", {})

def cart_save(cart):
    session["cart"] = cart
    session.modified = True

# ===== Routes =====
@app.route("/")
def index():
    products = Product.query.all()
    return render_template("index.html", products=products)

@app.route("/add/<int:pid>")
def add_to_cart(pid):
    cart = cart_get()
    cart[str(pid)] = cart.get(str(pid), 0) + 1
    cart_save(cart)
    flash("Đã thêm vào giỏ.")
    return redirect(url_for("index"))

@app.route("/cart")
def cart():
    cart = cart_get()
    items, total = [], 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if p:
            line = float(p.price) * qty
            items.append({"product": p, "qty": qty, "line": line})
            total += line
    return render_template("cart.html", items=items, total=total)

@app.route("/cart/update", methods=["POST"])
def cart_update():
    cart = {}
    for key, val in request.form.items():
        if key.startswith("qty_"):
            pid = key.split("_")[1]
            try:
                qty = max(0, int(val or 0))
            except ValueError:
                qty = 0
            if qty > 0:
                cart[pid] = qty
    cart_save(cart)
    return redirect(url_for("cart"))

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = cart_get()
    if request.method == "POST":
        name = request.form.get("name","").strip()
        phone = request.form.get("phone","").strip()
        if not name or not phone or not cart:
            flash("Thiếu thông tin hoặc giỏ hàng trống.")
            return redirect(url_for("checkout"))
        # Tính tổng & lưu đơn
        total = 0
        order = Order(customer_name=name, customer_phone=phone, total=0)
        db.session.add(order); db.session.flush()
        for pid, qty in cart.items():
            p = Product.query.get(int(pid))
            if p:
                line = float(p.price) * qty
                total += line
                db.session.add(OrderItem(order_id=order.id, product_id=p.id, quantity=qty, price=p.price))
        order.total = total
        db.session.commit()
        cart_save({})
        flash(f"Đặt hàng thành công! Mã đơn #{order.id}")
        return redirect(url_for("index"))
    # GET
    items, total = [], 0
    for pid, qty in cart.items():
        p = Product.query.get(int(pid))
        if p:
            line = float(p.price) * qty
            items.append({"product": p, "qty": qty, "line": line})
            total += line
    return render_template("checkout.html", items=items, total=total)

# ===== Entrypoint =====
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        init_products()
    app.run(host="0.0.0.0", port=5000, debug=True)


