from flask import Flask, render_template, request, redirect, url_for
import datetime
import threading
import time
from jobs_db import get_jobs, create_job, assign_job, start_job, complete_job
from users_db import get_users

app = Flask(__name__)

# ===== Escalation System =====
def check_escalations():
    while True:
        now = datetime.datetime.now()
        jobs = get_jobs()
        for job in jobs:
            if job["status"] != "completed":
                elapsed = (now - job["created_at"]).total_seconds()
                if elapsed > 30:  # 30 seconds threshold for demo
                    print(f"[ESCALATION] Job {job['id']} is overdue!")
        time.sleep(10)

threading.Thread(target=check_escalations, daemon=True).start()

# ===== Routes =====
@app.route('/')
def index():
    return render_template("index.html")

@app.route('/create_job', methods=['GET', 'POST'])
def create_job_route():
    if request.method == 'POST':
        guest = request.form['guest']
        request_detail = request.form['request_detail']
        create_job(guest, request_detail)
        return redirect(url_for('index'))
    return render_template("create_job.html")

@app.route('/staff_dashboard', methods=['GET', 'POST'])
def staff_dashboard():
    if request.method == 'POST':
        action = request.form['action']
        job_id = int(request.form['job_id'])

        if action == 'assign':
            assign_job(job_id)
        elif action == 'start':
            start_job(job_id)
        elif action == 'complete':
            complete_job(job_id)

        return redirect(url_for('staff_dashboard'))

    # Show all jobs, unassigned first
    sorted_jobs = get_jobs()
    return render_template("staff_dashboard.html", jobs=sorted_jobs)

@app.route('/manager_dashboard')
def manager_dashboard():
    jobs = get_jobs()
    users = get_users()

    total_jobs = len(jobs)
    completed = len([j for j in jobs if j["status"] == "completed"])
    pending = total_jobs - completed

    return render_template(
        "manager_dashboard.html",
        total=total_jobs,
        completed=completed,
        pending=pending,
        jobs=jobs,
        users=users
    )

# ===== Safe Flask Startup =====
if __name__ == '__main__':
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=True)
