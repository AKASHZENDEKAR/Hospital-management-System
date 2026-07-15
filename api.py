from flask import Blueprint, request, jsonify
from flask_login import login_required
from extensions import db
from models import Patient, Doctor, Appointment, MedicalRecord

api_bp = Blueprint("api", __name__, url_prefix="/api")

# ---------------------------------------------------------------------
# PATIENTS  (endpoints 1-5)
# ---------------------------------------------------------------------

# 1. GET /api/patients -> list all patients
@api_bp.route("/patients", methods=["GET"])
@login_required
def get_patients():
    patients = Patient.query.all()
    return jsonify([p.to_dict() for p in patients]), 200


# 2. POST /api/patients -> create a patient
@api_bp.route("/patients", methods=["POST"])
@login_required
def create_patient():
    data = request.get_json() or {}
    if not data.get("name"):
        return jsonify({"error": "name is required"}), 400

    patient = Patient(
        name=data.get("name"),
        age=data.get("age"),
        gender=data.get("gender"),
        phone=data.get("phone"),
        address=data.get("address"),
    )
    db.session.add(patient)
    db.session.commit()
    return jsonify(patient.to_dict()), 201


# 3. GET /api/patients/<id> -> single patient
@api_bp.route("/patients/<int:patient_id>", methods=["GET"])
@login_required
def get_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    return jsonify(patient.to_dict()), 200


# 4. PUT /api/patients/<id> -> update a patient
@api_bp.route("/patients/<int:patient_id>", methods=["PUT"])
@login_required
def update_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    data = request.get_json() or {}

    patient.name = data.get("name", patient.name)
    patient.age = data.get("age", patient.age)
    patient.gender = data.get("gender", patient.gender)
    patient.phone = data.get("phone", patient.phone)
    patient.address = data.get("address", patient.address)

    db.session.commit()
    return jsonify(patient.to_dict()), 200


# 5. DELETE /api/patients/<id> -> delete a patient
@api_bp.route("/patients/<int:patient_id>", methods=["DELETE"])
@login_required
def delete_patient(patient_id):
    patient = Patient.query.get_or_404(patient_id)
    db.session.delete(patient)
    db.session.commit()
    return jsonify({"message": "patient deleted"}), 200


# ---------------------------------------------------------------------
# APPOINTMENTS / SCHEDULING  (endpoints 6-9)
# ---------------------------------------------------------------------

# 6. GET /api/appointments -> list all appointments (optionally ?date=YYYY-MM-DD)
@api_bp.route("/appointments", methods=["GET"])
@login_required
def get_appointments():
    date_filter = request.args.get("date")
    query = Appointment.query
    if date_filter:
        query = query.filter_by(appointment_date=date_filter)
    appointments = query.all()
    return jsonify([a.to_dict() for a in appointments]), 200


# 7. POST /api/appointments -> book a new appointment
@api_bp.route("/appointments", methods=["POST"])
@login_required
def create_appointment():
    data = request.get_json() or {}
    required = ["patient_id", "doctor_id", "appointment_date", "appointment_time"]
    if not all(data.get(f) for f in required):
        return jsonify({"error": f"required fields: {required}"}), 400

    # Prevent double-booking the same doctor at the same date/time
    clash = Appointment.query.filter_by(
        doctor_id=data["doctor_id"],
        appointment_date=data["appointment_date"],
        appointment_time=data["appointment_time"],
        status="scheduled",
    ).first()
    if clash:
        return jsonify({"error": "doctor already booked at this date/time"}), 409

    appointment = Appointment(
        patient_id=data["patient_id"],
        doctor_id=data["doctor_id"],
        appointment_date=data["appointment_date"],
        appointment_time=data["appointment_time"],
        reason=data.get("reason", ""),
    )
    db.session.add(appointment)
    db.session.commit()
    return jsonify(appointment.to_dict()), 201


# 8. PUT /api/appointments/<id> -> reschedule / change status
@api_bp.route("/appointments/<int:appointment_id>", methods=["PUT"])
@login_required
def update_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    data = request.get_json() or {}

    appointment.appointment_date = data.get("appointment_date", appointment.appointment_date)
    appointment.appointment_time = data.get("appointment_time", appointment.appointment_time)
    appointment.status = data.get("status", appointment.status)
    appointment.reason = data.get("reason", appointment.reason)

    db.session.commit()
    return jsonify(appointment.to_dict()), 200


# 9. DELETE /api/appointments/<id> -> cancel an appointment
@api_bp.route("/appointments/<int:appointment_id>", methods=["DELETE"])
@login_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    db.session.delete(appointment)
    db.session.commit()
    return jsonify({"message": "appointment cancelled"}), 200


# ---------------------------------------------------------------------
# MEDICAL RECORDS  (endpoint 10)
# ---------------------------------------------------------------------

# 10. POST /api/records -> add a medical record for a patient
@api_bp.route("/records", methods=["POST"])
@login_required
def create_record():
    data = request.get_json() or {}
    if not data.get("patient_id"):
        return jsonify({"error": "patient_id is required"}), 400

    record = MedicalRecord(
        patient_id=data["patient_id"],
        diagnosis=data.get("diagnosis"),
        prescription=data.get("prescription"),
        notes=data.get("notes"),
    )
    db.session.add(record)
    db.session.commit()
    return jsonify(record.to_dict()), 201


# ---------------------------------------------------------------------
# Extra helper endpoints (not counted in the 10, but needed by the UI)
# ---------------------------------------------------------------------

@api_bp.route("/doctors", methods=["GET"])
@login_required
def get_doctors():
    doctors = Doctor.query.all()
    return jsonify([d.to_dict() for d in doctors]), 200


@api_bp.route("/patients/<int:patient_id>/records", methods=["GET"])
@login_required
def get_patient_records(patient_id):
    Patient.query.get_or_404(patient_id)
    records = MedicalRecord.query.filter_by(patient_id=patient_id).all()
    return jsonify([r.to_dict() for r in records]), 200
