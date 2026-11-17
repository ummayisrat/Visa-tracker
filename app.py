from flask import Flask, render_template, request, redirect, session
import sqlite3
import secrets
from datetime import date, timedelta


from config import USERNAME, PASSWORD, SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY

STATUS_LIST = ["Document Collected", "Submitted", "Biometric", "Processing", "Approved", "Rejected"]
DEFAULT_DOCS = ["Passport Copy", "Photo", "NID Copy", "Bank Statement", "Visa Application Form"]


def setup_database():
    connection = sqlite3.connect("database.db")
    connection.execute("""
        CREATE TABLE IF NOT EXISTS clients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            country TEXT,
            passport TEXT,
            passport_issue TEXT,
            passport_expiry TEXT,
            status TEXT,
            birthdate TEXT,
            tracking_code TEXT
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_id INTEGER,
            doc_name TEXT,
            received INTEGER DEFAULT 0
        )
    """)
    connection.commit()
    connection.close()


setup_database()


@app.before_request
def check_login():
    if request.endpoint not in ("login", "static", "track") and not session.get("logged_in"):
        return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == USERNAME and password == PASSWORD:
            session["logged_in"] = True
            return redirect("/welcome")
        else:
            return render_template("login.html", error="Wrong username or password")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/welcome")
def welcome():
    return render_template("welcome.html")


@app.route("/")
def home():
    return redirect("/clients")


@app.route("/clients")
def clients():
    search = request.args.get("search", "")
    pattern = "%" + search + "%"

    connection = sqlite3.connect("database.db")
    all_clients = connection.execute(
        "SELECT * FROM clients WHERE name LIKE ? OR phone LIKE ? OR passport LIKE ?",
        (pattern, pattern, pattern)
    ).fetchall()
    status_counts = connection.execute(
        "SELECT status, COUNT(*) FROM clients GROUP BY status"
    ).fetchall()
    connection.close()

    limit_date = str(date.today() + timedelta(days=180))

    return render_template(
        "clients.html",
        clients=all_clients,
        status_list=STATUS_LIST,
        limit_date=limit_date,
        search=search,
        status_counts=status_counts
    )


@app.route("/add", methods=["GET", "POST"])
def add_client():
    if request.method == "POST":
        name = request.form["name"]
        birthdate = request.form["birthdate"]
        phone = request.form["phone"]
        country = request.form["country"]
        passport = request.form["passport"]
        passport_issue = request.form["passport_issue"]
        passport_expiry = request.form["passport_expiry"]
        status = "Document Collected"
        tracking_code = secrets.token_urlsafe(8)

        connection = sqlite3.connect("database.db")
        connection.execute(
            "INSERT INTO clients (name, phone, country, passport, passport_issue, passport_expiry, status, birthdate, tracking_code) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (name, phone, country, passport, passport_issue, passport_expiry, status, birthdate, tracking_code)
        )
        connection.commit()
        connection.close()

        return redirect("/clients")

    return render_template("add_client.html")


@app.route("/update_status/<int:client_id>", methods=["POST"])
def update_status(client_id):
    new_status = request.form["status"]

    connection = sqlite3.connect("database.db")
    connection.execute(
        "UPDATE clients SET status = ? WHERE id = ?",
        (new_status, client_id)
    )
    connection.commit()
    connection.close()

    return redirect("/clients")


@app.route("/edit/<int:client_id>", methods=["GET", "POST"])
def edit_client(client_id):
    connection = sqlite3.connect("database.db")

    if request.method == "POST":
        name = request.form["name"]
        birthdate = request.form["birthdate"]
        phone = request.form["phone"]
        country = request.form["country"]
        passport = request.form["passport"]
        passport_issue = request.form["passport_issue"]
        passport_expiry = request.form["passport_expiry"]

        connection.execute(
            "UPDATE clients SET name = ?, birthdate = ?, phone = ?, country = ?, passport = ?, passport_issue = ?, passport_expiry = ? WHERE id = ?",
            (name, birthdate, phone, country, passport, passport_issue, passport_expiry, client_id)
        )
        connection.commit()
        connection.close()
        return redirect("/clients")

    client = connection.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    connection.close()
    return render_template("edit_client.html", client=client)


@app.route("/delete/<int:client_id>", methods=["POST"])
def delete_client(client_id):
    connection = sqlite3.connect("database.db")
    connection.execute("DELETE FROM documents WHERE client_id = ?", (client_id,))
    connection.execute("DELETE FROM clients WHERE id = ?", (client_id,))
    connection.commit()
    connection.close()
    return redirect("/clients")


@app.route("/documents/<int:client_id>", methods=["GET", "POST"])
def documents(client_id):
    connection = sqlite3.connect("database.db")

    if request.method == "POST":
        received_ids = request.form.getlist("received")
        connection.execute("UPDATE documents SET received = 0 WHERE client_id = ?", (client_id,))
        for doc_id in received_ids:
            connection.execute(
                "UPDATE documents SET received = 1 WHERE id = ? AND client_id = ?",
                (doc_id, client_id)
            )
        connection.commit()
        connection.close()
        return redirect("/documents/" + str(client_id))

    client = connection.execute("SELECT * FROM clients WHERE id = ?", (client_id,)).fetchone()
    docs = connection.execute("SELECT * FROM documents WHERE client_id = ?", (client_id,)).fetchall()

    if len(docs) == 0:
        for doc_name in DEFAULT_DOCS:
            connection.execute(
                "INSERT INTO documents (client_id, doc_name) VALUES (?, ?)",
                (client_id, doc_name)
            )
        connection.commit()
        docs = connection.execute("SELECT * FROM documents WHERE client_id = ?", (client_id,)).fetchall()

    connection.close()
    return render_template("documents.html", client=client, docs=docs)


@app.route("/track/<code>")
def track(code):
    connection = sqlite3.connect("database.db")
    client = connection.execute(
        "SELECT name, country, status FROM clients WHERE tracking_code = ?",
        (code,)
    ).fetchone()
    connection.close()
    return render_template("track.html", client=client, status_list=STATUS_LIST)


app.run(host="0.0.0.0", port=5000, debug=False)