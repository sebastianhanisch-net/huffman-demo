"""Suchbäume: Handrechnung, Gleitkomma-Reihenfolge, Kandidatenwurzeln (Schranke, Zählformel) und die drei einfachen Regeln an Mini-Instanzen.
Einheiten: besuchte Knoten (Kosten), Kandidatenwurzeln (Aufwand)."""

from fractions import Fraction

import pytest

import huf_bst as T
import huf_constants as C
import huf_scenario as S
from conftest import fractions


def test_hand_example_optimum_and_rules(hand_bst):
    """(1; 1; 1; 3; 6; 8) / 20: Optimum 39/20 = 1,95, „voll“ 51/20 = 2,55, „gewicht“ 40/20 = 2, „gierig“ 43/20 = 2,15 (Kette 6, 5, 4, dann Schlüssel 2 mit 1 und 3)."""
    opt, root, steps = T.knuth_dp(hand_bst)
    assert opt == Fraction(39, 20)
    assert T.rule_cost(hand_bst, "voll") == Fraction(51, 20)
    assert T.rule_cost(hand_bst, "gewicht") == Fraction(2)
    assert T.rule_cost(hand_bst, "gierig") == Fraction(43, 20)
    assert len({opt, Fraction(51, 20), Fraction(2), Fraction(43, 20)}) == 4      # vier verschiedene Kosten: jede Regel hat ihren eigenen Zweig
    assert steps >= 1


def test_hand_example_optimal_tree_depths(hand_bst):
    """Von Hand: Wurzel Schlüssel 5 (Gewicht 6): 6; Schlüssel 6 (8) Tiefe 2: 16; Schlüssel 4 (3) Tiefe 2: 6; Schlüssel 2 Tiefe 3: 3; Schlüssel 1 und 3 Tiefe 4: 8; Summe 39 (Zähler)."""
    opt, nodes, _ = T.optimal_tree(hand_bst)
    depths = T.tree_depths(nodes, 6)
    assert depths == [4, 3, 4, 2, 1, 2]
    assert sum(w * d for w, d in zip([1, 1, 1, 3, 6, 8], depths)) == 39
    assert T.cost_of_tree(hand_bst, nodes) == opt


def test_single_key_and_two_keys():
    assert T.knuth_dp([Fraction(1)])[0] == 1
    cost, _root, steps = T.knuth_dp([Fraction(1, 4), Fraction(3, 4)])
    assert cost == Fraction(5, 4) and steps == 2            # Wurzel Schlüssel 2: 3/4 * 1 + 1/4 * 2; beide Wurzeln werden geprüft
    assert T.rule_cost([Fraction(1, 4), Fraction(3, 4)], "voll") == Fraction(7, 4)    # Wurzel links der Mitte: Schlüssel 1


def test_empty_input_is_rejected():
    with pytest.raises(ValueError):
        T.knuth_dp([])
    with pytest.raises(ValueError):
        T.rule_cost([Fraction(1)], "zufall")


def test_uniform_weights_with_2_to_k_minus_1_keys_make_every_rule_optimal():
    for n in (1, 3, 7, 15, 31, 63):
        p = [Fraction(1, n)] * n
        opt = T.knuth_dp(p)[0]
        assert all(T.rule_cost(p, r) == opt for r in C.REGELN), n


def test_chain_cost_of_greedy_on_descending_zipf_is_n_over_harmonic_number():
    """„gierig“ auf Zipf(1) absteigend ist eine Kette: Kosten sum i * (1/i) / H_n = n / H_n."""
    for n in (15, 63):
        p = S.zipf_probs(n, 2)
        h_n = sum(1.0 / i for i in range(1, n + 1))
        assert T.rule_cost(p, "gierig") == pytest.approx(n / h_n, rel=1e-9)


def test_step_counts_of_descending_zipf_one():
    """Von der Referenzrechnung des Plans: 224 / 4359 / 73552 Kandidatenwurzeln für n = 15 / 63 / 255 (Zipf s = 1 absteigend)."""
    got = [T.knuth_dp(S.zipf_probs(n, 2))[2] for n in (15, 63, 255)]
    assert got == [224, 4359, 73552]


def test_cubic_count_formula_by_execution_and_knuth_bound():
    for n in range(1, 31):
        p = S.zipf_probs(n, 2)
        cost_c, steps_c = T.cubic_dp(p)
        cost_k, _r, steps_k = T.knuth_dp(p)
        assert steps_c == T.cubic_steps(n) == n * (n + 1) * (n + 2) // 6
        assert cost_c == pytest.approx(cost_k, abs=1e-12)
        assert steps_k <= T.knuth_step_bound(n)
    assert T.knuth_step_bound(15) == sum(30 - length for length in range(2, 16))
    assert T.knuth_step_bound(1) == 0


def test_float_summation_order_is_fixed():
    """Die Reihenfolge `best + (pre[j] - pre[i-1])` mit Summen von links nach rechts ist festgeschrieben: dieselbe Zahl in beiden Rechnungen, keine Abhängigkeit von sum()."""
    p = S.zipf_probs(255, 2)
    pre = T.prefix_sums(p)
    assert pre[0] == 0.0 and pre[-1] == S.plain_sum(p)
    acc = 0.0
    for i, x in enumerate(p):
        acc += x
        assert pre[i + 1] == acc


def test_rules_are_never_below_the_optimum_on_many_fixed_instances():
    for n in (5, 10, 20):
        for s2 in (1, 2, 4):
            for how in ("absteigend", "aufsteigend", "berg", "wechsel"):
                p = S.order_weights(S.zipf_probs(n, s2), how, None)
                opt = T.knuth_dp(p)[0]
                for r in C.REGELN:
                    assert T.rule_cost(p, r) >= opt - 1e-12, (n, s2, how, r)


def test_tree_by_chooser_builds_a_valid_search_tree():
    p = fractions([5, 1, 1, 4, 2, 9, 1])
    for rule in C.REGELN:
        nodes = T.tree_by_chooser(len(p), T.CHOOSERS[rule](p, T.prefix_sums(p)))
        assert sorted(k for k, _d, _p, _s in nodes) == list(range(7))
        depths = {k: d for k, d, _p, _s in nodes}
        for k, d, parent, side in nodes:
            if parent == -1:
                assert d == 1
            else:
                assert depths[parent] == d - 1 and ((k < parent) == (side == "L"))
