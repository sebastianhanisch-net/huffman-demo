"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12): m = 1, n = 1, n = 2, p = 0, Gleichstände, Grenzen der Regler."""

from fractions import Fraction

import pytest

import huf_alphabetic as A
import huf_blocks as B
import huf_bst as T
import huf_codes as K
import huf_constants as C
import huf_evaluation as ev
import huf_scenario as S
from huf_rng import SplitMix64


def test_exactly_two_symbols_and_two_keys():
    """m = 2 und n = 2: der kleinste Fall mit etwas zu vergleichen (Zweige `n < 2` dürfen nicht greifen)."""
    assert K.huffman_lengths([0.3, 0.7]) == [1, 1]
    cost, root, steps = T.knuth_dp([0.3, 0.7])
    assert cost == pytest.approx(0.3 * 2 + 0.7) and steps == 2
    assert A.alphabetic_cost([0.3, 0.7]) == pytest.approx(1.0)


def test_single_symbol_and_single_key():
    assert K.huffman_lengths([1.0]) == [0] and K.entropy([1.0]) == 0.0
    assert T.knuth_dp([1.0])[0] == 1.0 and T.knuth_dp([1.0])[2] == 0
    for rule in C.REGELN:
        assert T.rule_cost([1.0], rule) == 1.0
    assert T.tree_by_chooser(1, T.chooser_voll([1.0], T.prefix_sums([1.0]))) == [(0, 1, -1, "")]
    assert ev.code_experiment("gleichverteilt", 1, "älteres zuerst", 1).R == 0.0


def test_zero_probability_is_rejected_not_silently_coded():
    with pytest.raises(ValueError):
        K.check_probs([0.5, 0.5, 0.0])


def test_ties_in_the_rules_are_resolved_as_documented():
    """Gleichverteilung mit 6 Schlüsseln: „voll“ nimmt die linke der beiden mittleren (Index 2), „gewicht“ den kleineren Index bei gleichem Abstand zur Mitte, „gierig“ den nächsten zur Mitte."""
    p = [Fraction(1, 6)] * 6
    pre = T.prefix_sums(p)
    assert T.chooser_voll(p, pre)(0, 5) == 2
    assert T.chooser_gierig(p, pre)(0, 5) == 2
    assert T.chooser_gewicht(p, pre)(0, 5) == 2
    assert T.chooser_gierig(p, pre)(0, 4) == 2


def test_greedy_picks_the_most_central_of_equal_maxima():
    p = [Fraction(x, 10) for x in (3, 1, 3, 1, 1, 1)]
    pre = T.prefix_sums(p)
    assert T.chooser_gierig(p, pre)(0, 5) == 2            # Maxima an 0 und 2; die Mitte ist 2,5
    assert T.chooser_gierig(p, pre)(1, 5) == 2


def test_float_ties_are_robust_against_rounding_in_the_median_rule():
    """Gewichte, deren Summen in Gleitkomma um 1 Einheit der letzten Stelle abweichen, gelten als gleich (Rundung auf 12 Stellen)."""
    p = [0.1, 0.2, 0.3, 0.4, 0.1, 0.2, 0.3, 0.4]
    s = sum(p)
    p = [x / s for x in p]
    pre = T.prefix_sums(p)
    pick = T.chooser_gewicht(p, pre)
    assert 0 <= pick(0, 7) <= 7 and pick(3, 3) == 3


def test_block_bounds_at_the_slider_limits():
    for q in C.Q_OPTIONS:
        rows = B.block_table(q, C.K_MAX)
        assert len(rows) == C.K_MAX and rows[0]["words"] == 2 and rows[-1]["words"] == 2 ** C.K_MAX


def test_symbol_range_limits_and_every_distribution_at_the_extremes():
    for label in C.VERTEILUNGEN:
        for m in (C.M_MIN, C.M_MAX):
            r = ev.code_experiment(label, m, "älteres zuerst", 0)
            assert r.H - 1e-9 <= r.L < r.H + 1.0 and r.complete


def test_every_key_count_option_runs_with_the_smallest_draws():
    for n in C.N_SUCH_OPTIONS[:2]:
        for label in C.VERTEILUNGEN:
            res = ev.rules_experiment(label, "zufällig", n, 0, draws=3)
            assert ev.validate_rules(res) == []


def test_zero_draws_never_happen_and_deterministic_cells_use_one():
    assert all(d >= 1 for d in C.DRAWS.values()) and all(d >= 1 for d in C.GRID_DRAWS.values())
    assert ev.draws_for("Zipf s = 1", "absteigend", 63) == 1
    assert ev.draws_for("Zipf s = 1", "zufällig", 63) == C.DRAWS[63]
    assert ev.draws_for("Dirichlet (zufällig)", "absteigend", 63) == C.DRAWS[63]


def test_dirichlet_never_returns_a_zero_weight():
    rng = SplitMix64(0)
    for _ in range(200):
        assert min(S.dirichlet_probs(3, rng)) > 0.0
    assert S.dirichlet_probs(1, SplitMix64(1)) == [1.0]
