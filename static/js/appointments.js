async function loadAppointments() {
  const res = await fetch("/api/appointments");
  const appts = await res.json();
  const body = document.getElementById("appts-body");
  body.innerHTML = "";
  appts.forEach(a => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${a.id}</td><td>${a.patient_name ?? a.patient_id}</td>
      <td>${a.doctor_name ?? a.doctor_id}</td><td>${a.appointment_date}</td>
      <td>${a.appointment_time}</td><td>${a.status}</td>
      <td><button class="btn btn-danger" onclick="cancelAppt(${a.id})">Cancel</button></td>`;
    body.appendChild(row);
  });
}

async function cancelAppt(id) {
  if (!confirm("Cancel this appointment?")) return;
  await fetch(`/api/appointments/${id}`, { method: "DELETE" });
  loadAppointments();
}

document.getElementById("appt-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    patient_id: document.getElementById("a-patient-id").value,
    doctor_id: document.getElementById("a-doctor-id").value,
    appointment_date: document.getElementById("a-date").value,
    appointment_time: document.getElementById("a-time").value,
    reason: document.getElementById("a-reason").value,
  };
  const res = await fetch("/api/appointments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    alert(err.error || "Could not book appointment");
    return;
  }
  e.target.reset();
  loadAppointments();
});

loadAppointments();
