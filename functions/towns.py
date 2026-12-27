"""Shared town normalization and local coordinate fallback; no network calls."""

import json
import math
import re
import unicodedata
from decimal import Decimal
from pathlib import Path

CYRILLIC_TO_LATIN = {
    "а": "a",
    "б": "b",
    "в": "v",
    "г": "g",
    "д": "d",
    "ђ": "dj",
    "е": "e",
    "ж": "z",
    "з": "z",
    "и": "i",
    "ј": "j",
    "к": "k",
    "л": "l",
    "љ": "lj",
    "м": "m",
    "н": "n",
    "њ": "nj",
    "о": "o",
    "п": "p",
    "р": "r",
    "с": "s",
    "т": "t",
    "ћ": "c",
    "у": "u",
    "ф": "f",
    "х": "h",
    "ц": "c",
    "ч": "c",
    "џ": "dz",
    "ш": "s",
    "đ": "dj",
}
NOISE_WORDS = ("urban municipality", "municipality", "gradska opstina")
EARTH_RADIUS_KM = 6371.0088
MAX_TOWN_DISTANCE_KM = 15
_REFERENCE = json.loads(
    Path(__file__).with_name("town_reference.json").read_text(encoding="utf-8")
)
_CENTRES = tuple(_REFERENCE["cities"])
_ALIASES = _REFERENCE["aliases"]
_LABELS = {centre["key"]: centre["name"] for centre in _CENTRES}
_MISSING_TEXT = {"n/a", "na", "unknown", "nepoznato", "none", "null", "-", "?"}


def normalize_town(text):
    if not isinstance(text, str) or not 0 < len(text.strip()) <= 100:
        return ""
    text = "".join(
        CYRILLIC_TO_LATIN.get(c, c) for c in text.strip().casefold()
    )
    text = "".join(
        c
        for c in unicodedata.normalize("NFKD", text)
        if not unicodedata.combining(c)
    )
    for phrase in NOISE_WORDS:
        text = re.sub(r"\b" + re.escape(phrase) + r"\b", " ", text)
    key = " ".join(text.split())
    if key in _MISSING_TEXT or not any(c.isalpha() for c in key):
        return ""
    # Bare Palilula is deliberately absent from the aliases: two cities use it.
    return _ALIASES.get(key, key)


def reference_centres():
    return _CENTRES


def valid_coordinates(latitude, longitude):
    for value in (latitude, longitude):
        if isinstance(value, bool) or not isinstance(
            value, (int, float, Decimal)
        ):
            return False
        if not math.isfinite(value):
            return False
    return -90 <= latitude <= 90 and -180 <= longitude <= 180


def _distance_km(latitude, longitude, centre):
    first = math.radians(float(latitude))
    second = math.radians(centre["latitude"])
    delta_lat = second - first
    delta_lon = math.radians(centre["longitude"] - float(longitude))
    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(first) * math.cos(second) * math.sin(delta_lon / 2) ** 2
    )
    return EARTH_RADIUS_KM * 2 * math.asin(math.sqrt(min(1, max(0, a))))


def nearest_town(
    latitude, longitude, *, centres=None, max_distance_km=MAX_TOWN_DISTANCE_KM
):
    if not valid_coordinates(latitude, longitude):
        return None
    candidates = _CENTRES if centres is None else centres
    if not candidates:
        return None
    distance, centre = min(
        ((_distance_km(latitude, longitude, c), c) for c in candidates),
        key=lambda pair: (pair[0], pair[1]["geonameId"]),
    )
    if distance > max_distance_km:
        return None
    return {
        "town": centre["key"],
        "townLabel": centre["name"],
        "townDistanceKm": distance,
    }


def resolve_town(text, latitude=None, longitude=None):
    key = normalize_town(text)
    if key and key != "palilula":
        return {
            "town": key,
            "townLabel": _LABELS.get(key, " ".join(text.split())),
            "townSource": "text",
            "townDistanceKm": None,
        }
    # Ambiguous text is resolved only between its two possible parent cities.
    candidates = (
        tuple(c for c in _CENTRES if c["key"] in {"beograd", "nis"})
        if key == "palilula"
        else None
    )
    result = nearest_town(latitude, longitude, centres=candidates)
    if result is not None:
        return {**result, "townSource": "coordinates"}
    return {
        "town": None,
        "townLabel": None,
        "townSource": "unknown",
        "townDistanceKm": None,
    }


def town_from_address(address):
    if not isinstance(address, dict):
        return ""
    return (
        resolve_town(
            address.get("Town"),
            address.get("Latitude"),
            address.get("Longitude"),
        )["town"]
        or ""
    )
