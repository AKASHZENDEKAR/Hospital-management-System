from flask import Blueprint, request, jsonify, current_app
from flask_login import login_required
from openai import OpenAI
from extensions import db
from models import ChatLog

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/api/chatbot")

SYSTEM_PROMPT = (
    "You are a cautious medical triage assistant inside a hospital management system. "
    "A patient will describe symptoms. Respond with: "
    "1) a short, plain-language summary of possible general causes (not a diagnosis), "
    "2) a suggested urgency level (Self-care / See a doctor soon / Seek emergency care now), "
    "3) which type of doctor/specialist to consider booking. "
    "Always include a clear disclaimer that this is not a medical diagnosis and that a "
    "licensed doctor must confirm any real diagnosis. If symptoms sound like a medical "
    "emergency (e.g. chest pain, difficulty breathing, stroke signs, severe bleeding), "
    "tell the user to seek emergency care immediately."
)


def get_openai_client():
    api_key = current_app.config.get("OPENAI_API_KEY")
    if not api_key or api_key.strip() in ("", "sk-paste-your-key-here"):
        return None
    return OpenAI(api_key=api_key)


# POST /api/chatbot/symptom-check
@chatbot_bp.route("/symptom-check", methods=["POST"])
@login_required
def symptom_check():
    data = request.get_json() or {}
    message = data.get("message", "").strip()
    patient_id = data.get("patient_id")

    if not message:
        return jsonify({"error": "message is required"}), 400

    client = get_openai_client()
    if client is None:
        return jsonify({
            "error": "OPENAI_API_KEY is not set. Add it to your .env file and restart the app."
        }), 500

    try:
        response = client.chat.completions.create(
            model=current_app.config.get("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": message},
            ],
            temperature=0.4,
            max_tokens=400,
        )
        ai_text = response.choices[0].message.content

    except Exception as exc:  # noqa: BLE001 - surface any OpenAI error to the UI
        return jsonify({"error": f"OpenAI request failed: {exc}"}), 502

    log = ChatLog(patient_id=patient_id, user_message=message, ai_response=ai_text)
    db.session.add(log)
    db.session.commit()

    return jsonify({"reply": ai_text}), 200
