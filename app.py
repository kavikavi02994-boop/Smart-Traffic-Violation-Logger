from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import qrcode
import os

app = Flask(__name__)

# QR folder create
os.makedirs("static/qr", exist_ok=True)


# ---------------- DATABASE ----------------

def create_database():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS violations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_number TEXT,
        violation_type TEXT,
        location TEXT,
        date TEXT,
        fine INTEGER,
        status TEXT
    )
    """)

    conn.commit()
    conn.close()


create_database()


# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ADD VIOLATION ----------------

@app.route("/add", methods=["GET", "POST"])
def add():

    if request.method == "POST":

        vehicle = request.form["vehicle_number"]
        violation = request.form["violation_type"]
        location = request.form["location"]
        date = request.form["date"]
        fine = request.form["fine"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO violations
        (vehicle_number, violation_type, location, date, fine, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            vehicle,
            violation,
            location,
            date,
            fine,
            "Unpaid"
        ))

        violation_id = cursor.lastrowid

        conn.commit()
        conn.close()

        # Create QR code
        img = qrcode.make(vehicle)
        img.save(f"static/qr/{vehicle}.png")

        return redirect(url_for("history"))

    return render_template("add.html")


# ---------------- HISTORY ----------------

@app.route("/history", methods=["GET", "POST"])
def history():

    records = []

    if request.method == "POST":

        vehicle = request.form.get("vehicle_number", "").strip()

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("""
        SELECT * FROM violations
        WHERE vehicle_number = ?
        """, (vehicle,))

        records = cursor.fetchall()

        conn.close()

    return render_template(
        "history.html",
        records=records
    )


# ---------------- MARK AS PAID ----------------

@app.route("/pay/<int:violation_id>", methods=["GET"])
def pay(violation_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE violations
    SET status = 'Paid'
    WHERE id = ?
    """, (violation_id,))

    conn.commit()
    conn.close()

    return redirect(url_for("history"))


# ---------------- RECEIPT ----------------

@app.route("/receipt/<int:violation_id>", methods=["GET", "POST"])
def receipt(violation_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM violations
    WHERE id = ?
    """, (violation_id,))

    record = cursor.fetchone()

    conn.close()

    if record is None:
        return "Violation record not found!"

    return render_template(
        "receipt.html",
        record=record
    )


# ---------------- RUN APP ----------------

if __name__ == "__main__":
    app.run(debug=True)