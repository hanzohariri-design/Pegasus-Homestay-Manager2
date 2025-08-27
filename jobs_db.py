import mysql.connector
import datetime

# ===== MySQL Connection =====
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="P@ss1234",  # Replace with your MySQL password
    database="pegasus"
)
cursor = conn.cursor(dictionary=True)

# ===== Jobs Functions =====
def get_jobs():
    """Fetch all jobs and calculate overdue flag."""
    cursor.execute("SELECT * FROM jobs ORDER BY created_at DESC")
    jobs = cursor.fetchall()
    now = datetime.datetime.now()
    for job in jobs:
        created = job['created_at']
        overdue_seconds = job.get('overdue_seconds', 30)
        job['overdue'] = (job['status'].lower() != 'completed') and (
            (now - created).total_seconds() > overdue_seconds
        )
    return jobs

def create_job(room_number, guest_name, request_detail, overdue_seconds=30):
    """Insert a new job with correct field mapping."""
    cursor.execute(
        """
        INSERT INTO jobs 
        (id, title, guest, request_detail, status, assigned_staff, created at, completed_at, overdue_seconds, room_number, guest_name) 
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (guest_name, request_detail, 'Pending', 'Unassigned', datetime.datetime.now(), overdue_seconds, room_number)
    )
    conn.commit()

def assign_job(job_id, staff_name="staff"):
    cursor.execute(
        "UPDATE jobs SET assigned_staff=%s, status='Assigned' WHERE id=%s",
        (staff_name, job_id)
    )
    conn.commit()

def start_job(job_id):
    cursor.execute(
        "UPDATE jobs SET status='In Progress' WHERE id=%s",
        (job_id,)
    )
    conn.commit()

def complete_job(job_id):
    cursor.execute(
        "UPDATE jobs SET status='Completed', completed_at=%s WHERE id=%s",
        (datetime.datetime.now(), job_id)
    )
    conn.commit()


# ===== Reports Functions =====
def get_reports():
    """Fetch all reports."""
    cursor.execute("SELECT * FROM reports ORDER BY created_at DESC")
    return cursor.fetchall()

def create_report(request_detail):
    """Insert a new report with correct field mapping."""
    cursor.execute(
        """
        INSERT INTO reports (request_detail, status, assigned_staff, created_at)
        VALUES (%s, %s, %s, %s)
        """,
        (request_detail, 'Pending', 'Unassigned', datetime.datetime.now())
    )
    conn.commit()
