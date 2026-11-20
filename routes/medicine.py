from pathlib import Path
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for
from mysql.connector import Error as MySQLError
from PIL import Image, UnidentifiedImageError
from werkzeug.utils import secure_filename

from database import repository
from database.matching import rank_candidates
from ocr.medicine_ocr import extract_candidate_names, extract_text
from routes.security import login_required

medicine_bp = Blueprint("medicine", __name__)


@medicine_bp.route("/scanner")
def scanner():
    return render_template("scanner.html")


@medicine_bp.route("/search")
def search():
    query = request.args.get("q", "").strip()
    matches = []
    unavailable = False
    if query:
        try:
            candidates = repository.find_medicine_by_name(query)
            if not candidates:
                candidates = rank_candidates(query, repository.list_medicines(), limit=25)
                candidates = [item["medicine"] for item in candidates]
            matches = rank_candidates(query, candidates, limit=25)
            if session.get("user_id"):
                repository.save_search(session["user_id"], None, query[:5000])
        except MySQLError:
            current_app.logger.exception("Database unavailable during medicine search")
            unavailable = True
    return render_template("search.html", query=query, matches=matches, unavailable=unavailable)


@medicine_bp.route("/identify", methods=["POST"])
def identify():
    upload = request.files.get("image")
    if not upload or not upload.filename:
        flash("Choose an image to scan.", "danger")
        return redirect(url_for("medicine.scanner"))
    original_name = secure_filename(upload.filename)
    extension = Path(original_name).suffix.lower().lstrip(".")
    if extension not in current_app.config["ALLOWED_EXTENSIONS"]:
        flash("Upload a PNG, JPG, JPEG, or WEBP image.", "danger")
        return redirect(url_for("medicine.scanner"))

    image_path = current_app.config["UPLOAD_FOLDER"] / (uuid4().hex + "." + extension)
    try:
        upload.save(image_path)
        try:
            with Image.open(image_path) as image:
                if image.format not in {"PNG", "JPEG", "WEBP"}:
                    raise ValueError("The uploaded file content is not a supported image.")
                if image.width * image.height > 20_000_000:
                    raise ValueError("The image dimensions are too large. Use an image under 20 megapixels.")
                image.verify()
        except (UnidentifiedImageError, OSError) as exc:
            raise ValueError("The uploaded file is not a readable image.") from exc

        ocr_result = extract_text(image_path)
    except ValueError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("medicine.scanner"))
    except Exception:
        current_app.logger.exception("OCR processing failed")
        flash("The image could not be processed. Try a clearer, well-lit image.", "danger")
        return redirect(url_for("medicine.scanner"))
    finally:
        image_path.unlink(missing_ok=True)

    names = extract_candidate_names(ocr_result["text"])
    try:
        medicine_ids = set()
        medicines = []
        for candidate in names[:5]:
            for result in rank_candidates(candidate, repository.find_medicine_by_name(candidate), limit=8):
                medicine = result["medicine"]
                if medicine["medicine_id"] not in medicine_ids:
                    medicine_ids.add(medicine["medicine_id"])
                    medicines.append(medicine)
    except MySQLError:
        current_app.logger.exception("Database unavailable during image identification")
        return render_template(
            "result.html", ocr=ocr_result, matches=[], candidates=names,
            database_unavailable=True,
        ), 503

    best_by_id = {}
    for candidate in names:
        for result in rank_candidates(candidate, medicines, limit=8):
            medicine_id = result["medicine"]["medicine_id"]
            if medicine_id not in best_by_id or result["match_score"] > best_by_id[medicine_id]["match_score"]:
                best_by_id[medicine_id] = result
    matches = sorted(best_by_id.values(), key=lambda item: -item["match_score"])[:8]
    if session.get("user_id"):
        try:
            repository.save_search(session["user_id"], None, ocr_result["text"][:5000])
        except MySQLError:
            current_app.logger.exception("Could not save search history")
    return render_template(
        "result.html", ocr=ocr_result, matches=matches, candidates=names,
        database_unavailable=False,
    )


@medicine_bp.route("/medicine/<int:medicine_id>")
def medicine_details(medicine_id):
    try:
        medicine = repository.get_medicine(medicine_id)
    except MySQLError:
        current_app.logger.exception("Database unavailable while loading medicine details")
        flash("Medicine information is temporarily unavailable.", "danger")
        return render_template("medicine_details.html", medicine=None), 503
    if not medicine:
        return render_template("medicine_details.html", medicine=None), 404
    return render_template("medicine_details.html", medicine=medicine)


@medicine_bp.route("/history")
@login_required
def history():
    return redirect(url_for("auth.dashboard"))

