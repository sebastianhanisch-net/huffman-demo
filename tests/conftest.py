"""Gemeinsame Fixtures: die Handbeispiele, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b); alle in exakten Brüchen."""

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def fractions(weights):
    """Ganzzahlige Gewichte als Brüche mit Summe 1."""
    total = sum(weights)
    return [Fraction(w, total) for w in weights]


@pytest.fixture
def hand_code():
    """Handbeispiel Huffman: p = (0,40; 0,25; 0,15; 0,12; 0,08)."""
    return fractions([40, 25, 15, 12, 8])


@pytest.fixture
def hand_bst():
    """Handbeispiel Suchbaum: (1; 1; 1; 3; 6; 8) / 20."""
    return fractions([1, 1, 1, 3, 6, 8])
