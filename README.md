# 💊 PharmaCare – Pharmacy Inventory Management System

A complete web-based Pharmacy Inventory Management System built with **Flask + SQLite**.

---

## 📁 Project Structure

```
Pharmacy/
├── app.py              # Main Flask application (all routes)
├── database.py         # DB schema, initialization, seed data
├── pharmacy.db         # SQLite database (auto-created)
├── requirements.txt    # Python dependencies
├── run.bat             # One-click Windows launcher
├── static/
│   ├── css/style.css   # Full UI styles + dark mode
│   └── js/main.js      # Modals, theme, toast, validation
└── templates/
    ├── base.html        # Sidebar layout (all pages extend this)
    ├── login.html       # Login page
    ├── dashboard.html   # Stats cards + alerts + recent sales
    ├── medicines.html   # Medicine CRUD with search/filter
    ├── sales.html       # Billing cart + sales history
    ├── invoice.html     # Printable invoice
    ├── suppliers.html   # Supplier CRUD
    ├── reports.html     # Daily/Monthly/Expired/Low-stock reports
    └── users.html       # User management (Admin only)
```

---

## 🚀 How to Run

### Option 1 – Double-click launcher
```
Double-click run.bat
```

### Option 2 – Manual
```bash
# Install dependencies (one time)
py -3 -m pip install Flask Werkzeug

# Initialize database (one time)
py -3 database.py

# Start the server
py -3 app.py
```

Then open your browser at: **http://127.0.0.1:5000**

---

## 🔐 Default Login Credentials

| Role       | Username     | Password   |
|------------|--------------|------------|
| Admin      | `admin`      | `admin123` |
| Pharmacist | `pharmacist` | `user123`  |

---

## ✅ Features

### Dashboard
- Total medicines, low stock count, expired count, expiring-soon count
- Today's sales & monthly sales totals
- Live alert banners for low stock / expired medicines
- Recent sales table with invoice links

### Medicine Management
- Add / Edit / Delete medicines (delete is Admin-only)
- Fields: Name, Category, Quantity, Price, Expiry Date, Supplier
- Search by name, filter by category
- Row highlighting: red = expired, orange = expiring soon, yellow = low stock

### Sales & Billing
- Dynamic cart — add medicines, adjust quantities
- Auto stock validation (prevents overselling)
- Auto-calculates total
- Generates printable invoice in a new tab
- Stock auto-deducted on sale completion

### Supplier Management
- Add / Edit / Delete suppliers
- Shows medicine count per supplier

### Reports
- Daily Sales Report (custom date range)
- Monthly Sales Report
- Expired Medicines Report
- Low Stock Report
- Print button on all reports

### User Management (Admin only)
- Add new users (Admin or Pharmacist role)
- Delete users (cannot delete own account)

---

## 🗄️ Database Schema

```sql
users       (id, username, password, role)
suppliers   (id, name, contact, email, address)
medicines   (id, name, category, quantity, price, expiry_date, supplier_id)
sales       (id, sale_date, total, user_id, customer_name)
sale_items  (id, sale_id, medicine_id, quantity, price)
```

---

## 🎨 UI Features
- Modern sidebar navigation
- Dark mode toggle (persisted in localStorage)
- Responsive layout (mobile-friendly)
- Modal dialogs for add/edit forms
- Toast notifications for actions
- Confirmation dialog before delete
- Auto-dismissing flash messages
