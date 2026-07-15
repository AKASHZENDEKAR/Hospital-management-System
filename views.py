from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import Patient, Doctor, Appointment

views_bp = Blueprint("views", __name__)


@views_bp.route("/")
@login_required
def dashboard():
    stats = {
        "patients": Patient.query.count(),
        "doctors": Doctor.query.count(),
        "appointments": Appointment.query.filter_by(status="scheduled").count(),
    }
    return render_template("dashboard.html", stats=stats, user=current_user)


@views_bp.route("/patients")
@login_required
def patients_page():
    return render_template("patients.html")


@views_bp.route("/appointments")
@login_required
def appointments_page():
    doctors = Doctor.query.all()
    return render_template("appointments.html", doctors=doctors)


@views_bp.route("/chatbot")
@login_required
def chatbot_page():
    return render_template("chatbot.html")
