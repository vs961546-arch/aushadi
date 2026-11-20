import re
from urllib.parse import urlsplit

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from mysql.connector import Error as MySQLError
from mysql.connector.errors import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from database import repository
from routes.security import login_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Enter your email and password.", "danger")
            return render_template("login.html"), 400
        try:
            user = repository.get_user_by_email(email)
        except MySQLError:
            current_app.logger.exception("Database unavailable during login")
            flash("Sign-in is temporarily unavailable. Check the database configuration.", "danger")
            return render_template("login.html"), 503
        if not user or not check_password_hash(user["password_hash"], password):
            flash("Email or password is incorrect.", "danger")
            return render_template("login.html"), 401
        session.clear()
        session.permanent = True
        session["user_id"] = user["user_id"]
        session["name"] = user["name"]
        session["role"] = user["role"]
        next_path = request.args.get("next", "")
        parsed_next = urlsplit(next_path)
        if (
            parsed_next.path.startswith("/")
            and not parsed_next.path.startswith("//")
            and not parsed_next.scheme
            and not parsed_next.netloc
            and "\\" not in parsed_next.path
        ):
            return redirect(next_path)
        return redirect(url_for("auth.dashboard"))
    return render_template("login.html")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if (
            not name or len(name) > 100 or len(email) > 254
            or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email)
        ):
            flash("Enter a valid name and email address.", "danger")
            return render_template("register.html"), 400
        if len(password) < 10 or len(password) > 1024:
            flash("Use a password between 10 and 1,024 characters.", "danger")
            return render_template("register.html"), 400
        try:
            if repository.get_user_by_email(email):
                flash("An account with that email already exists.", "warning")
                return render_template("register.html"), 409
            repository.create_user(name, email, generate_password_hash(password))
        except IntegrityError:
            flash("An account with that email already exists.", "warning")
            return render_template("register.html"), 409
        except MySQLError:
            current_app.logger.exception("Database unavailable during registration")
            flash("Registration is temporarily unavailable. Check the database configuration.", "danger")
            return render_template("register.html"), 503
        flash("Your account is ready. Please sign in.", "success")
        return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("You have been signed out.", "info")
    return redirect(url_for("index"))


@auth_bp.route("/dashboard")
@login_required
def dashboard():
    try:
        user = repository.get_user_by_id(session["user_id"])
        searches = repository.get_user_search_history(session["user_id"], 20)
        chats = repository.get_user_chat_history(session["user_id"], 20)
    except MySQLError:
        current_app.logger.exception("Database unavailable while loading user dashboard")
        flash("Your dashboard is unavailable until the database is connected.", "danger")
        return render_template("dashboard.html", user=None, searches=[], chats=[]), 503
    return render_template("dashboard.html", user=user, searches=searches, chats=chats)


@auth_bp.route("/feedback", methods=["POST"])
@login_required
def feedback():
    message = request.form.get("message", "").strip()
    try:
        rating = int(request.form.get("rating", ""))
    except ValueError:
        rating = 0
    if not message or len(message) > 2000 or not 1 <= rating <= 5:
        flash("Feedback must be 1–2,000 characters with a 1–5 rating.", "danger")
        return redirect(url_for("index"))
    try:
        repository.create_feedback(session["user_id"], message, rating)
    except MySQLError:
        current_app.logger.exception("Could not save user feedback")
        flash("Feedback could not be saved right now.", "danger")
        return redirect(url_for("index")), 503
    flash("Thank you for your feedback.", "success")
    return redirect(url_for("index"))

