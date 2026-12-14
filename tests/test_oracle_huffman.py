"""Orakel-Test huffman-demo / Huffman-Code: Aufzählung aller Längenvektoren, die die Kraft-Ungleichung erfüllen (anderer Rechenweg als das Verfahren), und die Eigenschaften des Codes.

Orakel: für m <= 6 Symbole mit ganzzahligen Gewichten wird jeder Vektor (l_1, ..., l_m) mit l_i in 1..m-1 und sum 2^-l_i <= 1 ausprobiert (jeder solche Vektor ist die Längenliste eines
Präfixcodes). Das Minimum der ganzzahligen Kosten sum w_i l_i muss die Huffman-Kosten sein. Dazu: Redundanz nach oben und unten, Kraft-Summe, Gleichstandsregeln ändern L nie.
Das Orakel ist an dem Handbeispiel (40; 25; 15; 12; 8) geprüft (Kosten 215 von 100)."""

import itertools
from fractions import Fraction

import pytest

import huf_codes as K
from huf_rng import SplitMix64


def kraft_optimum(w):
    """Kleinste ganzzahlige Kosten sum w_i l_i über alle Längenvektoren mit Kraft-Summe <= 1 (Aufzählung)."""
    m = len(w)
    top = max(1, m - 1)
    best = None
    for lens in itertools.product(range(1, top + 1), repeat=m):
        if sum(1 << (top - li) for li in lens) <= (1 << top):
            cost = sum(wi * li for wi, li in zip(w, lens))
            if best is None or cost < best:
                best = cost
    return best


def test_the_oracle_itself_on_the_hand_example():
    assert kraft_optimum([40, 25, 15, 12, 8]) == 215        # L = 2,15 (von Hand: Längen 1, 2, 3, 4, 4)


def test_huffman_cost_equals_the_enumerated_optimum_on_fixed_instances():
    rng = SplitMix64(20261214)
    for m in range(2, 7):
        for _ in range(8 if m < 6 else 4):
            w = [1 + rng.below(30) for _ in range(m)]
            p = [Fraction(x, sum(w)) for x in w]
            for ties in K.TIES:
                lens = K.huffman_lengths(p, ties)
                assert sum(wi * li for wi, li in zip(w, lens)) == kraft_optimum(w), (w, ties)


def test_equal_weights_and_ties_use_the_same_optimum():
    for m in range(2, 7):
        w = [3] * m
        assert sum(wi * li for wi, li in zip(w, K.huffman_lengths([Fraction(1, m)] * m))) == kraft_optimum(w)


def test_properties_on_many_random_distributions():
    rng = SplitMix64(99)
    for m in (2, 3, 5, 8, 20, 64, 200):
        for _ in range(25):
            w = [1 + rng.below(1000) for _ in range(m)]
            p = [Fraction(x, sum(w)) for x in w]
            lens = K.huffman_lengths(p)
            h = K.entropy(p)
            big_l = float(K.mean_length(p, lens))
            assert h - 1e-12 <= big_l < h + 1.0, (m, w)                               # Entropie als Untergrenze, H + 1 als Obergrenze
            assert K.kraft_sum(lens) == 1                                            # vollständiger Baum
            assert big_l <= float(K.mean_length(p, K.shannon_lengths(p))) + 1e-12      # nie schlechter als Shannon-Längen
            assert K.mean_length(p, K.huffman_lengths(p, "alt")) == K.mean_length(p, K.huffman_lengths(p, "neu"))


def test_redundancy_is_below_one_bit_and_gallager_line_holds_on_this_sample():
    """Die Linie p_max + 0,0861 ist in dieser festen Stichprobe nicht verletzt (keine Suche nach engen Fällen, nur eine Messlinie)."""
    rng = SplitMix64(5)
    for m in (2, 3, 5, 12):
        for _ in range(50):
            w = [1 + rng.below(100000) for _ in range(m)]
            p = [Fraction(x, sum(w)) for x in w]
            r = K.redundancy(p, K.huffman_lengths(p))
            assert 0.0 - 1e-12 <= r < 1.0
            assert r <= float(max(p)) + 0.0861 + 1e-12


@pytest.mark.parametrize("m", [1, 2])
def test_smallest_alphabets(m):
    p = [Fraction(1)] if m == 1 else [Fraction(1, 3), Fraction(2, 3)]
    assert K.huffman_lengths(p) == ([0] if m == 1 else [1, 1])
