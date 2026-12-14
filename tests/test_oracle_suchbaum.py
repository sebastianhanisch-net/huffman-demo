"""Orakel-Test huffman-demo / optimaler Suchbaum: Aufzählung aller binären Suchbäume (Catalan-Zahl: 1430 für n = 8) mit exakten Brüchen.

Orakel: jede Baumform wird als Tiefenliste erzeugt (unabhängig vom DP), die Kosten sind sum p_i d_i. Das Minimum muss die Knuth-DP-Kosten sein; die drei Regeln müssen genau die Kosten
des Baums haben, den eine langsame Suche (alle Wurzeln prüfen, exakte Gleichstandsregel) baut; und jeder Baum muss die Untergrenze max(1; H/log2 3) einhalten.
Die Zählweise: binäre Suchbäume auf n Schlüsseln in fester Ordnung (132 Bäume für n = 6, 1430 für n = 8). Orakel am Handbeispiel (1; 1; 1; 3; 6; 8)/20 geprüft: Optimum 39/20."""

import math
from fractions import Fraction

import pytest

import huf_bst as T
import huf_codes as K
import huf_constants as C
from huf_rng import SplitMix64


def all_trees(n):
    """Alle binären Suchbäume auf n Schlüsseln als Tiefenlisten (Wurzel = 1)."""
    if n == 0:
        return [()]
    out = []
    for r in range(n):
        for left in all_trees(r):
            for right in all_trees(n - 1 - r):
                out.append(tuple(d + 1 for d in left) + (1,) + tuple(d + 1 for d in right))
    return out


def tree_cost(p, depths):
    return sum(pi * d for pi, d in zip(p, depths))


def scan_root(rule, p, i, j):
    """Langsame Wurzelwahl der Regeln (alle Kandidaten, exakte Brüche, ohne Rundung), ohne Code aus huf_bst."""
    if rule == "voll":
        return (i + j) // 2
    if rule == "gewicht":
        def key(c):
            left, right = sum(p[i:c]), sum(p[c + 1:j + 1])
            return (abs(left - right), abs(2 * c - (i + j)), c)
        return min(range(i, j + 1), key=key)
    top = max(p[i:j + 1])
    return min((c for c in range(i, j + 1) if p[c] == top), key=lambda c: (abs(2 * c - (i + j)), c))


def scan_cost(rule, p):
    def rec(i, j, depth):
        if i > j:
            return 0
        r = scan_root(rule, p, i, j)
        return p[r] * depth + rec(i, r - 1, depth + 1) + rec(r + 1, j, depth + 1)
    return rec(0, len(p) - 1, 1)


def test_tree_counts_are_catalan_numbers():
    assert [len(all_trees(n)) for n in range(0, 9)] == [1, 1, 2, 5, 14, 42, 132, 429, 1430]


def test_the_oracle_on_the_hand_example(hand_bst):
    assert min(tree_cost(hand_bst, t) for t in all_trees(6)) == Fraction(39, 20)


def test_knuth_dp_equals_the_enumerated_optimum():
    rng = SplitMix64(1214)
    for n in range(1, 9):
        trees = all_trees(n)
        for _ in range(10):
            w = [1 + rng.below(12) for _ in range(n)]
            p = [Fraction(x, sum(w)) for x in w]
            assert T.knuth_dp(p)[0] == min(tree_cost(p, t) for t in trees), (n, w)
            assert T.cubic_dp(p)[0] == T.knuth_dp(p)[0]


def test_optimal_tree_returned_by_the_dp_has_the_optimal_cost():
    rng = SplitMix64(31)
    for n in range(1, 10):
        w = [1 + rng.below(9) for _ in range(n)]
        p = [Fraction(x, sum(w)) for x in w]
        cost, nodes, _ = T.optimal_tree(p)
        assert T.cost_of_tree(p, nodes) == cost


def test_rules_equal_the_slow_scan_on_fractions():
    rng = SplitMix64(77)
    for n in (1, 2, 3, 5, 8, 13, 21):
        for _ in range(12):
            w = [1 + rng.below(6) for _ in range(n)]           # kleine Gewichte: viele Gleichstände
            p = [Fraction(x, sum(w)) for x in w]
            for rule in C.REGELN:
                assert T.rule_cost(p, rule) == scan_cost(rule, p), (rule, w)


def test_rules_equal_the_slow_scan_on_ties_of_the_hand_example():
    p = [Fraction(1, 6)] * 6
    for rule in C.REGELN:
        assert T.rule_cost(p, rule) == scan_cost(rule, p)


def test_every_tree_respects_the_lower_bound_max_one_and_H_over_log2_3():
    rng = SplitMix64(8)
    log3 = math.log2(3.0)
    for n in range(1, 9):
        trees = all_trees(n)
        for _ in range(6):
            w = [1 + rng.below(40) for _ in range(n)]
            p = [Fraction(x, sum(w)) for x in w]
            bound = max(1.0, K.entropy(p) / log3)
            assert min(float(tree_cost(p, t)) for t in trees) >= bound - 1e-12, (n, w)


def test_entropy_is_not_a_lower_bound_for_search_trees():
    """Gegenbeispiel von Hand: (0,9; 0,05; 0,05): Optimum 23/20 = 1,15 Knoten liegt über H = 0,569 Bit (H < 1); (1; 1; 1; 3; 6; 8)/20: Optimum 1,95 liegt unter H = 2,109."""
    p = [Fraction(18, 20), Fraction(1, 20), Fraction(1, 20)]
    assert T.knuth_dp(p)[0] == Fraction(23, 20) and K.entropy(p) < 1.0 < float(T.knuth_dp(p)[0])
    q = [Fraction(x, 20) for x in (1, 1, 1, 3, 6, 8)]
    assert float(T.knuth_dp(q)[0]) < K.entropy(q)


def test_hand_examples_with_entropy_above_one_bit_and_optimum_above_h():
    p = [Fraction(1, 10), Fraction(7, 10), Fraction(1, 10), Fraction(1, 10)]
    assert T.knuth_dp(p)[0] == Fraction(7, 5) and K.entropy(p) == pytest.approx(1.3568, abs=5e-5)
    q = [Fraction(1, 20), Fraction(1, 20), Fraction(4, 5), Fraction(1, 20), Fraction(1, 20)]
    assert T.knuth_dp(q)[0] == Fraction(13, 10) and K.entropy(q) == pytest.approx(1.1219, abs=5e-5)
