# server.py
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Real-world dynamic flight database inventory
FLIGHT_INVENTORY = {
    "6E-502": {"id": "6E-502", "airline": "IndiGo", "sector": "BOM → DEL", "from_code": "BOM", "to_code": "DEL", "dep": "10:15 AM", "arr": "12:30 PM", "status": "ON TIME", "gate": "A12", "terminal": "T2 Core", "seat": "14B"},
    "AI-804": {"id": "AI-804", "airline": "Air India", "sector": "BOM → DEL", "dep": "02:30 PM", "arr": "04:45 PM", "status": "ON TIME", "gate": "B02", "terminal": "T2 West", "seat": "09C"}
}

BOOKED_FLIGHTS = []

# Real-world central prioritized grievance datastore
COMPLAINTS_DATA = [
    {"id": "001", "passenger": "Mrunal S.", "category": "Baggage Delay", "priority": "HIGH", "status": "PENDING", "reply": ""},
    {"id": "002", "passenger": "Sakshi W.", "category": "Facility Lounge ATM", "priority": "LOW", "status": "RESOLVED", "reply": "Closed"}
]

@app.route('/')
def gatekeeper_login():
    return render_template('index.html')

@app.route('/passenger')
def passenger_dashboard():
    user_name = request.args.get('name', 'Valued Passenger')
    active_flight = BOOKED_FLIGHTS[-1] if BOOKED_FLIGHTS else None
    passenger_object = {"name": user_name}
    
    return render_template(
        'passenger.html', 
        flights=BOOKED_FLIGHTS, 
        passenger=passenger_object, 
        active_flight=active_flight,
        inventory=FLIGHT_INVENTORY.values()
    )

@app.route('/admin')
def admin_commander_board():
    # Stream both dynamic flights and live complaints to the admin panels
    return render_template('admin.html', inventory=FLIGHT_INVENTORY.values(), complaints=COMPLAINTS_DATA)

# --- REAL-WORLD FLIGHT MANAGEMENT PROVISIONING ROUTE ---
@app.route('/api/add_flight', methods=['POST'])
def add_flight():
    data = request.json
    f_id = data.get('id', '').strip().upper()
    airline = data.get('airline', '').strip()
    from_code = data.get('from_code', '').strip().upper()
    to_code = data.get('to_code', '').strip().upper()
    dep = data.get('dep', '').strip()
    arr = data.get('arr', '').strip()
    gate = data.get('gate', '').strip().upper() or "TBD"
    status = data.get('status', 'ON TIME')

    if not f_id or not airline or not from_code or not to_code:
        return jsonify({"status": "error", "message": "Missing required sector layout lines."}), 400

    FLIGHT_INVENTORY[f_id] = {
        "id": f_id, "airline": airline, "sector": f"{from_code} → {to_code}",
        "from_code": from_code, "to_code": to_code, "dep": dep, "arr": arr,
        "status": status, "gate": gate, "terminal": "Terminal 2", "seat": "12A"
    }
    return jsonify({"status": "success", "message": f"Flight {f_id} officially logged and synchronized."})

# --- REAL-WORLD COMPLAINT RESOLUTION ROUTE ---
@app.route('/api/resolve_complaint', methods=['POST'])
def resolve_complaint():
    data = request.json
    ticket_id = data.get('ticket_id')
    reply_text = data.get('reply', '').strip() or "Resolved by Administration node."
    
    # Locate target ticket in our mutable database collection
    ticket = next((c for f in [COMPLAINTS_DATA] for c in f if c['id'] == ticket_id), None)
    
    if ticket:
        ticket['status'] = "RESOLVED"
        ticket['reply'] = reply_text
        return jsonify({"status": "success", "message": f"Ticket #{ticket_id} state modified to RESOLVED."})
        
    return jsonify({"status": "error", "message": "Grievance ticket reference index not found."}), 404

@app.route('/api/book_flight', methods=['POST'])
def book_flight():
    data = request.json
    flight_id = data.get('flight_id')
    if flight_id in FLIGHT_INVENTORY:
        new_booking = FLIGHT_INVENTORY[flight_id].copy()
        BOOKED_FLIGHTS.append(new_booking)
        return jsonify({"status": "success", "message": f"Flight {flight_id} successfully booked!"})
    return jsonify({"status": "error", "message": "Flight vector choice not found."}), 404

@app.route('/api/cancel_booking', methods=['POST'])
def cancel_booking():
    global BOOKED_FLIGHTS
    data = request.json
    flight_id = data.get('flight_id')
    flight_to_remove = next((f for f in BOOKED_FLIGHTS if f['id'] == flight_id), None)
    if flight_to_remove:
        BOOKED_FLIGHTS = [f for f in BOOKED_FLIGHTS if f['id'] != flight_id]
        return jsonify({"status": "success", "message": f"Flight {flight_id} successfully cancelled."})
    return jsonify({"status": "error", "message": "Booking not found."}), 404

@app.route('/api/chat', methods=['POST'])
def ai_chatbot():
    return jsonify({"reply": "AeroHub Engine Core operating optimally."})

if __name__ == '__main__':
    app.run(debug=True, port=8000)