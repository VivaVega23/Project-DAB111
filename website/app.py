from flask import Flask, render_template
import sqlite3
from pathlib import Path

app = Flask(__name__)

DB_PATH = Path(__file__).resolve().parent.parent / "database" / "project.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    return render_template("index.html", show_records=False)


@app.route("/records")
def records():

    conn = get_connection()

    records = conn.execute("""
        SELECT *
        FROM superstore_orders
        LIMIT 100
    """).fetchall()

    chart_data = conn.execute("""
        SELECT category,
               ROUND(SUM(sales),2)
        FROM superstore_orders
        GROUP BY category
    """).fetchall()

    conn.close()

    labels = [row[0] for row in chart_data]
    values = [row[1] for row in chart_data]

    return render_template(
        "index.html",
        show_records=True,
        records=records,
        labels=labels,
        values=values
    )


@app.route("/summary")
def summary():

    conn = get_connection()

    total_records = conn.execute(
        "SELECT COUNT(*) FROM superstore_orders"
    ).fetchone()[0]

    total_sales = conn.execute(
        "SELECT ROUND(SUM(sales),2) FROM superstore_orders"
    ).fetchone()[0]

    total_profit = conn.execute(
        "SELECT ROUND(SUM(profit),2) FROM superstore_orders"
    ).fetchone()[0]

    average_sales = conn.execute(
        "SELECT ROUND(AVG(sales),2) FROM superstore_orders"
    ).fetchone()[0]

    average_profit = conn.execute(
        "SELECT ROUND(AVG(profit),2) FROM superstore_orders"
    ).fetchone()[0]

    category_counts = conn.execute("""
        SELECT category,
               COUNT(*)
        FROM superstore_orders
        GROUP BY category
    """).fetchall()

    conn.close()

    return render_template(
        "summary.html",
        total_records=total_records,
        total_sales=total_sales,
        total_profit=total_profit,
        average_sales=average_sales,
        average_profit=average_profit,
        category_counts=category_counts
    )


if __name__ == "__main__":
    app.run(debug=True)