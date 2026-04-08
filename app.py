from flask import Flask, render_template, request, jsonify
import mysql.connector

app = Flask(__name__)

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

    sql = """
        INSERT INTO screenings (score, risk, name, contact)
        VALUES (%s, %s, %s, %s)
    """
    cursor.execute(sql, (score, risk, name, contact))
    db.commit()

    return jsonify({"risk": risk, "score": score})

# ===============================
# FOLLOW-UP REQUEST (CONSENT BASED)
# ===============================
@app.route("/request-followup", methods=["POST"])
def request_followup():
    cursor.execute("""
        UPDATE screenings
        SET follow_up_requested = 1
        ORDER BY id DESC
        LIMIT 1
    """)
    db.commit()
    return jsonify({"status": "ok"})

# ===============================
# ANONYMOUS SUPPORT (DISTRICT SAVED HERE)
# ===============================
@app.route("/request-anonymous-support", methods=["POST"])
def request_anonymous_support():
    data = request.json
    district = data.get("district")

    if not district:
        return jsonify({"error": "District required"}), 400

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
# NGO DASHBOARD
# ===============================
@app.route("/ngo-dashboard")
def ngo_dashboard():
    cursor.execute("""
        SELECT id, risk, district,
               anonymous_support_requested,
               follow_up_requested,
               name, contact, created_at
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


if __name__ == "__main__":
    app.run(debug=True, port=5001)
