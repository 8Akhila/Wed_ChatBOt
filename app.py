from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import pathlib

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:5000", "http://127.0.0.1:5000"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Session-Token"]
    }
})

# Constants
DATA_JSON_PATH = pathlib.Path(__file__).parent / "data_for_chatbot.json"

def load_json_data():
    try:
        with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[⚠] Error loading data_for_chatbot.json: {e}")
        return {}

def get_vendor_by_id(vendor_id):
    data = load_json_data()
    vendor_id = vendor_id.strip().upper()
    for v in data.get("vendors", []):
        if v.get("_id", "").upper() == vendor_id:
            return v
    return None

def get_vendor_related(vendor_id, key):
    data = load_json_data()
    vendor_id = vendor_id.strip().upper()
    return [item for item in data.get(key, []) if item.get("vendor_id", "").upper() == vendor_id]

@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        question = data.get("question", "").strip()
        session_id = data.get("session_id", "default")

        if not question:
            return jsonify({"error": "Question is required"}), 400

        # Direct vendor ID queries
        if question.upper().startswith("VND"):
            vendor_id = question.upper()
            vendor = get_vendor_by_id(vendor_id)
            if not vendor:
                return jsonify({"answer": f"⚠️ No vendor found with ID '{vendor_id}'. Please check again."})

            services = get_vendor_related(vendor_id, "services")
            bookings = get_vendor_related(vendor_id, "bookings")
            accepted = get_vendor_related(vendor_id, "accepted")
            calendar = get_vendor_related(vendor_id, "calendar")

            if services:
                service_details = "\n".join([
                    f"🔹 {s.get('name', 'Unknown Service')} — 💰 {s.get('price', 'N/A')}"
                    for s in services
                ])
            else:
                service_details = "No services found for this vendor."

            vendor_reply = f"""
🎉 Hello there, lovely couple! 🤵👰 I'm thrilled to help you with your wedding planning query!

Here are the details for **{vendor.get('name', 'Unknown Vendor')}**:

📍 **Contact Person:** {vendor.get('name', 'N/A')}
📧 **Email:** {vendor.get('email', 'N/A')}

📸 **Services & Prices:**
{service_details}

📅 **Bookings:** {len(bookings)} | ✅ **Accepted Orders:** {len(accepted)} | 📆 **Calendar Entries:** {len(calendar)}

Would you like me to show more details about their bookings or calendar? 😊
"""
            return jsonify({"answer": vendor_reply, "session_id": session_id})

        # Simple response for non-vendor queries
        return jsonify({
            "answer": "👋 Hello! I'm running in basic mode right now. I can help you with vendor information - just send me a vendor ID starting with 'VND'!",
            "session_id": session_id
        })

    except Exception as e:
        print(f"[⚠] Chat error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route("/api/vendor/<vendor_id>", methods=["GET"])
def vendor_full(vendor_id):
    vendor = get_vendor_by_id(vendor_id)
    if not vendor:
        return jsonify({"error": f"No vendor found with ID '{vendor_id}'"}), 404

    result = {
        "vendor": vendor,
        "services": get_vendor_related(vendor_id, "services"),
        "bookings": get_vendor_related(vendor_id, "bookings"),
        "accepted": get_vendor_related(vendor_id, "accepted"),
        "calendar": get_vendor_related(vendor_id, "calendar")
    }
    return jsonify(result)

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "ok",
        "mode": "basic"
    })

if __name__ == "__main__":
    print("🚀 Starting Wedding Vendor Chatbot API (Basic Mode)...")
    
    # Configure server with hot reload disabled
    app.config['DEBUG'] = False
    app.config['TEMPLATES_AUTO_RELOAD'] = False
    
    # Start server
    print("📡 Server URLs:")
    print("- Local: http://localhost:5000")
    print("- Network: http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, use_reloader=False)