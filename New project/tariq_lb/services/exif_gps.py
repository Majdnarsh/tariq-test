from fractions import Fraction
from typing import Optional, Tuple

from PIL import ExifTags, Image


def _as_float(value) -> float:
    """Convert Pillow's rational EXIF values to floats."""
    if isinstance(value, Fraction):
        return float(value)
    if hasattr(value, "numerator") and hasattr(value, "denominator"):
        return value.numerator / value.denominator
    return float(value)


def _degrees_to_decimal(values, reference: str) -> float:
    degrees = _as_float(values[0])
    minutes = _as_float(values[1])
    seconds = _as_float(values[2])
    decimal = degrees + minutes / 60 + seconds / 3600
    if reference.upper() in {"S", "W"}:
        decimal *= -1
    return decimal


def extract_gps(image_path: str) -> Optional[Tuple[float, float]]:
    """Return (latitude, longitude) from image EXIF data, when available."""
    try:
        with Image.open(image_path) as image:
            exif = image.getexif()
            if not exif:
                return None

            gps_info = exif.get_ifd(ExifTags.IFD.GPSInfo)
            if not gps_info:
                return None

            latitude_values = gps_info.get(2)
            latitude_ref = gps_info.get(1)
            longitude_values = gps_info.get(4)
            longitude_ref = gps_info.get(3)

            if not all(
                [latitude_values, latitude_ref, longitude_values, longitude_ref]
            ):
                return None

            latitude = _degrees_to_decimal(latitude_values, latitude_ref)
            longitude = _degrees_to_decimal(longitude_values, longitude_ref)

            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                return None
            return latitude, longitude
    except (OSError, TypeError, ValueError, KeyError, ZeroDivisionError):
        return None

