async function refresh() {
  const res = await fetch("/api/sensors");
  const data = await res.json();
  renderSensors(data.sensors);
  renderAlerts(data.alerts);
  renderWhatsApp(data.alerts);
  document.getElementById("plant-name").textContent = data.plant;
}

function renderSensors(s) {
  const grid = document.getElementById("sensor-grid");
  const items = [
    ["pH", s.ph, (s.ph < 6 || s.ph > 9) ? "danger" : "ok"],
    ["Flow (m³/h)", s.flow_rate_m3h, "ok"],
    ["Membrane Pressure (bar)", s.membrane_pressure_bar, s.membrane_pressure_bar > 2.5 ? "danger" : "ok"],
    ["Pump", s.pump_status, s.pump_status === "ON" ? "ok" : "danger"],
    ["Turbidity (NTU)", s.turbidity_ntu, "ok"]
  ];
  grid.innerHTML = items.map(function(item) {
    return '<div class="sensor-card ' + item[2] + '">' +
      '<div class="label">' + item[0] + '</div>' +
      '<div class="value">' + item[1] + '</div></div>';
  }).join("");
}

function renderAlerts(alerts) {
  const list = document.getElementById("alerts-list");
  const badge = document.getElementById("status-badge");
  const scoreEl = document.getElementById("health-score");

  if (alerts.length === 0) {
    list.innerHTML = "No alerts. Plant operating normally.";
    badge.className = "badge normal";
    badge.textContent = "NORMAL";
    scoreEl.textContent = "100";
    scoreEl.className = "score ok";
    return;
  }

  let score = 100;
  alerts.forEach(function(a) {
    if (a.severity === "CRITICAL") score -= 40;
    else if (a.severity === "HIGH") score -= 25;
    else score -= 10;
  });
  if (score < 0) score = 0;
  scoreEl.textContent = score;
  scoreEl.className = "score " + (score < 50 ? "danger" : "warn");

  let worst = "MEDIUM";
  alerts.forEach(function(a) {
    if (a.severity === "CRITICAL") worst = "CRITICAL";
    else if (a.severity === "HIGH" && worst !== "CRITICAL") worst = "HIGH";
  });
  badge.className = "badge " + worst.toLowerCase();
  badge.textContent = worst;

  list.innerHTML = alerts.map(function(a) {
    return '<div class="alert ' + a.severity.toLowerCase() + '">' +
      '<div class="alert-header"><strong>' + a.severity + '</strong> — ' + a.title + '</div>' +
      '<div class="alert-msg">' + a.message + '</div>' +
      '<div class="sop"><strong>Recommended SOP:</strong> ' + a.sop + '</div>' +
      '<button onclick="acknowledge(\'' + a.id + '\')">✅ Acknowledge</button>' +
      '</div>';
  }).join("");
}

function renderWhatsApp(alerts) {
  const list = document.getElementById("whatsapp-list");
  if (alerts.length === 0) {
    list.innerHTML = "<em>No messages sent.</em>";
    return;
  }
  list.innerHTML = alerts.map(function(a) {
    return '<div class="wa-msg">' +
      '<div class="wa-meta">To: Operator +92-3XX-XXXXXXX · now</div>' +
      '<div>🚨 <strong>' + a.title + '</strong></div>' +
      '<div>' + a.message + '</div>' +
      '<div><em>Action: ' + a.sop.split(".")[0] + '.</em></div>' +
      '</div>';
  }).join("");
}

async function simulate(fault) {
  await fetch("/api/simulate", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({fault: fault})
  });
  refresh();
}

async function acknowledge(id) {
  await fetch("/api/acknowledge", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({alert_id: id})
  });
  alert("Alert acknowledged. Logged to maintenance history.");
}

refresh();
setInterval(refresh, 5000);
