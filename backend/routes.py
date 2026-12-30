import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from werkzeug.utils import secure_filename
from PIL import Image, UnidentifiedImageError
from utils.helpers import login_required
from backend.body_analysis import analyze_body_image

main_bp = Blueprint("main", __name__)

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in current_app.config["ALLOWED_EXTENSIONS"]

@main_bp.route("/")
def index():
    return render_template("index.html")

@main_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")

@main_bp.route("/tryon", methods=["GET", "POST"])
@login_required
def tryon():
    if request.method == "POST":
        person = request.files.get("person_image")
        garment = request.files.get("garment_image")
        category = request.form.get("category", "").strip()

        if not person or not garment or not person.filename or not garment.filename:
            flash("Please select both your photo and a clothing image.", "error")
            return redirect(url_for("main.tryon"))

        if category not in {"Top", "Pants", "Dress"}:
            flash("Please select a valid clothing category.", "error")
            return redirect(url_for("main.tryon"))

        for file in (person, garment):
            if not allowed_file(file.filename):
                flash("Only JPG, JPEG and PNG images are allowed.", "error")
                return redirect(url_for("main.tryon"))

        upload_dir = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_dir, exist_ok=True)
        saved_paths = []

        try:
            for uploaded in (person, garment):
                safe_name = secure_filename(uploaded.filename)
                ext = safe_name.rsplit(".", 1)[1].lower()
                unique_name = f"{session['user_id']}_{uuid.uuid4().hex}.{ext}"
                destination = os.path.join(upload_dir, unique_name)

                # Verify that the uploaded content is a real image.
                image = Image.open(uploaded.stream)
                image.verify()
                uploaded.stream.seek(0)
                uploaded.save(destination)
                saved_paths.append(destination)
        except (UnidentifiedImageError, OSError):
            for path in saved_paths:
                if os.path.exists(path):
                    os.remove(path)
            flash("One of the selected files is not a valid image.", "error")
            return redirect(url_for("main.tryon"))

        # Phase 4: analyze the uploaded person photo in the existing flow.
        person_filename = os.path.basename(saved_paths[0])
        garment_filename = os.path.basename(saved_paths[1])
        preview_filename = f"pose_{session['user_id']}_{uuid.uuid4().hex}.jpg"
        os.makedirs(current_app.config["RESULT_FOLDER"], exist_ok=True)
        preview_path = os.path.join(current_app.config["RESULT_FOLDER"], preview_filename)

        try:
            body_metrics = analyze_body_image(saved_paths[0], preview_path)
        except (ValueError, RuntimeError, AttributeError) as error:
            for path in saved_paths:
                if os.path.exists(path):
                    os.remove(path)
            flash(str(error), "error")
            return redirect(url_for("main.tryon"))

        return render_template(
            "result.html",
            person_image=person_filename,
            garment_image=garment_filename,
            category=category,
            body_metrics=body_metrics
        )

    return render_template("tryon.html")

@main_bp.app_errorhandler(413)
def file_too_large(error):
    flash("Upload is too large. Please keep the combined upload under 10 MB.", "error")
    return redirect(url_for("main.tryon"))
