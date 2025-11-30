from flask import Flask, jsonify, request

app = Flask(__name__)

# Sample data
events = [
    {"id": 1, "name": "Music Concert", "date": "2025-01-10"},
    {"id": 2, "name": "Art Exhibition", "date": "2025-01-15"}
]

slots = [
    {"slot_id": 1, "time": "10:00 AM", "available": True},
    {"slot_id": 2, "time": "2:00 PM", "available": True},
    {"slot_id": 3, "time": "6:00 PM", "available": False},
]

# -------- ROUTES -------- #

@app.route('/events', methods=['GET'])
def get_events():
    return jsonify({"events": events}), 200


@app.route('/slots', methods=['GET'])
def get_slots():
    return jsonify({"slots": slots}), 200


@app.route('/book', methods=['POST'])
def book_ticket():
    data = request.get_json()

    name = data.get("name")
    event_id = data.get("event_id")
    slot_id = data.get("slot_id")

    # Simple validation
    if not name or not event_id or not slot_id:
        return jsonify({"message": "All fields are required"}), 400

    return jsonify({
        "message": "Booking successful",
        "details": {
            "name": name,
            "event_id": event_id,
            "slot_id": slot_id
        }
    }), 201


if __name__ == '__main__':
    app.run(debug=True)
