const chatBox = document.getElementById("chat-box");

function appendMessage(who, text) {
  const div = document.createElement("div");
  div.className = `chat-msg ${who === "You" ? "user" : "bot"}`;
  div.innerHTML = `<div class="who">${who}</div><div class="text"></div>`;
  div.querySelector(".text").textContent = text;
  chatBox.appendChild(div);
  chatBox.scrollTop = chatBox.scrollHeight;
}

document.getElementById("chat-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const msgInput = document.getElementById("chat-message");
  const patientIdInput = document.getElementById("chat-patient-id");
  const message = msgInput.value.trim();
  if (!message) return;

  appendMessage("You", message);
  msgInput.value = "";
  appendMessage("AI Assistant", "Thinking...");

  const res = await fetch("/api/chatbot/symptom-check", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      message,
      patient_id: patientIdInput.value || null,
    }),
  });

  chatBox.removeChild(chatBox.lastChild); // remove "Thinking..."
  const data = await res.json();

  if (!res.ok) {
    appendMessage("AI Assistant", `Error: ${data.error}`);
    return;
  }
  appendMessage("AI Assistant", data.reply);
});
