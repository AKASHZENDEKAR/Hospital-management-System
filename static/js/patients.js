async function loadPatients() {
  const res = await fetch("/api/patients");
  const patients = await res.json();
  const body = document.getElementById("patients-body");
  body.innerHTML = "";
  patients.forEach(p => {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${p.id}</td><td>${p.name}</td><td>${p.age ?? ""}</td>
      <td>${p.gender ?? ""}</td><td>${p.phone ?? ""}</td><td>${p.address ?? ""}</td>
      <td><button class="btn btn-danger" onclick="deletePatient(${p.id})">Delete</button></td>`;
    body.appendChild(row);
  });
}

async function deletePatient(id) {
  if (!confirm("Delete this patient?")) return;
  await fetch(`/api/patients/${id}`, { method: "DELETE" });
  loadPatients();
}

document.getElementById("patient-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("p-name").value,
    age: document.getElementById("p-age").value || null,
    gender: document.getElementById("p-gender").value,
    phone: document.getElementById("p-phone").value,
    address: document.getElementById("p-address").value,
  };
  await fetch("/api/patients", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  e.target.reset();
  loadPatients();
});

loadPatients();
