"""Photo label scoring is tested against answers worked by hand.

The 2022 pipeline left no saved example of this step, so these cases are written from
the rule itself, not copied from a recorded run.
"""

from __future__ import annotations

import pytest

from propertybot.core.photos import base_label, score_photo_labels, sentiment


def test_base_label_drops_the_quality_word() -> None:
    assert base_label("-cabinets-old") == "cabinets"
    assert base_label("-floor-nice") == "floor"
    assert base_label("-light-fixture-new") == "light-fixture"
    assert base_label("-light-walls") == "walls"


def test_sentiment_signs_the_confidence() -> None:
    assert sentiment("cabinets-old", 80.0) == -80.0
    assert sentiment("cabinets-destroyed", 55.5) == -55.5
    assert sentiment("floor-nice", 90.0) == 90.0
    assert sentiment("window", 70.0) == 0.0


def test_scores_add_up_across_the_photos_of_a_room() -> None:
    """Scenario: Scores add up across the photos of a room."""
    photos = [
        {
            "room": "kitchen",
            "labels": [
                {"Name": "kitchen-cabinets-old", "Confidence": 80},
                {"Name": "kitchen-floor-nice", "Confidence": 90},
            ],
        },
        {"room": "kitchen", "labels": [{"Name": "kitchen-cabinets-ugly", "Confidence": 60}]},
        {"room": "bathroom", "labels": [{"Name": "bathroom-sink-new", "Confidence": 75.5}]},
        {"room": None, "labels": [{"Name": "exterior-roof-old", "Confidence": 99}]},
    ]
    assert score_photo_labels(photos) == {
        "kitchen": {"cabinets": -140.0, "floor": 90.0},
        "bathroom": {"sink": 75.5},
    }


def test_no_photos_gives_no_rooms_and_a_bad_label_is_rejected() -> None:
    assert score_photo_labels([]) == {}
    with pytest.raises(ValueError, match="Confidence"):
        score_photo_labels([{"room": "kitchen", "labels": [{"Name": "kitchen-floor-nice"}]}])
