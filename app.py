import os
from flask import Flask
from config import Config
from extensions import db, login_manager
from models import User, Doctor


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.join(app.root_path, "instance"), exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    from auth import auth_bp
    from api import api_bp
    from chatbot import chatbot_bp
    from views import views_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)
    app.register_blueprint(chatbot_bp)
    app.register_blueprint(views_bp)

    with app.app_context():
        db.create_all()
        seed_demo_doctors()

    return app


def seed_demo_doctors():
    """Add a few sample doctors on first run so scheduling has something to pick from."""
    if Doctor.query.count() == 0:
        demo_doctors = [
            Doctor(name="Dr. Anita Rao", specialization="General Physician", phone="9999900001"),
            Doctor(name="Dr. Vikram Shah", specialization="Cardiologist", phone="9999900002"),
            Doctor(name="Dr. Meera Iyer", specialization="Pediatrician", phone="9999900003"),
        ]
        db.session.add_all(demo_doctors)
        db.session.commit()


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
