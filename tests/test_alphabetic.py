"""Optimaler alphabetischer Baum (kubisches DP):Handrechnung und Aufzählung aller Binärbäume mit fester Blattreihenfolge. Einheit: Bit je Symbol."""

from fractions import Fraction

import pytest

import huf_codes as K
from huf_alphabetic import alphabetic_cost
from huf_rng import SplitMix64


def all_alphabetic_depths(n):
    """Alle Binärbäume mit n Blättern in fester Reihenfolge, als Tiefenlisten (Aufzählung, unabhängig vom DP): Teilung nach s Blättern links."""
    if n == 1:
        return [(0,)]
    out = []
    for s in range(1, n):
        for left in all_alphabetic_depths(s):
            for right in all_alphabetic_depths(n - s):
                out.append(tuple(d + 1 for d in left) + tuple(d + 1 for d in right))
    return out


def test_hand_example_one_three_three_one():
    """(1; 3; 3; 1)/8 von Hand. Alphabetisch: ((1 3)(3 1)) gibt allen Blättern Tiefe 2, Kosten 16/8 = 2 (jeder andere Baum ist länger).
    Huffman: 1 + 1 = 2, dann 2 + 3 = 5, dann 5 + 3: Längen 3, 2, 1, 3, Kosten (3 + 6 + 3 + 3)/8 = 15/8."""
    p = [Fraction(1, 8), Fraction(3, 8), Fraction(3, 8), Fraction(1, 8)]
    assert alphabetic_cost(p) == 2
    assert K.mean_length(p, K.huffman_lengths(p)) == Fraction(15, 8)
    assert K.huffman_lengths(p) == [3, 2, 1, 3]


def test_two_leaves_and_one_leaf():
    assert alphabetic_cost([Fraction(1)]) == 0
    assert alphabetic_cost([Fraction(1, 3), Fraction(2, 3)]) == 1
    with pytest.raises(ValueError):
        alphabetic_cost([])


def test_matches_enumeration_of_all_trees_up_to_eight_leaves():
    rng = SplitMix64(4242)
    for n in range(1, 9):
        trees = all_alphabetic_depths(n)
        for _ in range(8):
            w = [1 + rng.below(9) for _ in range(n)]
            p = [Fraction(x, sum(w)) for x in w]
            best = min(sum(pi * d for pi, d in zip(p, t)) for t in trees)
            assert alphabetic_cost(p) == best, (n, w)


def test_never_below_huffman_and_at_most_one_bit_above_entropy_plus_one():
    rng = SplitMix64(7)
    for n in (5, 9, 16):
        for _ in range(10):
            w = [1 + rng.below(20) for _ in range(n)]
            p = [Fraction(x, sum(w)) for x in w]
            huff = K.mean_length(p, K.huffman_lengths(p))
            alph = alphabetic_cost(p)
            assert alph >= huff
            assert float(alph) < K.entropy(p) + 2.0          # Gilbert-Moore: höchstens H + 2 (nur als grobe Sicherung, nicht als Aussage der Demo)
