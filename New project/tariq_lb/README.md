# Tariq.lb MVP

Tariq.lb is a small full-stack road-condition reporting application for Lebanon. A user uploads a road image, the app runs a custom YOLOv8 detector, calculates a simple severity score, reads EXIF GPS data when available, and otherwise uses a location selected on the Leaflet map.

## MVP features

- Validated local image uploads (JPG, PNG, and WebP; 10 MB maximum)
- YOLOv8 detection for `pothole`, `crack`, and `surface damage`
- Low, Medium, or High severity scoring based on damage type, confidence, and bounding-box area
- Automatic EXIF GPS extraction with manual Leaflet map fallback
- SQLite storage through Flask-SQLAlchemy
- Live, color-coded report markers and report popups
- Basic admin dashboard with Pending, In Progress, and Fixed statuses

## Project structure

```text
tariq_lb/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── models/
│   ├── __init__.py
│   └── report.py
├── services/
│   ├── __init__.py
│   ├── detector.py
│   ├── severity.py
│   └── exif_gps.py
├── static/
│   ├── css/style.css
│   ├── js/map.js
│   └── uploads/
├── templates/
│   ├── index.html
│   └── admin.html
└── weights/
    └── road_damage.pt       # Add this file
```

The SQLite database (`tariq_lb.db`) is created automatically on the first run.

## Model setup

This project needs **custom YOLOv8 weights trained for road damage**. The normal COCO-pretrained YOLO model does not include pothole or crack classes.

`MODEL_PATH` is defined in `config.py` and defaults to:

```text
tariq_lb/weights/road_damage.pt
```

Put the pretrained `.pt` weights at that path. The model's class names should use one or more of these labels:

- `pothole` or `potholes`
- `crack` or `cracks`
- `surface damage`, `surface_damage`, or `surface-damage`

You may instead point to weights elsewhere by setting the environment variable:

```powershell
$env:MODEL_PATH = "C:\path\to\road_damage.pt"
```

If no weights file is present, the application still runs and accepts reports, but detection returns `No damage detected` with zero confidence. This fallback makes local UI and location testing possible before the model is added.

## Local setup

Python 3.10 or newer is required.

From this `tariq_lb` directory, create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the Flask application:

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) for the report map and [http://127.0.0.1:5000/admin](http://127.0.0.1:5000/admin) for the admin dashboard.

## How report submission works

1. The image is checked by both its extension and actual image contents.
2. EXIF GPS data is read when it exists.
3. If EXIF GPS is missing, the latitude and longitude selected on the map are used.
4. YOLO selects the highest-confidence supported road-damage detection.
5. A 0-100 severity score is calculated:
   - Low: less than 30
   - Medium: 30 through 70
   - High: greater than 70
6. The report is saved with a default status of `Pending` and displayed on the map.

## MVP notes

- Uploaded images and the SQLite database are local files.
- The admin dashboard intentionally has no authentication in this MVP. Do not expose it publicly without adding authentication and production configuration.
- Flask's development server is intended for local development only.
