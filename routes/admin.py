from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from mysql.connector import Error as MySQLError

from database import repository
from routes.security import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
@admin_required
def dashboard():
    try:
        summary = repository.admin_summary()
        medicines = repository.list_medicines()
        feedback = repository.list_feedback()
    except MySQLError:
        current_app.logger.exception("Database unavailable while loading admin dashboard")
        flash("The admin dashboard is unavailable until the database is connected.", "danger")
        return render_template("admin.html", summary={}, medicines=[], feedback=[]), 503
    return render_template("admin.html", summary=summary, medicines=medicines, feedback=feedback)


_MEDICINE_FIELDS = (
    "brand_name", "generic_name", "composition", "strength", "dosage_form",
    "manufacturer", "price", "uses", "warnings", "precautions", "source_reference",
)


def _medicine_form_values():
    fields = {key: request.form.get(key, "").strip() or None for key in _MEDICINE_FIELDS}
    if not fields["brand_name"]:
        return None
    if fields["price"]:
        try:
            from decimal import Decimal, InvalidOperation
            price = Decimal(fields["price"].replace("₹", "").replace(",", "").strip())
            if price < 0:
                return None
            fields["price"] = str(price)
        except (InvalidOperation, ValueError):
            return None
    limits = {
        "brand_name": 255, "generic_name": 255, "composition": 4000, "strength": 100,
        "dosage_form": 100, "manufacturer": 255, "price": 20, "uses": 4000, "warnings": 4000,
        "precautions": 4000, "source_reference": 1000,
    }
    if any(value and len(value) > limits[key] for key, value in fields.items()):
        return None
    return fields


@admin_bp.route("/medicine/add", methods=["POST"])
@admin_required
def add_medicine():
    fields = _medicine_form_values()
    if fields is None:
        flash("A brand/record name is required and each field must fit its database limit.", "danger")
        return redirect(url_for("admin.dashboard"))
    try:
        repository.create_medicine(fields)
    except MySQLError:
        current_app.logger.exception("Could not add medicine record")
        flash("The medicine record could not be saved.", "danger")
        return redirect(url_for("admin.dashboard")), 503
    flash("Medicine record added. Confirm that clinical fields and their source are verified.", "success")
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/medicine/edit", methods=["POST"])
@admin_required
def edit_medicine():
    fields = _medicine_form_values()
    try:
        medicine_id = int(request.form.get("medicine_id", ""))
    except ValueError:
        medicine_id = 0
    if not fields or medicine_id < 1:
        flash("Select a medicine record and provide its brand/record name.", "danger")
        return redirect(url_for("admin.dashboard"))
    try:
        if not repository.get_medicine(medicine_id):
            flash("That medicine record was not found.", "warning")
        else:
            repository.update_medicine(medicine_id, fields)
            flash("Medicine record updated.", "success")
    except MySQLError:
        current_app.logger.exception("Could not update medicine record")
        flash("The medicine record could not be updated.", "danger")
        return redirect(url_for("admin.dashboard")), 503
    return redirect(url_for("admin.dashboard"))


@admin_bp.route("/medicine/delete", methods=["POST"])
@admin_required
def remove_medicine():
    try:
        medicine_id = int(request.form.get("medicine_id", ""))
        if medicine_id < 1:
            raise ValueError
    except ValueError:
        flash("Select a valid medicine record.", "danger")
        return redirect(url_for("admin.dashboard"))
    try:
        repository.delete_medicine(medicine_id)
    except MySQLError:
        current_app.logger.exception("Could not delete medicine record")
        flash("The medicine record could not be deleted.", "danger")
        return redirect(url_for("admin.dashboard")), 503
    flash("Medicine record deleted.", "success")
    return redirect(url_for("admin.dashboard"))



