from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from datetime import datetime
import mysql.connector
import csv
import io

app = Flask(__name__)
app.secret_key = "pegasus-secret"

# MySQL connection configuration
db_config = {
    'host': 'localhost',         # MySQL server
    'user': 'haziq',             # MySQL user
    'password': 'P@ss1234',  # MySQL password
    'database': 'pegasus_db'     # Your database
}

# Function to fetch reports from MySQL
def get_reports_from_mysql():
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM reports ORDER BY timestamp DESC")
        reports = cursor.fetchall()
        cursor.close()
        conn.close()

        # Convert timestamp strings to datetime objects
        for r in reports:
            if isinstance(r['timestamp'], str):
                r['timestamp'] = datetime.strptime(r['timestamp'], '%Y-%m-%d %H:%M:%S')
        return reports

    except mysql.connector.Error as err:
        print(f"MySQL Error: {err}")
        return []

# Mock staff list
staff_members = ["John", "Alice", "Maria", "David"]

# In-memory job storage (mock database)
jobs = [
    {"id": 1, "title": "Fix AC in Room 201", "status": "Pending", "assigned_to": "John", "timestamp": datetime.now()},
    {"id": 2, "title": "Repair TV in Room 305", "status": "In Progress", "assigned_to": "Alice", "timestamp": datetime.now()},
    {"id": 3, "title": "Clean Pool", "status": "Pending", "assigned_to": "Unassigned", "timestamp": datetime.now()},
]

# ===== Routes =====
@app.route("/")
def home():
    sorted_jobs = sorted(jobs, key=lambda x: x["timestamp"], reverse=True)
    return render_template("index.html", jobs=sorted_jobs)

@app.route("/staff_dashboard")
def staff_dashboard():
    return render_template("staff_dashboard.html", jobs=jobs)

@app.route("/manager_dashboard")
def manager_dashboard():
    return render_template("manager_dashboard.html", jobs=jobs, staff=staff_members)

@app.route("/create_job", methods=["GET", "POST"])
def create_job():
    if request.method == "POST":
        new_id = len(jobs) + 1
        new_job = {
            "id": new_id,
            "title": request.form["title"],
            "status": "Pending",
            "assigned_to": "Unassigned",
            "timestamp": datetime.now()
        }
        jobs.append(new_job)

        # Insert into MySQL reports table
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO reports (title, status, assigned_to, timestamp) VALUES (%s, %s, %s, %s)",
                (new_job["title"], new_job["status"], new_job["assigned_to"], new_job["timestamp"])
            )
            conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            flash(f"MySQL insert error: {err}", "danger")

        flash("Job created successfully!", "success")
        return redirect(url_for("manager_dashboard"))
    return render_template("create_job.html")

@app.route("/live_jobs")
def live_jobs():
    return render_template("live_jobs.html", jobs=jobs)

@app.route("/user_management")
def user_management():
    return render_template("user_management.html")

# ===== Patched Reports Route =====
@app.route("/reports")
def reports():
    # Fetch from MySQL
    reports_data = get_reports_from_mysql()

    # CSV export
    if request.args.get('export') == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Title', 'Status', 'Assigned To', 'Timestamp'])
        for r in reports_data:
            writer.writerow([r['id'], r['title'], r['status'], r['assigned_to'], r['timestamp']])
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='reports.csv'
        )

    return render_template("reports.html", reports=reports_data)

# ===== Job Actions =====
@app.route("/update_status/<int:job_id>", methods=["POST"])
def update_status(job_id):
    new_status = request.form["status"]
    for job in jobs:
        if job["id"] == job_id:
            job["status"] = new_status
            flash(f"Job {job_id} status updated to {new_status}", "info")
            break
    return redirect(url_for("manager_dashboard"))

@app.route("/reassign/<int:job_id>", methods=["POST"])
def reassign_job(job_id):
    new_assignee = request.form["assigned_to"]
    for job in jobs:
        if job["id"] == job_id:
            job["assigned_to"] = new_assignee
            flash(f"Job {job_id} reassigned to {new_assignee}", "info")
            break
    return redirect(url_for("manager_dashboard"))

@app.route("/start_job/<int:job_id>", methods=["POST"])
def start_job(job_id):
    for job in jobs:
        if job["id"] == job_id:
            job["status"] = "In Progress"
            flash(f"Job {job_id} started.", "success")
            break
    return redirect(url_for("staff_dashboard"))

@app.route("/complete_job/<int:job_id>", methods=["POST"])
def complete_job(job_id):
    for job in jobs:
        if job["id"] == job_id:
            job["status"] = "Completed"
            flash(f"Job {job_id} completed.", "success")
            break
    return redirect(url_for("staff_dashboard"))

@app.route("/cancel_job/<int:job_id>", methods=["POST"])
def cancel_job(job_id):
    global jobs
    jobs = [job for job in jobs if job["id"] != job_id]
    flash(f"Job {job_id} has been cancelled.", "warning")
    return redirect(url_for("manager_dashboard"))

if __name__ == "__main__":
    app.run(debug=True)
