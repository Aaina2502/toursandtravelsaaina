from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "supersecretkey"   # required for admin login session

# ---------------- ADMIN CREDENTIALS ----------------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "12345"


# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    conn = sqlite3.connect("bookings.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- CREATE TABLE (RUN ONCE) ----------------
def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            destination TEXT,
            travel_date TEXT,
            message TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


# ---------------- HOME PAGE ----------------
@app.route("/")
def home():
    return render_template("home.html")


# ---------------- ABOUT PAGE ----------------
@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- CONTACT PAGE ----------------
@app.route("/contact")
def contact():
    return render_template("contact.html")


# ---------------- DESTINATION DETAILS ----------------
@app.route("/destination/<name>")
def destination(name):
    destinations = {
        "mussoorie": {
            "title": "mussoorie",
            "price": "₹5,000",
            "image": "images/mussoorie.jpg",
            "description": "beautiful trekking routes, nightlife, waterfalls and beautiful sunsets in mussoorie."
        },
        "kedarnath": {
            "title": "kedarnath",
            "price": "₹10,000",
            "image": "images/kedarnath.jpg",
            "description": "Visit the beautiful shiv temple ,adrenline trekking routes with heritage culture in kedarnath."
        },
        "rishikesh": {
            "title": "rishikesh",
            "price": "₹8,000",
            "image": "images/rishikesh.jpg",
            "description": "peaceful ganga aarti and river rafting in scaring river plus bungee jumping in rishikesh."
        }
    }
    name = name.lower()

    if name not in destinations:
        return "Destination not found", 404

    return render_template("destination.html", data=destinations[name])


# ---------------- BOOKING FORM ----------------
@app.route("/book", methods=["GET", "POST"])
def book():
    destination = request.args.get("destination", "")

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        destination = request.form["destination"]
        date = request.form["date"]
        message = request.form["message"]

        conn = get_db_connection()
        conn.execute(
            "INSERT INTO bookings (name, email, phone, destination, travel_date, message) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, phone, destination, date, message)
        )
        conn.commit()
        conn.close()

        return render_template(
            "booking.html",
            success=True,
            name=name,
            destination=destination
        )

    return render_template("booking.html", success=False, destination=destination)


# ---------------- ADMIN LOGIN ----------------
@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect("/admin")
        else:
            error = "Invalid username or password"

    return render_template("admin_login.html", error=error)


# ---------------- ADMIN PAGE (PROTECTED) ----------------
@app.route("/admin")
def admin():
    if not session.get("admin_logged_in"):
        return redirect("/admin-login")

    conn = get_db_connection()
    bookings = conn.execute("SELECT * FROM bookings ORDER BY id DESC").fetchall()
    conn.close()

    return render_template("admin.html", bookings=bookings)

@app.route("/delete-booking/<int:id>")
def delete_booking(id):
    if not session.get("admin_logged_in"):
        return redirect("/admin-login")

    conn = get_db_connection()
    conn.execute("DELETE FROM bookings WHERE id = ?", (id,))
    conn.commit()
    conn.close()

    return redirect("/admin")



# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect("/")


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
