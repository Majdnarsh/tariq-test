from typing import Optional, Sequence, Tuple


DAMAGE_WEIGHTS = {
    "pothole": 25,
    "crack": 15,
    "surface damage": 20,
}


def calculate_severity(
    damage_type: str,
    confidence: float,
    bounding_box: Optional[Sequence[float]] = None,
    image_size: Optional[Tuple[int, int]] = None,
):
    """Calculate a transparent 0-100 score for the strongest detection."""
    normalized_type = damage_type.lower()
    if normalized_type == "no damage detected":
        return 0.0, "Low"

    type_score = DAMAGE_WEIGHTS.get(normalized_type, 10)
    confidence_score = max(0.0, min(float(confidence), 1.0)) * 45

    area_score = 0.0
    if bounding_box and image_size:
        x1, y1, x2, y2 = bounding_box
        image_width, image_height = image_size
        image_area = max(image_width * image_height, 1)
        box_area = max(x2 - x1, 0) * max(y2 - y1, 0)
        # A box covering 25% of the photo receives the full area component.
        area_ratio = min(box_area / image_area, 0.25) / 0.25
        area_score = area_ratio * 30

    score = round(min(type_score + confidence_score + area_score, 100), 2)
    if score < 30:
        level = "Low"
    elif score <= 70:
        level = "Medium"
    else:
        level = "High"
    return score, level
