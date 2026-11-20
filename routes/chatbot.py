from flask import Blueprint, current_app, flash, jsonify, render_template, request, session
from mysql.connector import Error as MySQLError

from chatbot.chatbot import generate_response
from database import repository


chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/chat")
def chat():
    medicine = None
    requested_id = request.args.get("medicine_id")
    if requested_id:
        try:
            medicine_id = int(requested_id)
            if medicine_id < 1:
                raise ValueError
            medicine = repository.get_medicine(medicine_id)
        except ValueError:
            flash("That medicine context is invalid.", "warning")
        except MySQLError:
            current_app.logger.exception("Database unavailable while loading chatbot context")
            flash("Medicine context could not be loaded from the database.", "warning")
        if medicine:
            session["medicine_context_id"] = medicine["medicine_id"]
            return render_template("chat.html", medicine=medicine)
        session.pop("medicine_context_id", None)
    elif session.get("medicine_context_id"):
        try:
            medicine = repository.get_medicine(session["medicine_context_id"])
        except MySQLError:
            current_app.logger.exception("Database unavailable while loading chatbot context")
            session.pop("medicine_context_id", None)
    return render_template("chat.html", medicine=medicine)


@chatbot_bp.route("/chat", methods=["POST"])
def send_message():
    payload = request.get_json(silent=True) or request.form
    question = str(payload.get("message", "")).strip()
    if not question or len(question) > 1000:
        return jsonify(error="Enter a question of 1–1000 characters."), 400
    raw_medicine_id = payload.get("medicine_id") or session.get("medicine_context_id")
    try:
        medicine_id = int(raw_medicine_id) if raw_medicine_id else None
        if medicine_id is not None and medicine_id < 1:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify(error="Select a valid medicine context."), 400
    try:
        response = generate_response(question, medicine_id=medicine_id)
        if session.get("user_id"):
            repository.save_chat(
                session["user_id"], medicine_id, question, response
            )
    except MySQLError:
        current_app.logger.exception("Database unavailable during chatbot retrieval")
        return jsonify(error="The medicine database is unavailable right now."), 503
    return jsonify(response=response)

