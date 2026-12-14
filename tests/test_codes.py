"""Huffman-Code: Handrechnung (exakte Brüche), Zulässigkeitsprüfer (Kraft-Summe) und Gleichstandsregeln. Einheit: Bit je Symbol."""

import math
from fractions import Fraction

import pytest

import huf_codes as K
from conftest import fractions


def test_hand_example_lengths_L_H_R(hand_code):
    """Von Hand: 0,08 + 0,12 = 0,20; 0,15 + 0,20 = 0,35; 0,25 + 0,35 = 0,60; 0,40 + 0,60 = 1. Längen (1, 2, 3, 4, 4), L = 0,40 + 0,50 + 0,45 + 0,48 + 0,32 = 2,15."""
    lens = K.huffman_lengths(hand_code)
    assert lens == [1, 2, 3, 4, 4]
    assert K.mean_length(hand_code, lens) == Fraction(43, 20)
    h = -sum(float(x) * math.log2(float(x)) for x in hand_code)
    assert K.entropy(hand_code) == pytest.approx(h, abs=1e-12)
    assert K.entropy(hand_code) == pytest.approx(2.0979, abs=5e-5)
    assert K.redundancy(hand_code, lens) == pytest.approx(0.0521, abs=5e-5)


def test_shannon_lengths_never_beat_huffman(hand_code):
    """Shannon-Längen ceil(-log2 p): 2, 2, 3, 4, 4 (0,40 gibt 1,32 -> 2); L = 0,80 + 0,50 + 0,45 + 0,48 + 0,32 = 2,55 > 2,15."""
    lens = K.shannon_lengths(hand_code)
    assert lens == [2, 2, 3, 4, 4]
    assert K.mean_length(hand_code, lens) == Fraction(51, 20)
    assert K.kraft_sum(lens) <= 1


def test_ties_older_first_and_newer_first_on_the_hand_example():
    """p = (0,4; 0,2; 0,2; 0,1; 0,1): beide Regeln L = 2,2, aber verschiedene Formen: (2,2,2,3,3) gegen (1,2,3,4,4)."""
    p = fractions([4, 2, 2, 1, 1])
    alt, neu = K.huffman_lengths(p, "alt"), K.huffman_lengths(p, "neu")
    assert alt == [2, 2, 2, 3, 3] and neu == [1, 2, 3, 4, 4]
    assert K.mean_length(p, alt) == K.mean_length(p, neu) == Fraction(11, 5)
    assert K.length_variance(p, alt) < K.length_variance(p, neu)
    assert max(alt) < max(neu)


def test_unknown_tie_rule_is_rejected(hand_code):
    with pytest.raises(ValueError):
        K.merge_steps(hand_code, "egal")


def test_kraft_sum_of_a_complete_tree_is_one_and_incomplete_is_below(hand_code):
    assert K.kraft_sum(K.huffman_lengths(hand_code)) == 1
    assert K.kraft_sum([1, 2, 3]) == Fraction(7, 8)      # 1/2 + 1/4 + 1/8
    assert K.kraft_sum([1]) == Fraction(1, 2)


def test_code_tree_matches_the_lengths(hand_code):
    tree = K.code_tree(hand_code)
    assert tree["lens"] == K.huffman_lengths(hand_code)
    assert tree["weight"][tree["root"]] == 1
    assert len(tree["children"]) == len(hand_code) - 1


def test_single_symbol_has_length_zero_and_no_merge():
    assert K.huffman_lengths([Fraction(1)]) == [0]
    assert K.merge_steps([Fraction(1)]) == []


def test_two_symbols_get_one_bit_each():
    p = fractions([1, 9999])
    assert K.huffman_lengths(p) == [1, 1]
    assert K.mean_length(p, [1, 1]) == 1
    assert K.redundancy(p, [1, 1]) == pytest.approx(1.0 - K.binary_entropy(1 / 10000), abs=1e-12)


def test_powers_of_two_have_zero_redundancy():
    p = [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 8)]
    assert K.huffman_lengths(p) == [1, 2, 3, 3]
    assert K.redundancy(p, K.huffman_lengths(p)) == pytest.approx(0.0, abs=1e-12)


def test_check_probs_rejects_zero_negative_empty_and_wrong_sum():
    with pytest.raises(ValueError):
        K.check_probs([])
    with pytest.raises(ValueError):
        K.check_probs([0.5, 0.5, 0.0])
    with pytest.raises(ValueError):
        K.check_probs([1.5, -0.5])
    with pytest.raises(ValueError):
        K.check_probs([0.5, 0.4])
    with pytest.raises(ValueError):
        K.check_probs([Fraction(1, 2), Fraction(1, 3)])
    K.check_probs([0.25] * 4)


def test_binary_entropy_hand_values():
    assert K.binary_entropy(0.5) == pytest.approx(1.0, abs=1e-15)
    assert K.binary_entropy(0.25) == pytest.approx(0.25 * 2 + 0.75 * math.log2(4 / 3), abs=1e-12)


def test_length_variance_hand_value(hand_code):
    """sum p l^2 = 0,40 + 1,00 + 1,35 + 1,92 + 1,28 = 5,95; minus L^2 = 4,6225 gibt 1,3275."""
    assert K.length_variance(hand_code, [1, 2, 3, 4, 4]) == pytest.approx(1.3275, abs=1e-12)
