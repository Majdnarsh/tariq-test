import os
import uuid

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from PIL import Image, UnidentifiedImageError

from config import Config
from models import Report, db
from services.detector import RoadDamageDetector
from services.exif_gps import extract_gps
from services.severity import calculate_severity


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
ALLOWED_STATUSES = {"Pending", "In Progress", "Fixed"}

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
detector = RoadDamageDetector(app.config["MODEL_PATH"])


def _allowed_extension(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def _validate_image(path):
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError):
        return False


def _manual_coordinates():
    try:
        latitude = float(request.form.get("latitude", ""))
        longitude = float(request.form.get("longitude", ""))
    except ValueError:
        return None
    if -90 <= latitude <= 90 and -180 <= longitude <= 180:
        return latitude, longitude
    return None


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/upload")
def upload():
    uploaded_file = request.files.get("image")
    if not uploaded_file or not uploaded_file.filename:
        flash("Please choose a road image.", "error")
        return redirect(url_for("index"))
    if not _allowed_extension(uploaded_file.filename):
        flash("Allowed image formats are JPG, JPEG, PNG, and WebP.", "error")
        return redirect(url_for("index"))

    extension = uploaded_file.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{extension}"
    saved_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
    uploaded_file.save(saved_path)

    if not _validate_image(saved_path):
        os.remove(saved_path)
        flash("The uploaded file is not a valid image.", "error")
        return redirect(url_for("index"))

    gps = extract_gps(saved_path)
    if gps:
        latitude, longitude = gps
        location_source = "EXIF"
    else:
        manual_location = _manual_coordinates()
        if not manual_location:
            os.remove(saved_path)
            flash("This image has no GPS data. Click the map to select a location.", "error")
            return redirect(url_for("index"))
        latitude, longitude = manual_location
        location_source = "Manual"

    try:
        detection = detector.detect(saved_path)
    except (ValueError, OSError):
        os.remove(saved_path)
        flash("The image could not be processed.", "error")
        return redirect(url_for("index"))

    score, level = calculate_severity(
        detection.damage_type,
        detection.confidence,
        detection.bounding_box,
        detection.image_size,
    )
    report = Report(
        image_path=filename,
        damage_type=detection.damage_type,
        confidence=detection.confidence,
        severity_score=score,
        severity_level=level,
        latitude=latitude,
        longitude=longitude,
        location_source=location_source,
        status="Pending",
    )
    report.set_bounding_box(detection.bounding_box)
    db.session.add(report)
    db.session.commit()

    flash("Road report submitted successfully.", "success")
    return redirect(url_for("index"))


@app.get("/reports")
def reports_json():
    reports = Report.query.order_by(Report.created_at.desc()).all()
    return jsonify(
        [
            report.to_dict(
                url_for("static", filename=f"uploads/{report.image_path}")
            )
            for report in reports
        ]
    )


@app.get("/admin")
def admin():
    reports = Report.query.order_by(Report.created_at.desc()).all()
    return render_template("admin.html", reports=reports, statuses=ALLOWED_STATUSES)


@app.post("/admin/report/<int:report_id>/status")
def update_report_status(report_id):
    report = db.get_or_404(Report, report_id)
    new_status = request.form.get("status")
    if new_status not in ALLOWED_STATUSES:
        flash("Invalid report status.", "error")
        return redirect(url_for("admin"))

    report.status = new_status
    db.session.commit()
    flash(f"Report #{report.id} updated.", "success")
    return redirect(url_for("admin"))


@app.errorhandler(413)
def file_too_large(_error):
    flash("Image is too large. Maximum upload size is 10 MB.", "error")
    return redirect(url_for("index"))


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
