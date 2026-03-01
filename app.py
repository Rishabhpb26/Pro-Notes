from datetime import datetime
import os

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_login import (
    LoginManager,
    UserMixin,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-this")
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
    "DATABASE_URL", "sqlite:///pronotes.db"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"
login_manager.login_message_category = "error"
MAX_NOTE_CONTENT_LENGTH = 5000


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    notes = db.relationship(
        "Note", backref="owner", lazy=True, cascade="all, delete-orphan"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Note(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False, index=True)


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def seed_admin():
    admin_user = os.environ.get("ADMIN_USERNAME", "admin")
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@pronotes.local")
    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")

    admin = User.query.filter_by(username=admin_user).first()
    if not admin:
        admin = User(
            username=admin_user,
            email=admin_email,
            is_admin=True,
        )
        admin.set_password(admin_password)
        db.session.add(admin)
        db.session.commit()


@app.route("/")
def home():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return render_template("home.html")


@app.route("/signup", methods=["GET", "POST"])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not username or not email or not password:
            flash("All fields are required.", "error")
            return redirect(url_for("signup"))

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return redirect(url_for("signup"))

        if User.query.filter_by(username=username).first():
            flash("Username is already taken.", "error")
            return redirect(url_for("signup"))

        if User.query.filter_by(email=email).first():
            flash("Email is already registered.", "error")
            return redirect(url_for("signup"))

        user = User(username=username, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("Account created. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        identity = request.form.get("identity", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=identity).first()
        if not user:
            user = User.query.filter_by(email=identity.lower()).first()

        if not user or not user.check_password(password):
            flash("Invalid credentials.", "error")
            return redirect(url_for("login"))

        login_user(user)
        flash("Welcome back.", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You are logged out.", "success")
    return redirect(url_for("login"))


@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        old_password = request.form.get("old_password", "")
        new_password = request.form.get("new_password", "")

        user = User.query.filter_by(username=username).first()
        if not user or not user.check_password(old_password):
            flash("Invalid username or old password.", "error")
            return redirect(url_for("reset_password"))

        if len(new_password) < 6:
            flash("New password must be at least 6 characters.", "error")
            return redirect(url_for("reset_password"))

        user.set_password(new_password)
        db.session.commit()
        flash("Password reset successful. Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("reset_password.html")


@app.route("/dashboard")
@login_required
def dashboard():
    query = request.args.get("q", "").strip()
    notes_query = Note.query.filter_by(user_id=current_user.id)
    if query:
        like = f"%{query}%"
        notes_query = notes_query.filter(
            db.or_(Note.title.ilike(like), Note.content.ilike(like))
        )

    notes = notes_query.order_by(Note.created_at.desc()).all()
    return render_template(
        "dashboard.html",
        notes=notes,
        query=query,
        max_note_length=MAX_NOTE_CONTENT_LENGTH,
    )


@app.route("/notes", methods=["POST"])
@login_required
def add_note():
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if not title or not content:
        flash("Title and content are required.", "error")
        return redirect(url_for("dashboard"))
    if len(content) > MAX_NOTE_CONTENT_LENGTH:
        flash(f"Note content cannot exceed {MAX_NOTE_CONTENT_LENGTH} characters.", "error")
        return redirect(url_for("dashboard"))

    note = Note(title=title, content=content, user_id=current_user.id)
    db.session.add(note)
    db.session.commit()
    flash("Note added.", "success")
    return redirect(url_for("dashboard"))


@app.route("/notes/<int:note_id>/delete", methods=["POST"])
@login_required
def delete_note(note_id):
    note = Note.query.filter_by(id=note_id, user_id=current_user.id).first_or_404()
    db.session.delete(note)
    db.session.commit()
    flash("Note deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/account/delete", methods=["POST"])
@login_required
def delete_account():
    if current_user.is_admin:
        flash("Admin account cannot be deleted from this page.", "error")
        return redirect(url_for("dashboard"))

    user_id = current_user.id
    logout_user()
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash("Your account has been deleted.", "success")
    return redirect(url_for("home"))


@app.route("/admin")
@login_required
def admin_panel():
    if not current_user.is_admin:
        flash("Admin access required.", "error")
        return redirect(url_for("dashboard"))

    total_users = User.query.count()
    total_notes = Note.query.count()
    notes_today = Note.query.filter(
        Note.created_at >= datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    ).count()

    top_users = (
        db.session.query(User.username, db.func.count(Note.id).label("note_count"))
        .outerjoin(Note, Note.user_id == User.id)
        .group_by(User.id)
        .order_by(db.desc("note_count"))
        .limit(5)
        .all()
    )

    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    return render_template(
        "admin.html",
        total_users=total_users,
        total_notes=total_notes,
        notes_today=notes_today,
        top_users=top_users,
        recent_users=recent_users,
    )


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_admin()
    app.run(debug=True)
