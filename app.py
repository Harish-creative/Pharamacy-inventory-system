"""
Pharmacy Inventory Management System
Main Flask Application
"""
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import check_password_hash, generate_password_hash
from functools import wraps
from datetime import datetime, timedelta
from database import get_db, init_db

app = Flask(__name__)
app.secret_key = "pharmacy_secret_key_2024"

# ─── Auth Decorators ──────────────────────────────────────────────────────────

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if session.get("role") != "admin":
            flash("Admin access required.", "error")
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)
    return decorated

# ─── Auth Routes ──────────────────────────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def login():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        db.close()
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ─── Dashboard ────────────────────────────────────────────────────────────────

@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    today = datetime.now().strftime("%Y-%m-%d")
    alert_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

    stats = {
        "total_medicines": db.execute("SELECT COUNT(*) FROM medicines").fetchone()[0],
        "low_stock": db.execute("SELECT COUNT(*) FROM medicines WHERE quantity < 10").fetchone()[0],
        "expired": db.execute("SELECT COUNT(*) FROM medicines WHERE expiry_date < ?", (today,)).fetchone()[0],
        "expiring_soon": db.execute("SELECT COUNT(*) FROM medicines WHERE expiry_date BETWEEN ? AND ?", (today, alert_date)).fetchone()[0],
        "today_sales": db.execute("SELECT COALESCE(SUM(total),0) FROM sales WHERE sale_date = ?", (today,)).fetchone()[0],
        "monthly_sales": db.execute("SELECT COALESCE(SUM(total),0) FROM sales WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')").fetchone()[0],
    }
    low_stock_items = db.execute("SELECT * FROM medicines WHERE quantity < 10 ORDER BY quantity ASC LIMIT 5").fetchall()
    expiring_items = db.execute("SELECT * FROM medicines WHERE expiry_date BETWEEN ? AND ? ORDER BY expiry_date ASC LIMIT 5", (today, alert_date)).fetchall()
    recent_sales = db.execute("SELECT s.*, u.username FROM sales s LEFT JOIN users u ON s.user_id = u.id ORDER BY s.id DESC LIMIT 5").fetchall()
    db.close()
    return render_template("dashboard.html", stats=stats, low_stock_items=low_stock_items,
                           expiring_items=expiring_items, recent_sales=recent_sales)

# ─── Medicine Routes ───────────────────────────────────────────────────────────

@app.route("/medicines")
@login_required
def medicines():
    db = get_db()
    search = request.args.get("search", "")
    category = request.args.get("category", "")
    stock_filter = request.args.get("stock", "all")
    today = datetime.now().strftime("%Y-%m-%d")
    alert_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")

    query = """SELECT m.*, s.name as supplier_name FROM medicines m
               LEFT JOIN suppliers s ON m.supplier_id = s.id WHERE 1=1"""
    params = []
    if search:
        query += " AND m.name LIKE ?"
        params.append(f"%{search}%")
    if category:
        query += " AND m.category = ?"
        params.append(category)
    if stock_filter == "in_stock":
        query += " AND m.quantity >= 10"
    elif stock_filter == "low_stock":
        query += " AND m.quantity > 0 AND m.quantity < 10"
    elif stock_filter == "out_of_stock":
        query += " AND m.quantity = 0"
    query += " ORDER BY m.name"

    meds = db.execute(query, params).fetchall()
    categories = db.execute("SELECT DISTINCT category FROM medicines WHERE category IS NOT NULL ORDER BY category").fetchall()
    suppliers = db.execute("SELECT * FROM suppliers ORDER BY name").fetchall()

    stock_summary = {
        "total": db.execute("SELECT COUNT(*) FROM medicines").fetchone()[0],
        "total_qty": db.execute("SELECT COALESCE(SUM(quantity),0) FROM medicines").fetchone()[0],
        "in_stock": db.execute("SELECT COUNT(*) FROM medicines WHERE quantity >= 10").fetchone()[0],
        "low_stock": db.execute("SELECT COUNT(*) FROM medicines WHERE quantity > 0 AND quantity < 10").fetchone()[0],
        "out_of_stock": db.execute("SELECT COUNT(*) FROM medicines WHERE quantity = 0").fetchone()[0],
    }
    db.close()
    return render_template("medicines.html", medicines=meds, categories=categories,
                           suppliers=suppliers, search=search, selected_category=category,
                           stock_filter=stock_filter, stock_summary=stock_summary,
                           today=today, alert_date=alert_date)

@app.route("/medicines/add", methods=["POST"])
@login_required
def add_medicine():
    data = request.form
    db = get_db()
    db.execute("""INSERT INTO medicines (name, category, quantity, price, expiry_date, supplier_id)
                  VALUES (?, ?, ?, ?, ?, ?)""",
               (data["name"], data["category"], int(data["quantity"]),
                float(data["price"]), data["expiry_date"],
                data["supplier_id"] or None))
    db.commit()
    db.close()
    flash("Medicine added successfully.", "success")
    return redirect(url_for("medicines"))

@app.route("/medicines/edit/<int:med_id>", methods=["POST"])
@login_required
def edit_medicine(med_id):
    data = request.form
    db = get_db()
    db.execute("""UPDATE medicines SET name=?, category=?, quantity=?, price=?, expiry_date=?, supplier_id=?
                  WHERE id=?""",
               (data["name"], data["category"], int(data["quantity"]),
                float(data["price"]), data["expiry_date"],
                data["supplier_id"] or None, med_id))
    db.commit()
    db.close()
    flash("Medicine updated successfully.", "success")
    return redirect(url_for("medicines"))

@app.route("/medicines/delete/<int:med_id>", methods=["POST"])
@admin_required
def delete_medicine(med_id):
    db = get_db()
    db.execute("DELETE FROM medicines WHERE id = ?", (med_id,))
    db.commit()
    db.close()
    flash("Medicine deleted.", "success")
    return redirect(url_for("medicines"))

@app.route("/api/medicine/<int:med_id>")
@login_required
def get_medicine(med_id):
    db = get_db()
    med = db.execute("SELECT * FROM medicines WHERE id = ?", (med_id,)).fetchone()
    db.close()
    if med:
        return jsonify(dict(med))
    return jsonify({"error": "Not found"}), 404

# ─── Supplier Routes ───────────────────────────────────────────────────────────

@app.route("/suppliers")
@login_required
def suppliers():
    db = get_db()
    all_suppliers = db.execute("""SELECT s.*, COUNT(m.id) as medicine_count
                                   FROM suppliers s LEFT JOIN medicines m ON s.id = m.supplier_id
                                   GROUP BY s.id ORDER BY s.name""").fetchall()
    db.close()
    return render_template("suppliers.html", suppliers=all_suppliers)

@app.route("/suppliers/add", methods=["POST"])
@login_required
def add_supplier():
    data = request.form
    db = get_db()
    db.execute("INSERT INTO suppliers (name, contact, email, address) VALUES (?, ?, ?, ?)",
               (data["name"], data["contact"], data["email"], data["address"]))
    db.commit()
    db.close()
    flash("Supplier added successfully.", "success")
    return redirect(url_for("suppliers"))

@app.route("/suppliers/edit/<int:sup_id>", methods=["POST"])
@login_required
def edit_supplier(sup_id):
    data = request.form
    db = get_db()
    db.execute("UPDATE suppliers SET name=?, contact=?, email=?, address=? WHERE id=?",
               (data["name"], data["contact"], data["email"], data["address"], sup_id))
    db.commit()
    db.close()
    flash("Supplier updated.", "success")
    return redirect(url_for("suppliers"))

@app.route("/suppliers/delete/<int:sup_id>", methods=["POST"])
@admin_required
def delete_supplier(sup_id):
    db = get_db()
    db.execute("DELETE FROM suppliers WHERE id = ?", (sup_id,))
    db.commit()
    db.close()
    flash("Supplier deleted.", "success")
    return redirect(url_for("suppliers"))

@app.route("/api/supplier/<int:sup_id>")
@login_required
def get_supplier(sup_id):
    db = get_db()
    sup = db.execute("SELECT * FROM suppliers WHERE id = ?", (sup_id,)).fetchone()
    db.close()
    if sup:
        return jsonify(dict(sup))
    return jsonify({"error": "Not found"}), 404

# ─── Sales Routes ──────────────────────────────────────────────────────────────

@app.route("/sales")
@login_required
def sales():
    db = get_db()
    all_sales = db.execute("""SELECT s.*, u.username FROM sales s
                               LEFT JOIN users u ON s.user_id = u.id
                               ORDER BY s.id DESC LIMIT 50""").fetchall()
    medicines = db.execute("SELECT * FROM medicines WHERE quantity > 0 ORDER BY name").fetchall()
    db.close()
    return render_template("sales.html", sales=all_sales, medicines=medicines)

@app.route("/sales/create", methods=["POST"])
@login_required
def create_sale():
    data = request.get_json()
    if not data or not data.get("items"):
        return jsonify({"error": "No items provided"}), 400

    db = get_db()
    today = datetime.now().strftime("%Y-%m-%d")
    total = sum(item["quantity"] * item["price"] for item in data["items"])

    # Validate stock
    for item in data["items"]:
        med = db.execute("SELECT quantity FROM medicines WHERE id = ?", (item["medicine_id"],)).fetchone()
        if not med or med["quantity"] < item["quantity"]:
            db.close()
            return jsonify({"error": f"Insufficient stock for medicine ID {item['medicine_id']}"}), 400

    sale_id = db.execute("INSERT INTO sales (sale_date, total, user_id, customer_name) VALUES (?, ?, ?, ?)",
                         (today, total, session["user_id"], data.get("customer_name", "Walk-in"))).lastrowid

    for item in data["items"]:
        db.execute("INSERT INTO sale_items (sale_id, medicine_id, quantity, price) VALUES (?, ?, ?, ?)",
                   (sale_id, item["medicine_id"], item["quantity"], item["price"]))
        db.execute("UPDATE medicines SET quantity = quantity - ? WHERE id = ?",
                   (item["quantity"], item["medicine_id"]))

    db.commit()
    db.close()
    return jsonify({"success": True, "sale_id": sale_id, "total": total})

@app.route("/sales/invoice/<int:sale_id>")
@login_required
def invoice(sale_id):
    db = get_db()
    sale = db.execute("SELECT s.*, u.username FROM sales s LEFT JOIN users u ON s.user_id = u.id WHERE s.id = ?", (sale_id,)).fetchone()
    items = db.execute("""SELECT si.*, m.name as medicine_name FROM sale_items si
                          JOIN medicines m ON si.medicine_id = m.id WHERE si.sale_id = ?""", (sale_id,)).fetchall()
    db.close()
    if not sale:
        flash("Invoice not found.", "error")
        return redirect(url_for("sales"))
    return render_template("invoice.html", sale=sale, items=items)

# ─── Reports Routes ────────────────────────────────────────────────────────────

@app.route("/reports")
@login_required
def reports():
    db = get_db()
    today = datetime.now().strftime("%Y-%m-%d")
    alert_date = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
    report_type = request.args.get("type", "daily")
    date_from = request.args.get("date_from", today)
    date_to = request.args.get("date_to", today)

    if report_type == "monthly":
        date_from = datetime.now().strftime("%Y-%m-01")
        date_to = today

    sales_data = db.execute("""SELECT s.*, u.username FROM sales s
                                LEFT JOIN users u ON s.user_id = u.id
                                WHERE s.sale_date BETWEEN ? AND ?
                                ORDER BY s.sale_date DESC""", (date_from, date_to)).fetchall()
    sales_total = db.execute("SELECT COALESCE(SUM(total),0) FROM sales WHERE sale_date BETWEEN ? AND ?",
                             (date_from, date_to)).fetchone()[0]
    expired_meds = db.execute("SELECT m.*, s.name as supplier_name FROM medicines m LEFT JOIN suppliers s ON m.supplier_id = s.id WHERE m.expiry_date < ? ORDER BY m.expiry_date", (today,)).fetchall()
    low_stock_meds = db.execute("SELECT m.*, s.name as supplier_name FROM medicines m LEFT JOIN suppliers s ON m.supplier_id = s.id WHERE m.quantity < 10 ORDER BY m.quantity", ).fetchall()
    db.close()
    return render_template("reports.html", sales_data=sales_data, sales_total=sales_total,
                           expired_meds=expired_meds, low_stock_meds=low_stock_meds,
                           report_type=report_type, date_from=date_from, date_to=date_to)

# ─── User Management (Admin only) ─────────────────────────────────────────────

@app.route("/users")
@admin_required
def users():
    db = get_db()
    all_users = db.execute("SELECT id, username, role FROM users ORDER BY username").fetchall()
    db.close()
    return render_template("users.html", users=all_users)

@app.route("/users/add", methods=["POST"])
@admin_required
def add_user():
    data = request.form
    db = get_db()
    existing = db.execute("SELECT id FROM users WHERE username = ?", (data["username"],)).fetchone()
    if existing:
        flash("Username already exists.", "error")
    else:
        db.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                   (data["username"], generate_password_hash(data["password"]), data["role"]))
        db.commit()
        flash("User added successfully.", "success")
    db.close()
    return redirect(url_for("users"))

@app.route("/users/delete/<int:user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    if user_id == session["user_id"]:
        flash("Cannot delete your own account.", "error")
        return redirect(url_for("users"))
    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    db.close()
    flash("User deleted.", "success")
    return redirect(url_for("users"))

# ─── API: medicines for sale dropdown ─────────────────────────────────────────

@app.route("/api/medicines")
@login_required
def api_medicines():
    db = get_db()
    meds = db.execute("SELECT id, name, price, quantity FROM medicines WHERE quantity > 0 ORDER BY name").fetchall()
    db.close()
    return jsonify([dict(m) for m in meds])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
