from flask import Flask, render_template, redirect, url_for, session, request
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = "secret123"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# ---------------- Database Config ----------------
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///restaurant.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)

# ---------------- Models ----------------
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    customer_phone = db.Column(db.String(20), nullable=False)
    customer_address = db.Column(db.String(200), nullable=False)
    items = db.Column(db.Text, nullable=False)
    total = db.Column(db.Integer, nullable=False)

# Create tables
with app.app_context():
    db.create_all()

# ---------------- Menu Items ----------------
menus = [
    {"name": "Royal Spice Special Thali", "price": 399},
    {"name": "Chicken Soup", "price": 150},
    {"name": "Paneer Butter Masala", "price": 250},
    {"name": "Chicken Biryani", "price": 300},
    {"name": "Chocolate Brownie", "price": 100},
    {"name": "Gulab Jamun", "price": 80},
    {"name": "Veg Manchurian", "price": 200},
    {"name": "Hakka Noodles", "price": 220},
    {"name": "Masala Dosa", "price": 120},
    {"name": "Idli Sambar", "price": 90},
    {"name": "Mango Lassi", "price": 80},
    {"name": "Masala Chai", "price": 40}
]

# ---------------- Routes ----------------
@app.route("/")
def home():
    return render_template("home_page.html")

@app.route("/menu")
def menu():
    return render_template("menu.html", menus=menus)

@app.route("/about_us")
def about_us():
    return render_template("about_us.html")


@app.route("/add/<item_name>")
def add_to_order(item_name):
    if "order" not in session:
        session["order"] = []
    for dish in menus:
        if dish["name"] == item_name:
            session["order"].append(dish)
            session.modified = True
            break
    return redirect(url_for("menu"))

@app.route("/orders")
def show_orders():
    order = session.get("order", [])
    total = sum(item["price"] for item in order)
    return render_template("orders.html", order=order, total=total)

@app.route("/cancel_item/<item_name>")
def cancel_item(item_name):
    if "order" in session:
        session["order"] = [item for item in session["order"] if item["name"] != item_name]
        session.modified = True
    return redirect(url_for("show_orders"))

@app.route("/submit_order", methods=["POST"])
def submit_order():
    name = request.form["customer_name"]
    phone = request.form["customer_phone"]
    address = request.form["customer_address"]
    items = request.form.getlist("items")
    total = request.form["total"]

    # Save order to DB using SQLAlchemy
    new_order = Order(
        customer_name=name,
        customer_phone=phone,
        customer_address=address,
        items=", ".join(items),
        total=total
    )
    db.session.add(new_order)
    db.session.commit()

    session["order"] = []  # clear cart
    return "Order Submitted Successfully!"

# Admin page to see all orders
@app.route("/admin/orders")
def admin_orders():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))
    orders = Order.query.all()
    return render_template("admin_orders.html", orders=orders)

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if username == "admin" and password == "admin123":
            session["admin_logged_in"] = True
            return redirect(url_for("admin_orders"))
        else:
            return "Invalid credentials"
    return render_template("admin_login_page.html")


# Admin logout
@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)  # remove login session
    return redirect(url_for('admin_login'))  # go back to login page


if __name__ == "__main__":
    app.run(debug=True, port=5002)

