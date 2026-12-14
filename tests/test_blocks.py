"""Blockcodes für zwei Symbole: Handrechnung in Brüchen, Gegenprobe mit einem zweiten Huffman-Verfahren (zwei Warteschlangen), gesicherte und nicht gesicherte Eigenschaften."""

from fractions import Fraction
from math import comb

import pytest

import huf_blocks as B
import huf_codes as K
import huf_constants as C


def two_queue_length(probs):
    """Mittlere Länge des Huffman-Codes nach dem Zwei-Warteschlangen-Verfahren (anderer Rechenweg als der Heap): Summe der Gewichte aller inneren Knoten."""
    first = sorted(probs)
    second, total = [], 0.0
    i = 0

    def pop():
        nonlocal i
        if i < len(first) and (not second or first[i] <= second[0]):
            i += 1
            return first[i - 1]
        return second.pop(0)

    for _ in range(len(probs) - 1):
        a, b = pop(), pop()
        second.append(a + b)
        total += a + b
    return total


def test_hand_example_k1_and_k2_for_q_one_quarter():
    """k = 1: L = 1. k = 2: Blöcke 9/16, 3/16, 3/16, 1/16 -> Längen 1, 2, 3, 3 -> L_2 = (9 + 6 + 9 + 3) / 16 = 27/16."""
    q = Fraction(1, 4)
    assert B.block_probs(q, 2) == [Fraction(9, 16), Fraction(3, 16), Fraction(3, 16), Fraction(1, 16)]
    assert B.block_length(q, 1) == 1
    assert B.block_length(q, 2) == Fraction(27, 16)
    assert B.block_redundancy(q, 2) == pytest.approx(27 / 32 - K.binary_entropy(0.25), abs=1e-12)


def test_block_probs_sum_to_one_and_count_binomially():
    q = Fraction(1, 10)
    for k in range(1, 9):
        probs = B.block_probs(q, k)
        assert len(probs) == 2 ** k and sum(probs) == 1
        assert probs.count(B.ipow(q, k)) >= 1
        assert probs.count(B.ipow(1 - q, k)) == 1 or q == Fraction(1, 2)
    assert B.block_probs(q, 3).count(q * q * (1 - q)) == comb(3, 2)


def test_ipow_matches_repeated_multiplication():
    assert B.ipow(Fraction(2, 3), 5) == Fraction(32, 243)
    assert B.ipow(0.5, 0) == 1 and B.ipow(7, 1) == 7
    with pytest.raises(ValueError):
        B.ipow(2, -1)


def test_equal_probabilities_have_zero_redundancy_for_every_k():
    for k in range(1, 8):
        assert B.block_redundancy(Fraction(1, 2), k) == pytest.approx(0.0, abs=1e-12)


@pytest.mark.parametrize("q", [0.0001, 0.01, 0.1, 0.3])
def test_second_huffman_method_gives_the_same_block_length(q):
    for k in range(1, 12):
        assert B.block_length(q, k) == pytest.approx(two_queue_length(B.block_probs(q, k)), abs=1e-9)


@pytest.mark.parametrize("q", list(C.Q_OPTIONS))
def test_guaranteed_properties_R_below_one_over_k_and_R_2k_at_most_R_k(q):
    rows = B.block_table(q, C.K_MAX)
    for r in rows:
        assert r["R"] < r["bound"] - 1e-12 or r["R"] == pytest.approx(0.0, abs=1e-12)
        assert r["R"] >= -1e-12
    for k in range(1, C.K_MAX // 2 + 1):
        assert rows[2 * k - 1]["R"] <= rows[k - 1]["R"] + 1e-12, (q, k)


def test_not_guaranteed_property_R_rises_between_k_and_k_plus_one():
    """Für q = 0,1 steigt R_k beim Übergang k -> k+1 an k = 6, 7, 9, 12, 13 (Messung, k <= 14): R_6 = 0,00116 < R_7 = 0,00535."""
    rows = B.block_table(0.1, 14)
    assert B.rises(rows) == [6, 7, 9, 12, 13]
    assert rows[5]["R"] == pytest.approx(0.00116, abs=5e-6) and rows[6]["R"] == pytest.approx(0.00535, abs=5e-6)


def test_rises_on_hand_set_rows():
    rows = [{"k": 1, "R": 0.5}, {"k": 2, "R": 0.5}, {"k": 3, "R": 0.6}, {"k": 4, "R": 0.1}]
    assert B.rises(rows) == [2]            # nur 0,5 -> 0,6 ist ein Anstieg, Gleichheit nicht


def test_rare_symbol_without_blocks_wastes_almost_one_bit():
    rows = B.block_table(0.0001, 2)
    assert rows[0]["R"] == pytest.approx(1.0 - K.binary_entropy(0.0001), abs=1e-12)
    assert rows[0]["R"] > 0.998 and rows[1]["R"] == pytest.approx(rows[0]["R"] / 2, abs=2e-3)


def test_bad_arguments():
    with pytest.raises(ValueError):
        B.block_probs(0.1, 0)
    with pytest.raises(ValueError):
        B.block_probs(0.0, 2)
    with pytest.raises(ValueError):
        B.block_probs(1.0, 2)
