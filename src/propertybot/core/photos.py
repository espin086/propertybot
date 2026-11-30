"""Turn photo labels into a score for each feature of each room.

A port of the aggregation step of the 2022 pipeline. A custom image model tagged every
listing photo with labels such as ``kitchen-cabinets-old`` and a confidence. This step
strips the room and the quality word from each label and adds the confidence when the
quality word is good (nice, neutral, new) or subtracts it when it is bad (old, ugly,
destroyed). A negative score means the feature looks worn across the photos of that room.
"""

from __future__ import annotations

from typing import Any

QUALITY_WORDS = ("neutral", "ugly", "new", "nice", "old", "dark", "destroyed")
NEGATIVE = ("old", "ugly", "destroyed")
POSITIVE = ("nice", "neutral", "new")


def base_label(label: str) -> str:
    """Return the feature a label describes, without its quality word."""
    for word in QUALITY_WORDS:
        label = label.replace(word, "")
    if "light-fix" not in label:
        label = label.replace("light", "")
    return label.replace("--", "").strip("-")


def sentiment(label: str, confidence: float) -> float:
    """Return the confidence signed by the label's quality word; zero when it has none."""
    if any(word in label for word in NEGATIVE):
        return -confidence
    if any(word in label for word in POSITIVE):
        return confidence
    return 0.0


def score_photo_labels(photos: list[dict[str, Any]]) -> dict[str, dict[str, float]]:
    """Return ``{room: {feature: score}}`` summed over a listing's photos.

    Each photo is ``{"room": str or None, "labels": [{"Name": str, "Confidence": number}]}``.
    Photos with no room are skipped. Raises ``ValueError`` when a label is malformed.
    """
    rooms: dict[str, dict[str, float]] = {}
    for photo in photos:
        room = photo.get("room")
        if not room:
            continue
        scores = rooms.setdefault(str(room), {})
        for label in photo.get("labels", ()):
            try:
                name = str(label["Name"]).replace(str(room), "")
                confidence = float(label["Confidence"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"each label needs a Name and a numeric Confidence: {exc}"
                ) from exc
            feature = base_label(name)
            scores[feature] = scores.get(feature, 0.0) + sentiment(name, confidence)
    return rooms
