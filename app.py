import json
from flask import Flask, jsonify, request
from db_connect import get_connection
from collections import OrderedDict

app = Flask(__name__)

# ---------------------------------------------------------
# 1️⃣ GET EVENTS (Dynamic from PostgreSQL)
# ---------------------------------------------------------
@app.route('/events', methods=['GET'])
def get_events():
    conn = get_connection()
    cur = conn.cursor()

    # Fetch events with category names
    cur.execute("""
        SELECT e.id, e.event_date, e.event_name, e.description, e.venue, e.city,
               e.total_seats, e.available_seats, e.price, e.category_id, c.category_name, e.image,
               e.created_at, e.updated_at
        FROM events e
        LEFT JOIN categories c ON e.category_id = c.id
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    events_list = []

    for r in rows:
        event = OrderedDict()
        event["id"] = r[0]
        event["event_date"] = r[1].strftime("%d/%m/%Y") if r[1] else None
        event["event_name"] = r[2]
        event["description"] = r[3]
        event["venue"] = r[4]
        event["city"] = r[5]
        event["total_seats"] = r[6]
        event["available_seats"] = r[7]
        event["price"] = float(r[8]) if r[8] is not None else None
        event["category_id"] = r[9]
        event["category"] = r[10]  # category name
        event["image"] = r[11]
        event["created_at"] = r[12].strftime("%d/%m/%Y %H:%M:%S") if r[12] else None
        event["updated_at"] = r[13].strftime("%d/%m/%Y %H:%M:%S") if r[13] else None

        events_list.append(event)

    # Wrap events in a dictionary with a title
    event_result = {
        "title": "Events List",
        "events": events_list
    }

    return json.dumps(event_result, indent=2), 200, {"Content-Type": "application/json"}


# ---------------------------------------------------------
# 2️⃣ GET AVAILABLE SLOTS (Dynamic from PostgreSQL)
# ---------------------------------------------------------
@app.route('/slots', methods=['GET'])
def get_slots():
    conn = get_connection()
    cur = conn.cursor()

    # Fetch available slots with event names
    cur.execute("""
        SELECT s.id, s.event_id, e.event_name, s.event_date, s.slot_start_time, s.slot_end_time, s.total_seats, s.available_seats
        FROM slots s
        LEFT JOIN events e ON s.event_id = e.id
        WHERE s.slot_status = 'available'
        ORDER BY s.event_id, s.slot_start_time
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    slots_list = []

    for r in rows:
        slot = OrderedDict()
        slot["slot_id"] = r[0]
        slot["event_id"] = r[1]
        slot["event_name"] = r[2]
        slot["event_date"] = r[3].strftime("%d/%m/%Y") if r[3] else None
        slot["start_time"] = r[4].strftime("%H:%M") if r[4] else None
        slot["end_time"] = r[5].strftime("%H:%M") if r[5] else None
        slot["total_seats"] = r[6]
        slot["available_seats"] = r[7]
        slot["available"] = True
        slots_list.append(slot)

    result = {
        "title": "Available Slots",
        "slots": slots_list
    }

    return json.dumps(result, indent=2), 200, {"Content-Type": "application/json"}


# ---------------------------------------------------------
# 3️⃣ BOOK API
# http://127.0.0.1:5000/book
# ---------------------------------------------------------
@app.route('/book', methods=['POST'])
def book_event():
    data = request.json

    user_id = data.get("user_id")
    event_id = data.get("event_id")
    slot_id = data.get("slot_id")
    number_of_seats = data.get("number_of_seats")
    total_price = data.get("total_price")
    
    if not all([user_id, event_id, slot_id, number_of_seats, total_price]):
        return jsonify({"error": "Missing required fields"}), 400

    conn = get_connection()
    cur = conn.cursor()

    # Insert booking into events_booking table
    cur.execute("""
        INSERT INTO events_booking
        (user_id, event_id, slot_id, booking_date, number_of_seats, total_price, book_status, created_at, updated_at)
        VALUES (%s, %s, %s, NOW(), %s, %s, 'booked', NOW(), NOW())
        RETURNING id
    """, (user_id, event_id, slot_id, number_of_seats, total_price))
    
    booking_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Booking successful", "booking_id": booking_id}), 201


# ---------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
