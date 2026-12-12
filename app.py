from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
import sqlite3
from pathlib import Path
from datetime import date, datetime

app = Flask(__name__)
app.secret_key = "change-this-secret-key"
DB_PATH = Path(__file__).with_name("expenses.db")

CATEGORIES = ["Food", "Transport", "Shopping", "Bills", "Health", "Education", "Entertainment", "Salary", "Freelance", "Other"]

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                amount REAL NOT NULL CHECK(amount > 0),
                kind TEXT NOT NULL CHECK(kind IN ('income', 'expense')),
                category TEXT NOT NULL,
                tx_date TEXT NOT NULL,
                note TEXT DEFAULT ''
            )
        """)

@app.template_filter("inr")
def inr(value):
    return "₹{:,.2f}".format(value or 0)

@app.route("/")
def dashboard():
    today = date.today()
    month = request.args.get("month", today.strftime("%Y-%m"))
    search = request.args.get("search", "").strip()
    kind = request.args.get("kind", "")
    category = request.args.get("category", "")

    with get_db() as db:
        totals = db.execute("""
            SELECT
              COALESCE(SUM(CASE WHEN kind='income' THEN amount END),0) income,
              COALESCE(SUM(CASE WHEN kind='expense' THEN amount END),0) expense
            FROM transactions WHERE substr(tx_date,1,7)=?
        """, (month,)).fetchone()

        query = "SELECT * FROM transactions WHERE substr(tx_date,1,7)=?"
        params = [month]
        if search:
            query += " AND (title LIKE ? OR note LIKE ?)"
            params += [f"%{search}%", f"%{search}%"]
        if kind in ("income", "expense"):
            query += " AND kind=?"
            params.append(kind)
        if category in CATEGORIES:
            query += " AND category=?"
            params.append(category)
        query += " ORDER BY tx_date DESC, id DESC"
        transactions = db.execute(query, params).fetchall()

        category_rows = db.execute("""
            SELECT category, SUM(amount) total FROM transactions
            WHERE kind='expense' AND substr(tx_date,1,7)=?
            GROUP BY category ORDER BY total DESC
        """, (month,)).fetchall()

        recent = db.execute("""
            SELECT * FROM transactions ORDER BY tx_date DESC, id DESC LIMIT 5
        """).fetchall()

    income, expense = totals["income"], totals["expense"]
    return render_template(
        "index.html", income=income, expense=expense, balance=income-expense,
        transactions=transactions, categories=CATEGORIES, selected_month=month,
        search=search, selected_kind=kind, selected_category=category,
        category_labels=[r["category"] for r in category_rows],
        category_values=[r["total"] for r in category_rows], recent=recent,
        today=today.isoformat()
    )

@app.route("/add", methods=["POST"])
def add_transaction():
    title = request.form.get("title", "").strip()
    amount_raw = request.form.get("amount", "")
    kind = request.form.get("kind", "")
    category = request.form.get("category", "Other")
    tx_date = request.form.get("tx_date", date.today().isoformat())
    note = request.form.get("note", "").strip()
    try:
        amount = float(amount_raw)
        datetime.strptime(tx_date, "%Y-%m-%d")
        if not title or amount <= 0 or kind not in ("income", "expense"):
            raise ValueError()
        if category not in CATEGORIES:
            category = "Other"
    except (ValueError, TypeError):
        flash("Please enter valid transaction details.", "error")
        return redirect(url_for("dashboard"))
    with get_db() as db:
        db.execute("INSERT INTO transactions(title,amount,kind,category,tx_date,note) VALUES(?,?,?,?,?,?)",
                   (title, amount, kind, category, tx_date, note))
    flash("Transaction added successfully.", "success")
    return redirect(url_for("dashboard", month=tx_date[:7]))

@app.route("/edit/<int:transaction_id>", methods=["POST"])
def edit_transaction(transaction_id):
    title = request.form.get("title", "").strip()
    try:
        amount = float(request.form.get("amount", ""))
        kind = request.form.get("kind", "")
        category = request.form.get("category", "Other")
        tx_date = request.form.get("tx_date", date.today().isoformat())
        datetime.strptime(tx_date, "%Y-%m-%d")
        if not title or amount <= 0 or kind not in ("income", "expense"):
            raise ValueError()
        if category not in CATEGORIES:
            category = "Other"
    except (ValueError, TypeError):
        flash("Invalid details. The transaction was not updated.", "error")
        return redirect(url_for("dashboard"))
    with get_db() as db:
        db.execute("""UPDATE transactions SET title=?,amount=?,kind=?,category=?,tx_date=?,note=? WHERE id=?""",
                   (title, amount, kind, category, tx_date, request.form.get("note","").strip(), transaction_id))
    flash("Transaction updated.", "success")
    return redirect(url_for("dashboard", month=tx_date[:7]))

@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):
    with get_db() as db:
        db.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
    flash("Transaction deleted.", "success")
    return redirect(url_for("dashboard"))

@app.route("/export")
def export_csv():
    import csv
    from io import StringIO
    from flask import Response
    with get_db() as db:
        rows = db.execute("SELECT title,amount,kind,category,tx_date,note FROM transactions ORDER BY tx_date DESC").fetchall()
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Title", "Amount", "Type", "Category", "Date", "Note"])
    for row in rows:
        writer.writerow(list(row))
    return Response("\ufeff" + output.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=expense_tracker_transactions.csv"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
