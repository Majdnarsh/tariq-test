import json
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class Report(db.Model):
    __tablename__ = "reports"

    id = db.Column(db.Integer, primary_key=True)
    image_path = db.Column(db.String(255), nullable=False)
    damage_type = db.Column(db.String(80), nullable=False)
    confidence = db.Column(db.Float, nullable=False, default=0.0)
    severity_score = db.Column(db.Float, nullable=False, default=0.0)
    severity_level = db.Column(db.String(20), nullable=False)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    location_source = db.Column(db.String(20), nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pending")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Stored as JSON so the MVP can preserve the detector output without
    # introducing a separate detections table.
    bounding_box = db.Column(db.Text, nullable=True)

    def set_bounding_box(self, box):
        self.bounding_box = json.dumps(box) if box else None

    def get_bounding_box(self):
        return json.loads(self.bounding_box) if self.bounding_box else None

    def to_dict(self, image_url=None):
        return {
            "id": self.id,
            "image_url": image_url or self.image_path,
            "damage_type": self.damage_type,
            "confidence": round(self.confidence, 4),
            "severity_score": round(self.severity_score, 2),
            "severity_level": self.severity_level,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "location_source": self.location_source,
            "status": self.status,
            "created_at": self.created_at.isoformat() + "Z",
            "bounding_box": self.get_bounding_box(),
        }

