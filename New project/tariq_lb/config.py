import os
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

# Place custom YOLOv8 road-damage weights at this path, or override it with
# the MODEL_PATH environment variable.
MODEL_PATH = os.environ.get(
    "MODEL_PATH", str(BASE_DIR / "weights" / "road_damage.pt")
)


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{BASE_DIR / 'tariq_lb.db'}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = str(BASE_DIR / "static" / "uploads")
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB
    MODEL_PATH = MODEL_PATH

