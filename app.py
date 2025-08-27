from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from datetime import datetime

app = Flask(__name__)

# ===== Database Connection =====
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",      # change if needed
        user="root",           # change if needed
        password="P@ss1234",  # change if needed
        database="pegasus"     # change to your DB name
    )

# ===== Fetch Jobs =====
def get_jobs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Join jobs with guest and rooms
        cursor.execute("""
            SELECT 
    jobs.id,
    jobs.request_detail,
    jobs.status,
    jobs.assigned_to,
    jobs.created_at,
    guests.name AS guest_name,   -- this will show "boboob"
    rooms.room_number AS room_number
FROM jobs
LEFT JOIN guests ON jobs.guest_id = guests.id
LEFT JOIN rooms ON jobs.room_id = rooms.id
ORDER BY jobs.created_at DESC
        """)

        jobs = cursor.fetchall()
        cursor.close()
        conn.close()
        return jobs

    except mysql.connector.Error as err:
        print(f"MySQL Error in get_jobs: {err}")
        return []



# ===== Fetch Reports =====
def fetch_reports():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, title, status, assigned_to, timestamp FROM reports ORDER BY 'timestamp' DESC")
        reports = cursor.fetchall()
        cursor.close()
        conn.close()
        return reports
    except mysql.connector.Error as err:
        print(f"MySQL Error in fetch_reports: {err}")
        return []

# ===== Insert Job =====
def insert_job(title, guest_name, room_number, request_detail, assigned_to=None):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1. Ensure guest exists (insert if new)
        cursor.execute("SELECT id FROM guest WHERE name = %s", (guest_name,))
        guest = cursor.fetchone()
        if guest:
            guest_id = guest[0]
        else:
            cursor.execute("INSERT INTO guest (name) VALUES (%s)", (guest_name,))
            guest_id = cursor.lastrowid

        # 2. Ensure room exists (insert if new)
        cursor.execute("SELECT id FROM rooms WHERE room_number = %s", (room_number,))
        room = cursor.fetchone()
        if room:
            room_id = room[0]
        else:
            cursor.execute("INSERT INTO rooms (room_number) VALUES (%s)", (room_number,))
            room_id = cursor.lastrowid

        # 3. Insert job referencing guest_id + room_id
        cursor.execute("""
            INSERT INTO jobs (title, request_detail, status, assigned_to, guest_id, room_id)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (title, request_detail, "Pending", assigned_to, guest_id, room_id))

        conn.commit()
        cursor.close()
        conn.close()
        return True

    except mysql.connector.Error as err:
        print(f"MySQL Error in insert_job: {err}")
        return False


# ===== Routes =====
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/create_job", methods=["GET", "POST"])
@app.route("/create_job", methods=["GET", "POST"])
def create_job():
    if request.method == "POST":
        title = request.form.get("title", "")
        request_detail = request.form.get("request_detail", "")
        guest_name = request.form.get("guest_name", "")
        room_number = request.form.get("room_number", "")
        assigned_to = "Unassigned"
        status = "Pending"

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)

            # 1️⃣ Find or insert guest
            cursor.execute("SELECT id FROM guest WHERE name = %s", (guest_name,))
            guest_row = cursor.fetchone()
            if guest_row:
                guest_id = guest_row["id"]
            else:
                cursor.execute("INSERT INTO guest (name) VALUES (%s)", (guest_name,))
                guest_id = cursor.lastrowid

            # 2️⃣ Find or validate room
            cursor.execute("SELECT id FROM rooms WHERE room_number = %s", (room_number,))
            room_row = cursor.fetchone()
            if room_row:
                room_id = room_row["id"]
            else:
                # Optional: create the room automatically or raise error
                cursor.execute("INSERT INTO rooms (room_number, status) VALUES (%s, %s)", (room_number, "Occupied"))
                room_id = cursor.lastrowid

            # 3️⃣ Insert job with guest_id and room_id
            cursor.execute("""
                INSERT INTO jobs (title, request_detail, status, assigned_to, guest_id, room_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, NOW())
            """, (title, request_detail, status, assigned_to, guest_id, room_id))

            conn.commit()
            insert_id = cursor.lastrowid
            cursor.close()
            conn.close()

            flash(f"Job #{insert_id} created successfully for guest {guest_name} in room {room_number}.", "success")
            return redirect(url_for("live_jobs"))

        except mysql.connector.Error as err:
            print(f"MySQL Error in create_job: {err}")
            flash("Error creating job. Please check logs.", "danger")
            return redirect(url_for("create_job"))

    return render_template("create_job.html")


@app.route("/manager_dashboard")
def manager_dashboard():
    jobs = get_jobs()
    reports = fetch_reports()
    return render_template("manager_dashboard.html", jobs=jobs, reports=reports)
    
@app.route("/staff_dashboard")
def staff_dashboard():
    jobs = get_jobs()
    return render_template("staff_dashboard.html", jobs=jobs)


@app.route("/live_jobs")
def live_jobs():
    jobs = get_jobs()
    return render_template("live_jobs.html", jobs=jobs)

@app.route("/reports")
def reports():
    reports = fetch_reports()
    return render_template("reports.html", reports=reports)

@app.route("/reassign_job/<int:job_id>", methods=["POST"])
def reassign_job(job_id):
    new_staff = request.form.get("assigned_to")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE jobs SET assigned_to = %s WHERE id = %s",
        (new_staff, job_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
    flash("Job reassigned successfully!", "success")
    return redirect(url_for("manager_dashboard"))

    
@app.route("/user_management")
def user_management():
    return render_template("user_management.html")
    
@app.route("/cancel_job/<int:job_id>", methods=["POST"])
def cancel_job(job_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE jobs SET status = %s WHERE id = %s",
        ("Cancelled", job_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    
    flash("Job cancelled successfully!", "info")
    return redirect(url_for("manager_dashboard"))

    
@app.route("/update_status/<int:job_id>", methods=["POST"])
def update_status(job_id):
    new_status = request.form.get("status", "Pending")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE jobs SET status = %s WHERE id = %s", (new_status, job_id))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error updating job status: {e}")
    return redirect(url_for("manager_dashboard"))



# ===== Run App =====
if __name__ == "__main__":
    app.run(debug=True)
