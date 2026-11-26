from flask import Flask, jsonify, render_template, request
import json, os
from rules import evaluate

app = Flask(__name__)
DATA_FILE = "data/sensors.json"
LOG_FILE = "data/maintenance_log.json"

def load_sensors():
    # If the data file doesn't exist yet, create a default one
    if not os.path.exists(DATA_FILE):
        os.makedirs("data", exist_ok=True)
        default_data = {
            "plant": "Karachi Textile ETP - Unit 1",
            "sensors": {
                "ph": 7.0,
                "flow_rate_m3h": 45.2,
                "membrane_pressure_bar": 1.8,
                "pump_status": "ON",
                "turbidity_ntu": 12.4
            }
        }
        with open(DATA_FILE, "w") as f:
            json.dump(default_data, f, indent=2)
            
    with open(DATA_FILE) as f:
        return json.load(f)

def save_sensors(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

@app.route("/")
def dashboard():
    return render_template("dashboard.html")

@app.route("/api/sensors")
def api_sensors():
    data = load_sensors()
    alerts = evaluate(data["sensors"])
    return jsonify({
        "plant": data["plant"],
        "sensors": data["sensors"],
        "alerts": alerts
    })

@app.route("/api/simulate", methods=["POST"])
def simulate():
    data = load_sensors()
    fault = request.json.get("fault")
    if fault == "membrane":
        data["sensors"]["membrane_pressure_bar"] = 3.2
    elif fault == "ph":
        data["sensors"]["ph"] = 5.2
    elif fault == "pump":
        data["sensors"]["pump_status"] = "OFF"
    elif fault == "normal":
        data["sensors"].update({
            "ph": 7.0,
            "flow_rate_m3h": 45.2,
            "membrane_pressure_bar": 1.8,
            "pump_status": "ON",
            "turbidity_ntu": 12.4
        })
    save_sensors(data)
    return jsonify({"ok": True, "sensors": data["sensors"], "alerts": evaluate(data["sensors"])})

@app.route("/api/acknowledge", methods=["POST"])
def acknowledge():
    alert_id = request.json.get("alert_id")
    log = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE) as f:
            log = json.load(f)
    log.append({"alert_id": alert_id, "operator": "Demo Operator"})
    with open(LOG_FILE, "w") as f:
        json.dump(log, f, indent=2)
    return jsonify({"ok": True, "acknowledged": alert_id})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
