RULES = [
    {
        "id": "MEM_HIGH_PRESSURE",
        "condition": lambda s: s["membrane_pressure_bar"] > 2.5,
        "severity": "HIGH",
        "title": "Membrane fouling suspected",
        "message": "Membrane filtration pressure is rising above normal range ({value} bar). Possible fouling.",
        "sop": "SOP-MEM-01: Inspect filtration system. Check pre-filter. Perform backwash per SOP-MEM-01. If pressure remains high after 30 min, contact supervisor.",
        "sensor": "membrane_pressure_bar"
    },
    {
        "id": "PH_LOW",
        "condition": lambda s: s["ph"] < 6.0,
        "severity": "MEDIUM",
        "title": "Chemical imbalance - low pH",
        "message": "pH dropped to {value}. Biological treatment may be inhibited.",
        "sop": "SOP-CHEM-02: Verify pH probe calibration. Check dosing pump. Adjust alkaline dosing per SOP-CHEM-02. Retest after 15 min.",
        "sensor": "ph"
    },
    {
        "id": "PUMP_OFF",
        "condition": lambda s: s["pump_status"] != "ON",
        "severity": "CRITICAL",
        "title": "Pump failure detected",
        "message": "Main transfer pump is OFF. Treatment halted. Untreated water may bypass.",
        "sop": "SOP-PUMP-03: Check pump power supply and motor overload. Do NOT restart until fault cleared. Notify maintenance immediately.",
        "sensor": "pump_status"
    }
]

def evaluate(sensors):
    alerts = []
    for rule in RULES:
        if rule["condition"](sensors):
            value = sensors.get(rule["sensor"], "N/A")
            alerts.append({
                "id": rule["id"],
                "severity": rule["severity"],
                "title": rule["title"],
                "message": rule["message"].format(value=value),
                "sop": rule["sop"]
            })
    return alerts
