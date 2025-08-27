import mysql.connector
import random

# Sample demo data
rooms = ["101", "102", "103", "104", "105"]
guests = ["Ali", "John", "Maria", "Haziq", "Sophia"]
requests = ["Extra towel", "Room cleaning", "Food order", "Fix aircond", "Laundry service"]
statuses = ["Pending", "In Progress", "Completed"]

# Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="P@ss1234",  # replace with your MySQL password
    database="pegasus"
)
cursor = conn.cursor()

# Insert demo jobs
for i in range(10):
    room = random.choice(rooms)
    guest = random.choice(guests)
    request = random.choice(requests)
    status = random.choice(statuses)

    cursor.execute(
        """
        INSERT INTO jobs (title, room_number, guest_name, request_detail, status, created_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
        """,
        (f"Request {i+1}", room, guest, request, status)
    )

conn.commit()
print("Demo jobs seeded successfully!")

cursor.close()
conn.close()
