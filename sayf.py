import mysql.connector
from datetime import datetime

# ===== Database Connection =====
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",      # same as app.py
        user="root",           # same as app.py
        password="yourpassword",  # same as app.py
        database="pegasus"     # same DB name
    )

# ===== Insert Job =====
def insert_job(title, request_detail, status, assigned_to, room_number, guest_id, contact_info=None):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 1. Insert or get guest
        cursor.execute("SELECT id FROM guests WHERE name = %s", (guest_id,))
        guest = cursor.fetchone()
        if guest:
            guest_id = guest[0]
        else:
            cursor.execute("INSERT INTO guests (name, contact_info) VALUES (%s, %s)", (guest_id, contact_info))
            guest_id = cursor.lastrowid

        # 2. Insert or get room
        cursor.execute("SELECT id FROM rooms WHERE room_number = %s", (room_number,))
        room = cursor.fetchone()
        if room:
            room_id = room[0]
        else:
            cursor.execute("INSERT INTO rooms (room_number, status) VALUES (%s, %s)", (room_number, "Occupied"))
            room_id = cursor.lastrowid

        # 3. Insert job linked to guest & room
        cursor.execute("""
            INSERT INTO jobs (title, request_detail, status, assigned_to, created_at, guest_id, room_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (title, request_detail, status, assigned_to, datetime.now(), guest_id, room_id))

        conn.commit()
        cursor.close()
        conn.close()
        print("Job successfully inserted into database.")

    except mysql.connector.Error as err:
        print(f"MySQL Error in insert_job: {err}")


# ===== Get Jobs (for bot checks) =====
def get_jobs():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT j.id, j.title, j.status, j.assigned_to, j.request_detail,
                   g.name AS guest_id, r.room_number, j.created_at
            FROM jobs j
            LEFT JOIN guests g ON j.guest_id = g.id
            LEFT JOIN rooms r ON j.room_id = r.id
            ORDER BY j.created_at DESC
        """)
        jobs = cursor.fetchall()
        cursor.close()
        conn.close()
        return jobs
    except mysql.connector.Error as err:
        print(f"MySQL Error in get_jobs: {err}")
        return []
