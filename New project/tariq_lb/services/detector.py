import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

import cv2


logger = logging.getLogger(__name__)


@dataclass
class Detection:
    damage_type: str
    confidence: float
    bounding_box: Optional[List[float]]
    image_size: tuple


class RoadDamageDetector:
    """Small YOLOv8 wrapper for custom road-damage weights."""

    SUPPORTED_CLASSES = {
        "pothole": "pothole",
        "potholes": "pothole",
        "crack": "crack",
        "cracks": "crack",
        "surface damage": "surface damage",
        "surface_damage": "surface damage",
        "surface-damage": "surface damage",
    }

    def __init__(self, model_path: str):
        self.model_path = model_path
        self._model = None
        self._load_attempted = False

    def _load_model(self):
        if self._load_attempted:
            return self._model
        self._load_attempted = True

        if not Path(self.model_path).is_file():
            logger.warning(
                "YOLO weights not found at %s. Uploads will be saved with "
                "'No damage detected' until weights are added.",
                self.model_path,
            )
            return None

        try:
            from ultralytics import YOLO

            self._model = YOLO(self.model_path)
        except Exception:
            logger.exception("Could not load YOLO model from %s", self.model_path)
        return self._model

    def detect(self, image_path: str) -> Detection:
        image = cv2.imread(image_path)
        if image is None:
            raise ValueError("OpenCV could not read the uploaded image.")
        height, width = image.shape[:2]
        empty_result = Detection("No damage detected", 0.0, None, (width, height))

        model = self._load_model()
        if model is None:
            return empty_result

        try:
            results = model.predict(source=image, verbose=False)
        except Exception:
            logger.exception("YOLO inference failed for %s", image_path)
            return empty_result
        best = None

        for result in results:
            names = result.names
            if result.boxes is None:
                continue
            for box in result.boxes:
                class_id = int(box.cls.item())
                raw_name = str(names[class_id]).strip().lower()
                damage_type = self.SUPPORTED_CLASSES.get(raw_name)
                if not damage_type:
                    continue

                confidence = float(box.conf.item())
                coordinates = [round(float(value), 2) for value in box.xyxy[0].tolist()]
                candidate = Detection(
                    damage_type, confidence, coordinates, (width, height)
                )
                if best is None or candidate.confidence > best.confidence:
                    best = candidate

        return best or empty_result
