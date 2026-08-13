"""Normalization must be explicit, stable, and accent-preserving."""

from __future__ import annotations

import pytest
from app.services.answer_evaluators import normalize_text


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Hola", "hola"),
        ("  Buenos días  ", "buenos días"),
        ("¿Cómo estás?", "cómo estás"),
        ("¡Hola!", "hola"),
        ("I'm fine", "i'm fine"),
        ("Está\nbien", "está bien"),
        ("   ", ""),
        ("de nada.", "de nada"),
        ("El, niño.", "el niño"),
    ],
)
def test_normalize_text(raw: str, expected: str) -> None:
    assert normalize_text(raw) == expected


def test_normalize_preserves_accents() -> None:
    # Accents are meaningful in Spanish and must not be stripped.
    assert normalize_text("estación") != normalize_text("estacion")


def test_normalize_maps_curly_apostrophes() -> None:
    assert normalize_text("You\u2019re welcome") == normalize_text("you're welcome")
