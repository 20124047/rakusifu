from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect("shifts.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS shifts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            date TEXT,
            status TEXT
        )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/submit")
def submit():
    return render_template("submit.html")

@app.route("/complete", methods=["POST"])
def complete():
    name = request.form["name"]
    dates = request.form.getlist("dates")
    statuses = request.form.getlist("statuses")

    conn = sqlite3.connect("shifts.db")
    cursor = conn.cursor()

    # 1件ずつ重複チェック（削除）して保存
    for date, status in zip(dates, statuses):
        # 1. 同じ「名前」かつ「日付」のデータがあれば先に消す（上書き対応）
        cursor.execute(
            "DELETE FROM shifts WHERE name = ? AND date = ?",
            (name, date)
        )
        
        # 2. 新しいデータを追加する
        cursor.execute(
            "INSERT INTO shifts (name, date, status) VALUES (?, ?, ?)",
            (name, date, status)
        )

    conn.commit()
    conn.close()

    return redirect(url_for("shifts"))

@app.route("/shifts")
def shifts():
    conn = sqlite3.connect("shifts.db")
    cursor = conn.cursor()

    # 日付（date）順に並び替えて取得
    cursor.execute("SELECT * FROM shifts ORDER BY date ASC, name ASC")
    data = cursor.fetchall()

    conn.close()

    return render_template("shifts.html", shifts=data)

@app.route("/delete", methods=["POST"])
def delete():
    shift_id = request.form["id"]

    conn = sqlite3.connect("shifts.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM shifts WHERE id=?", (shift_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("shifts"))

if __name__ == "__main__":
    init_db()
    app.run(debug=True) 