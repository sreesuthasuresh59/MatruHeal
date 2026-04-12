import os
from dotenv import load_dotenv
from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse
import mysql.connector
from flask import Flask, render_template, request, jsonify, session, redirect, url_for

load_dotenv()

app = Flask(__name__)
app.secret_key = "matruheal_secret"

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")
TARGET_CALL_NUMBER = os.getenv("TARGET_CALL_NUMBER")

twilio_client = None
if TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN:
    twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)


# 🔹 MySQL connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root",
    database="matruheal"
)

cursor = db.cursor(buffered=True)

@app.route("/")
def home():
    return render_template("index.html")

# ================
# SUBMIT SCREENING
# ================
@app.route("/submit-screening", methods=["POST"])
def submit_screening():
    data = request.json

    name = data.get("name")
    contact = data.get("contact")

    negative_questions = ["q1","q2","q3","q4","q5","q6","q7","q8","q9"]
    positive_questions = ["q10"]

    score = 0
    for q in negative_questions:
        score += int(data.get(q, 0))
    for q in positive_questions:
        score -= int(data.get(q, 0))

    if score <= 10:
        risk = "Low"
    elif score <= 22:
        risk = "Moderate"
    else:
        risk = "High"

    district = data.get("district")

    sql = """
        INSERT INTO screenings (score, risk, name, contact, district)
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (score, risk, name, contact, district))
    db.commit()
    screening_id = cursor.lastrowid

    return jsonify({"risk": risk, "score": score, "screening_id": screening_id})

# ===============================
# FOLLOW-UP REQUEST (CONSENT BASED)
# ===============================
@app.route("/request-followup", methods=["POST"])
def request_followup():
    data = request.json
    screening_id = data.get("screening_id")
    preferred_time = data.get("preferred_time")
    
    if screening_id:
        cursor.execute("UPDATE screenings SET follow_up_requested = 1, preferred_time = %s WHERE id = %s", (preferred_time, screening_id))
    else:
        cursor.execute("""
            UPDATE screenings
            SET follow_up_requested = 1,
                preferred_time = %s
            ORDER BY id DESC
            LIMIT 1
        """, (preferred_time,))
    db.commit()
    return jsonify({"status": "ok"})

# ===============================
# ANONYMOUS SUPPORT (DISTRICT SAVED HERE)
# ===============================
@app.route("/request-anonymous-support", methods=["POST"])
def request_anonymous_support():
    data = request.json
    district = data.get("district")
    screening_id = data.get("screening_id")

    if not district and not screening_id:
        return jsonify({"error": "District required"}), 400

    if screening_id:
        if district:
            cursor.execute("UPDATE screenings SET anonymous_support_requested = 1, district = %s WHERE id = %s", (district, screening_id))
        else:
            cursor.execute("UPDATE screenings SET anonymous_support_requested = 1 WHERE id = %s", (screening_id,))
    else:
        cursor.execute("""
            UPDATE screenings
            SET anonymous_support_requested = 1,
                district = %s
            ORDER BY id DESC
            LIMIT 1
        """, (district,))
    db.commit()

    return jsonify({"status": "ok"})

# ===============================
# UPDATE DETAILS (SWITCH TO IDENTIFIED)
# ===============================
@app.route("/update-details", methods=["POST"])
def update_details():
    data = request.json
    screening_id = data.get("screening_id")
    name = data.get("name")
    contact = data.get("contact")
    district = data.get("district")
    preferred_time = data.get("preferred_time")
    
    if not screening_id or not contact:
        return jsonify({"error": "Missing info"}), 400
        
    cursor.execute("""
        UPDATE screenings 
        SET name = %s, contact = %s, district = %s, follow_up_requested = 1, preferred_time = %s
        WHERE id = %s
    """, (name, contact, district, preferred_time, screening_id))
    db.commit()
    return jsonify({"status": "ok"})

# ===============================
# NGO DASHBOARD
# ===============================
@app.route("/ngo-login", methods=["GET", "POST"])
def ngo_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        
        cursor.execute("SELECT id password_hash FROM ngo_users WHERE username = %s AND password_hash = %s", (username, password))
        user = cursor.fetchone()
        
        if user:
            session["ngo_logged_in"] = True
            return redirect(url_for("ngo_dashboard"))
        else:
            return render_template("ngo_login.html", error="Invalid credentials")
            
    return render_template("ngo_login.html")

@app.route("/ngo-logout")
def ngo_logout():
    session.pop("ngo_logged_in", None)
    return redirect(url_for("home"))

@app.route("/ngo-dashboard")
def ngo_dashboard():
    if not session.get("ngo_logged_in"):
        return redirect(url_for("ngo_login"))

    cursor.execute("""
        SELECT id, risk, district,
               anonymous_support_requested,
               follow_up_requested,
               name, contact, created_at, status, preferred_time
        FROM screenings
        ORDER BY id DESC
    """)
    rows = cursor.fetchall()

    cursor.execute("""
        SELECT district,
               SUM(risk = 'Low'),
               SUM(risk = 'Moderate'),
               SUM(risk = 'High')
        FROM screenings
        WHERE district IS NOT NULL AND district != ''
        GROUP BY district
    """)
    summary = cursor.fetchall()

    return render_template(
        "ngo_dashboard.html",
        rows=rows,
        summary=summary
    )

# ===============================
# STATUS UPDATE
# ===============================
@app.route("/update-status/<int:screening_id>", methods=["POST"])
def update_status(screening_id):
    if not session.get("ngo_logged_in"):
        return jsonify({"error": "Unauthorized"}), 401
    status = request.json.get("status")
    cursor.execute("UPDATE screenings SET status = %s WHERE id = %s", (status, screening_id))
    db.commit()
    return jsonify({"status": "ok"})

# ===============================
# CHAT ROUTES
# ===============================
@app.route("/chat/<int:screening_id>")
def chat_view(screening_id):
    sender = "ngo" if session.get("ngo_logged_in") else "user"
    return render_template("chat.html", screening_id=screening_id, sender=sender)

@app.route("/api/whoami")
def whoami():
    if session.get('ngo_logged_in'):
        return jsonify({"role": "ngo", "back_url": "/ngo-dashboard"})
    else:
        return jsonify({"role": "user", "back_url": "/"})

@app.route("/api/chat/<int:screening_id>/messages", methods=["GET"])
def get_messages(screening_id):
    cursor.execute("SELECT id, sender, message_text, created_at FROM messages WHERE screening_id = %s ORDER BY created_at ASC", (screening_id,))
    messages = [{"id": r[0], "sender": r[1], "text": r[2], "timestamp": r[3].strftime("%Y-%m-%d %H:%M:%S")} for r in cursor.fetchall()]
    return jsonify({"messages": messages})

@app.route("/api/chat/<int:screening_id>/send", methods=["POST"])
def send_message(screening_id):
    data = request.get_json(silent=True) or {}
    sender = "ngo" if session.get("ngo_logged_in") else "user"
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "No text"}), 400
        
    cursor.execute("INSERT INTO messages (screening_id, sender, message_text) VALUES (%s, %s, %s)", (screening_id, sender, text))
    db.commit()
    return jsonify({"status": "ok", "sender": sender})


# ===============================
# TWILIO CALL ROUTE
# ===============================
@app.route("/trigger-call", methods=["POST"])
def trigger_call():
    if not session.get("ngo_logged_in"):
        return jsonify({"error": "Unauthorized"}), 401
    
    user_phone = request.json.get("user_phone")
    if not twilio_client:
        return jsonify({"error": "Twilio is not configured properly."}), 500

    try:
        call = twilio_client.calls.create(
            to=TARGET_CALL_NUMBER,
            from_=TWILIO_PHONE_NUMBER,
            twiml='<Response><Say voice="alice">Hello… this is from MatruHeal. We’re reaching out to remind you that you are not alone. Whatever you’re going through, your feelings are valid and important. Your privacy is completely safe with us. You can speak freely, without fear or judgment. Whenever you feel ready, we are here to listen and support you. Take your time… we’re here for you.</Say></Response>'
        )
        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5001)
