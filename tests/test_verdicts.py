"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Zeilen und Ergebnisobjekte, nicht Seeds. So prüft der Test jeden Zweig und jede genannte Zahl direkt."""

import huf_blocks as B
import huf_evaluation as ev


def _code(R, H=2.0, pmax=0.4, name="Zipf s = 1", m=5):
    return ev.CodeResult(name, m, "älteres zuerst", [], [], H, H + R, R, pmax, pmax + 0.0861, 1.0, 4, True)


def _rules(opt, cost, H=None, draws=None):
    d = len(opt)
    return ev.RuleResult("Zipf s = 1", "zufällig" if d > 1 else "absteigend", 15, 35, d, list(opt), list(H or [2.0] * d), {k: list(v) for k, v in cost.items()}, [10] * d)


# --- Experiment 1 ----------------------------------------------------------------------------------------------------------------------------

def test_code_zero_redundancy_is_a_success_called_without_effect():
    kind, text = ev.verdict_code(_code(0.0, H=4.0, pmax=0.0625))
    assert kind == "success" and "Ohne Effekt" in text and "R = 0" in text and "H = 4,0000" in text


def test_code_small_redundancy_below_the_line_names_all_numbers():
    kind, text = ev.verdict_code(_code(0.0521, H=2.0979, pmax=0.40))
    assert kind == "success"
    assert "H = 2,0979 Bit" in text and "L = 2,1500 Bit" in text and "R = L − H = 0,0521 Bit" in text
    assert "p_max + 0,0861 = 0,4861" in text and "p_max = 0,4000" in text and "unter p_max" in text


def test_code_redundancy_of_a_tenth_or_more_is_a_warning_and_over_the_line_is_said_so():
    kind, text = ev.verdict_code(_code(0.1, H=1.0, pmax=0.5))
    assert kind == "warning" and "unter p_max" in text                      # genau 0,1 gehört schon zur Warnung
    assert ev.verdict_code(_code(0.0999, H=1.0, pmax=0.5))[0] == "success"
    kind, text = ev.verdict_code(_code(0.7, H=0.5, pmax=0.5))
    assert kind == "warning" and "über p_max + 0,0861 = 0,5861" in text and "kein bewiesener Satz" in text


def test_sample_verdict_counts_and_names_the_largest_redundancy():
    rows = [ev.SampleRow(3, 500, 0.3, 0.8187, 0, 0), ev.SampleRow(8, 500, 0.2, 0.5, 0, 0)]
    kind, text = ev.verdict_sample(rows)
    assert kind == "success"
    assert "1.000 gezogenen Verteilungen" in text and "R ≥ 1 in 0" in text and "größtes R = 0,8187 (m = 3)" in text and "keine Suche nach den engsten Fällen" in text
    rows[1] = ev.SampleRow(8, 500, 0.2, 1.1, 2, 1)
    kind, text = ev.verdict_sample(rows)
    assert kind == "warning" and "R ≥ 1 in 2" in text and "in 1;" in text and "(m = 8)" in text


# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

def test_blocks_without_effect_for_equal_probabilities():
    kind, text = ev.verdict_blocks(0.5, 3, ev.block_experiment(0.5, 6))
    assert kind == "success" and "Ohne Effekt" in text and "R_k = 0 für jedes k" in text


def test_blocks_hand_set_rows_with_a_rise_and_the_doubling_claim():
    rows = [{"k": k, "words": 2 ** k, "L_block": 0.0, "L_per": 0.0, "R": r, "bound": 1.0 / k} for k, r in enumerate([0.4, 0.2, 0.1, 0.12, 0.05, 0.02], 1)]
    kind, text = ev.verdict_blocks(0.2, 3, rows)
    assert kind == "info"
    assert "k = 3: R₃ = 0,10000" in text and "1/k = 0,33333" in text and "8 Codewörter" in text
    assert "R₄ = 0,12000 (Anstieg gegen R₃)" in text and "R₆ = 0,02000 ≤ R₃" in text
    assert "(k = 1..6): 3." in text                                              # Anstieg nur beim Übergang 3 -> 4
    kind, text = ev.verdict_blocks(0.2, 6, rows)
    assert "Abfall" not in text and "R₁₂" not in text and "(k = 1..6): 3." in text
    _kind, text = ev.verdict_blocks(0.2, 2, rows)
    assert "R₃ = 0,10000 (Abfall gegen R₂)" in text and "R₄ = 0,12000 ≤ R₂" in text


def test_blocks_k_one_mentions_the_doubling_pair_once_and_big_redundancy_warns():
    rows = B.block_table(0.0001, 4)
    kind, text = ev.verdict_blocks(0.0001, 1, rows)
    assert kind == "warning" and "R₁ = 0,99853" in text and "R₂ ≤ R₁" in text and "R₂ = " in text


def test_blocks_no_rises_says_none():
    rows = [{"k": k, "words": 2 ** k, "L_block": 0.0, "L_per": 0.0, "R": r, "bound": 1.0 / k} for k, r in enumerate([0.3, 0.2, 0.1], 1)]
    assert "(k = 1..3): keine." in ev.verdict_blocks(0.2, 1, rows)[1]


# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

def test_rules_all_zero_is_without_effect():
    res = _rules([3.0], {"voll": [3.0], "gewicht": [3.0], "gierig": [3.0]})
    kind, text = ev.verdict_rules(res)
    assert kind == "success" and "Ohne Effekt" in text and "3,000 Knoten" in text and "1 Ziehung" in text


def test_rules_single_draw_names_every_overhead_and_the_best_rule():
    res = _rules([2.0], {"voll": [2.5], "gewicht": [2.2], "gierig": [3.0]})        # +25 %, +10 %, +50 %
    kind, text = ev.verdict_rules(res)
    assert kind == "info"
    assert "voll +25,0 %" in text and "gewicht +10,0 %" in text and "gierig +50,0 %" in text and "„gewicht“" in text.split("Beste der drei Regeln in dieser Zelle: ")[1]
    assert "1 Ziehung" in text and "Ziehungen" not in text and "gilt nur für diese Verteilung" in text


def test_rules_warns_from_one_hundred_percent_overhead():
    assert ev.verdict_rules(_rules([1.0], {"voll": [1.99], "gewicht": [1.1], "gierig": [1.2]}))[0] == "info"
    assert ev.verdict_rules(_rules([1.0], {"voll": [2.0], "gewicht": [1.1], "gierig": [1.2]}))[0] == "warning"


def test_rules_many_draws_difference_to_second_and_share():
    opt = [2.0, 2.0, 2.0, 2.0]
    res = _rules(opt, {"voll": [3.0] * 4, "gewicht": [2.2, 2.2, 2.4, 2.6], "gierig": [2.1, 2.3, 2.2, 2.2]})
    kind, text = ev.verdict_rules(res)
    assert "4 Ziehungen" in text and "Beste der drei Regeln in dieser Zelle: „gierig“" in text
    assert "gierig“ ist billiger als „gewicht“ in 75,0 % der Ziehungen" in text        # 3 von 4 Ziehungen
    assert "vor „gewicht“ um 5,0 ± " in text or "nicht zu unterscheiden" in text


def test_rules_indistinguishable_best_rules_are_said_so():
    opt = [2.0] * 4
    res = _rules(opt, {"voll": [3.0] * 4, "gewicht": [2.2, 2.4, 2.2, 2.4], "gierig": [2.4, 2.2, 2.4, 2.2]})
    assert "nicht zu unterscheiden" in ev.verdict_rules(res)[1]


def test_validate_rules_finds_a_rule_below_the_optimum_and_a_violated_bound():
    ok = _rules([2.0], {"voll": [2.0], "gewicht": [2.1], "gierig": [2.5]}, H=[2.0])
    assert ev.validate_rules(ok) == []
    below = _rules([2.0], {"voll": [1.9], "gewicht": [2.1], "gierig": [2.5]}, H=[2.0])
    assert len(ev.validate_rules(below)) == 1 and "voll" in ev.validate_rules(below)[0]
    bound = _rules([1.0], {"voll": [1.0], "gewicht": [1.0], "gierig": [1.0]}, H=[3.0])      # H/log2 3 = 1,89 > 1
    assert "Untergrenze" in ev.validate_rules(bound)[0] or "max(1" in ev.validate_rules(bound)[0]


# --- Experiment 4 ----------------------------------------------------------------------------------------------------------------------------

def _entropy_case(opt, h):
    return _rules([opt], {"voll": [opt], "gewicht": [opt], "gierig": [opt]}, H=[h])


def test_entropy_optimum_under_h():
    kind, text = ev.verdict_entropy(_entropy_case(1.95, 2.1087))
    assert kind == "info" and "Optimum 1,95 Knoten" in text and "H = 2,11 Bit" in text and "H/log₂3 = 1,33" in text
    assert "unter H" in text and "keine Untergrenze" in text and "1 von 1 Ziehungen" in text and "nicht am Lehrbuch geprüft" in text


def test_entropy_optimum_over_h_only_because_h_is_below_one_bit():
    kind, text = ev.verdict_entropy(_entropy_case(1.15, 0.569))
    assert kind == "info" and "nur weil H unter 1 Bit liegt" in text and "Untergrenze max(1; H/log₂3) = 1,00" in text


def test_entropy_optimum_over_h_with_h_above_one_bit_is_a_warning():
    kind, text = ev.verdict_entropy(_entropy_case(1.4, 1.3568))
    assert kind == "warning" and "obwohl H nicht unter 1 Bit liegt" in text


def test_entropy_mixed_draws_and_a_violated_bound_is_an_error():
    res = _rules([1.0, 3.0], {"voll": [1.0, 3.0], "gewicht": [1.0, 3.0], "gierig": [1.0, 3.0]}, H=[0.5, 4.0])
    kind, text = ev.verdict_entropy(res)
    assert kind == "info" and "in 1 von 2 Ziehungen unter H und in 1 darüber" in text and "Mittel über 2 Ziehungen" in text
    kind, text = ev.verdict_entropy(_entropy_case(1.0, 3.0))
    assert kind == "error" and "verletzt" in text and "1 von 1" in text


# --- Experiment 5 ----------------------------------------------------------------------------------------------------------------------------

def test_dp_verdict_names_factor_and_bound_and_flags_a_violated_bound():
    r = ev.DpResult("Zipf s = 1", "absteigend", 255, 1.0, 73552, 2796160, 96901, False)
    kind, text = ev.verdict_dp(r)
    assert kind == "info" and "73.552 Kandidatenwurzeln gegen 2.796.160" in text and "Faktor 38" in text and "96.901" in text and "Zeit wurde nicht gemessen" in text
    small = ev.DpResult("Zipf s = 1", "absteigend", 15, 1.0, 224, 680, 400, True)
    assert "Faktor 3,0" in ev.verdict_dp(small)[1]
    bad = ev.DpResult("Zipf s = 1", "absteigend", 15, 1.0, 401, 680, 400, True)
    assert ev.verdict_dp(bad)[0] == "error"


# --- Formatierung ----------------------------------------------------------------------------------------------------------------------------

def test_formatting_helpers():
    assert ev.de(0.5, 2) == "0,50" and ev.de(-0.0001, 2) == "0,00" and ev.de(-1.5, 1) == "-1,5"
    assert ev.de_int(1201475) == "1.201.475"
    assert ev.pct(0.1916) == "+19,2 %" and ev.pct(-0.05) == "-5,0 %" and ev.pct(0.00001) == "0,0 %" and ev.pct(0.1, signed=False) == "10,0 %"
    assert ev.sub(14) == "₁₄" and ev.plural(1, "Ziehung", "Ziehungen") == "1 Ziehung" and ev.plural(0, "Ziehung", "Ziehungen") == "0 Ziehungen"
    mu, se = ev.mean_se([1.0, 3.0])
    assert mu == 2.0 and se == 1.0                                                  # s = sqrt(2), se = s / sqrt(2)
    assert ev.mean_se([5.0]) == (5.0, 0.0)
    assert ev.median([3, 1, 2]) == 2 and ev.median([1, 2, 3, 10]) == 2.5
