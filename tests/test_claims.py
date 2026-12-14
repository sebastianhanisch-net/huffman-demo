"""Jede Zahl der README nachgerechnet (DEMO-PLAYBOOK §4): über dieselben Auswertungsfunktionen wie die App, mit dem Standard-Zufalls-Seed 35.

Aufbau: `check(wortlaut, gerechnet)` verlangt, dass der Wortlaut gleich der frisch gerechneten, formatierten Zahl ist UND wörtlich in der README steht.
Der letzte Test verlangt umgekehrt, dass jede Dezimalzahl im Abschnitt „Befunde“ der README als Wortlaut in dieser Datei vorkommt (keine ungeprüfte Zahl).
Wanduhrzeiten werden nirgends genannt; die eingefrorenen Tabellen werden mit demselben Erzeuger neu berechnet."""

import re
from math import comb
from pathlib import Path

import pytest

import huf_blocks as B
import huf_codes as K
import huf_constants as C
import huf_evaluation as ev
import huf_tables as TB
from huf_evaluation import de, de_int, pct

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SEED = C.DEFAULT_SEED


def check(wortlaut: str, gerechnet: str):
    assert wortlaut == gerechnet, f"gerechnet {gerechnet!r}, README-Wortlaut {wortlaut!r}"
    assert wortlaut in README, f"{wortlaut!r} steht nicht in der README"


def _code(label, m, tie="älteres zuerst"):
    return ev.code_experiment(label, m, tie, SEED)


# --- Experiment 1 ----------------------------------------------------------------------------------------------------------------------------

def test_redundancy_of_the_standard_and_the_steep_case():
    r = _code("Zipf s = 1", 1024)
    check("H = 7,5106, L = 7,5370, R = 0,0263, p_max = 0,1332", f"H = {de(r.H, 4)}, L = {de(r.L, 4)}, R = {de(r.R, 4)}, p_max = {de(r.pmax, 4)}")
    r = _code("Zipf s = 3", 1024)
    check("H = 0,9789, L = 1,3345, R = 0,3557, p_max = 0,8319", f"H = {de(r.H, 4)}, L = {de(r.L, 4)}, R = {de(r.R, 4)}, p_max = {de(r.pmax, 4)}")
    r = _code("gleichverteilt", 16)
    assert abs(r.R) < 1e-12 and r.H == 4.0
    assert "gleichverteilt, m = 16: R = 0" in README


def test_tie_rules_on_the_hand_example_and_on_zipf():
    from fractions import Fraction
    p = [Fraction(x, 10) for x in (4, 2, 2, 1, 1)]
    alt, neu = K.huffman_lengths(p, "alt"), K.huffman_lengths(p, "neu")
    check("beide Regeln L = 2,2; Längen (2, 2, 2, 3, 3) gegen (1, 2, 3, 4, 4); Varianz 0,16 gegen 1,36",
          f"beide Regeln L = {de(float(K.mean_length(p, alt)), 1)}; Längen {tuple(alt)} gegen {tuple(neu)}; Varianz {de(K.length_variance(p, alt), 2)} gegen {de(K.length_variance(p, neu), 2)}")
    assert K.mean_length(p, alt) == K.mean_length(p, neu)
    a, b = _code("Zipf s = 1", 1024, "älteres zuerst"), _code("Zipf s = 1", 1024, "neueres zuerst")
    assert a.lens == b.lens                                           # Zwischenbefund der README: bei Zipf-Gewichten gibt es keine Gleichstände


@pytest.mark.parametrize("seed", [35, 0, 1, 2, 3, 4])
def test_dirichlet_sample_has_no_violation_for_every_seed(seed):
    rows = ev.dirichlet_sample(seed)
    assert sum(r.draws for r in rows) == 2000 and [r.m for r in rows] == [3, 8, 32, 128]
    assert sum(r.over_one for r in rows) == 0 and sum(r.over_line for r in rows) == 0
    if seed == 35:
        worst = max(rows, key=lambda r: r.max_R)
        check("größtes R = 0,8187 (m = 3)", f"größtes R = {de(worst.max_R, 4)} (m = {worst.m})")


def test_readme_sample_sentence_matches():
    assert "R ≥ 1 in 0, R über p_max + 0,0861 in 0" in README
    assert "Zufalls-Seeds 0 bis 4: ebenfalls 0 und 0" in README


# --- Experiment 2 ----------------------------------------------------------------------------------------------------------------------------

def test_block_numbers():
    rows = B.block_table(0.1, 14)
    check("R₆ = 0,00116, R₇ = 0,00535", f"R₆ = {de(rows[5]['R'], 5)}, R₇ = {de(rows[6]['R'], 5)}")
    check("Anstiege beim Übergang k → k + 1 für k = 6, 7, 9, 12, 13 (k + 1 ≤ 14)",
          "Anstiege beim Übergang k → k + 1 für k = " + ", ".join(str(x) for x in B.rises(rows)) + " (k + 1 ≤ 14)")
    rare = B.block_table(0.0001, 2)
    check("R₁ = 0,99853, R₂ = 0,49868", f"R₁ = {de(rare[0]['R'], 5)}, R₂ = {de(rare[1]['R'], 5)}")


def test_guaranteed_block_properties_for_all_eight_q():
    assert len(C.Q_OPTIONS) == 8 and "R_k < 1/k für alle k ≤ 14 und R_2k ≤ R_k für alle k ≤ 7 (2k ≤ 14), jeweils für alle acht q der Auswahl" in README
    for q in C.Q_OPTIONS:
        rows = B.block_table(q, 14)
        for r in rows:
            assert r["R"] < r["bound"] and r["R"] > -1e-12
        for k in range(1, 8):
            assert rows[2 * k - 1]["R"] <= rows[k - 1]["R"] + 1e-12


# --- Experiment 3 ----------------------------------------------------------------------------------------------------------------------------

def _cell(label, how, n):
    res = ev.rules_experiment(label, how, n, SEED)
    return res, ev.rule_summary(res)


def _trio(summ, se=False):
    parts = []
    for r in C.REGELN:
        parts.append(f"{r} {pct(summ[r]['mean'])}" + (f" (± {de(100 * summ[r]['se'], 1)})" if se else ""))
    return ", ".join(parts)


def test_rules_zipf_one_random_n63():
    res, s = _cell("Zipf s = 1", "zufällig", 63)
    assert res.draws == 200
    check("(Mehraufwand gegen das Optimum, das im Mittel 3,656 Knoten kostet)", f"(Mehraufwand gegen das Optimum, das im Mittel {de(sum(res.opt) / res.draws, 3)} Knoten kostet)")
    check("voll +38,5 % (± 0,6), gewicht +16,2 % (± 0,5), gierig +10,6 % (± 0,4)", _trio(s, se=True))
    g = s["gierig_vor_gewicht"]
    check("gierig billiger als gewicht in 70,5 % der Ziehungen, Abstand 5,6 ± 0,7 Prozentpunkte",
          f"gierig billiger als gewicht in {de(100 * g['share'], 1)} % der Ziehungen, Abstand {de(100 * g['diff'], 1)} ± {de(100 * g['se'], 1)} Prozentpunkte")


def test_rules_zipf_one_descending_n255():
    res, s = _cell("Zipf s = 1", "absteigend", 255)
    assert res.draws == 1
    check("voll +30,8 %, gewicht +0,5 %, gierig +653,9 %", _trio(s))
    check("(+653,9 % bei n = 255)", f"({pct(s['gierig']['mean'])} bei n = 255)")


def test_rules_zipf_two_random_n255():
    res, s = _cell("Zipf s = 2", "zufällig", 255)
    assert res.draws == 60
    check("voll +282,1 %, gewicht +22,4 %, gierig +1,1 %", _trio(s))
    check("(+22,4 %)", f"({pct(s['gewicht']['mean'])})")


def test_rules_dirichlet_n255():
    res, s = _cell("Dirichlet (zufällig)", "zufällig", 255)
    assert res.draws == 60
    check("voll +16,5 %, gewicht +9,9 %, gierig +24,2 % (gierig billiger als gewicht in 5,0 % der Ziehungen)",
          _trio(s) + f" (gierig billiger als gewicht in {de(100 * s['gierig_vor_gewicht']['share'], 1)} % der Ziehungen)")


def test_rules_uniform_n63_all_zero():
    _res, s = _cell("gleichverteilt", "zufällig", 63)
    assert all(abs(s[r]["mean"]) < 1e-12 for r in C.REGELN)
    assert "alle drei Regeln 0 % Mehraufwand" in README


def test_rules_zipf_one_random_n255_and_zipf_three_descending():
    _res, s = _cell("Zipf s = 1", "zufällig", 255)
    g = s["gierig_vor_gewicht"]
    check("in 65,0 % bei n = 255 (Abstand 4,0 ± 1,1)", f"in {de(100 * g['share'], 1)} % bei n = 255 (Abstand {de(100 * g['diff'], 1)} ± {de(100 * g['se'], 1)})")
    _res, s3 = _cell("Zipf s = 3", "absteigend", 63)
    check("„gewicht“ (+0,1 %) und „gierig“ (+2,7 %)", f"„gewicht“ ({pct(s3['gewicht']['mean'])}) und „gierig“ ({pct(s3['gierig']['mean'])})")


def test_frozen_n1023_rows_and_their_generator():
    rows = {(r["verteilung"], r["anordnung"]): r for r in TB.load()["e3_n1023"]}
    assert all(r["seed"] == 8002 for r in rows.values()) and "Zufalls-Seed 8002" in README

    def trio(r, se):
        return ", ".join(f"{k} {pct(r['rules'][k]['mean'])}" + (f" (± {de(100 * r['rules'][k]['se'], 1)})" if se else "") for k in C.REGELN)

    a = rows[("Zipf s = 1", "absteigend")]
    assert a["draws"] == 1
    check("voll +35,8 %, gewicht +0,8 %, gierig +1915,1 %", trio(a, False))
    b = rows[("Zipf s = 1", "zufällig")]
    assert b["draws"] == 10
    check("voll +58,5 % (± 1,5), gewicht +19,4 % (± 1,3), gierig +15,8 % (± 1,5); gierig billiger als gewicht in 80 % der Ziehungen",
          trio(b, True) + f"; gierig billiger als gewicht in {de(100 * b['gierig_vor_gewicht'], 0)} % der Ziehungen")
    check("Abstand von 3,6 Prozentpunkten",f"Abstand von {de(100 * (b['rules']['gewicht']['mean'] - b['rules']['gierig']['mean']), 1)} Prozentpunkten")
    c = rows[("Zipf s = 2", "zufällig")]
    assert c["draws"] == 10
    check("voll +401,1 % (± 10,9), gewicht +27,3 % (± 5,9), gierig +1,1 % (± 0,3); gierig billiger als gewicht in 100 % der Ziehungen",
          trio(c, True) + f"; gierig billiger als gewicht in {de(100 * c['gierig_vor_gewicht'], 0)} % der Ziehungen")
    d = rows[("Dirichlet (zufällig)", "zufällig")]
    check("voll +13,7 % (± 0,2), gewicht +7,8 % (± 0,2), gierig +25,4 % (± 2,2); gierig billiger als gewicht in 0 % der Ziehungen",
          trio(d, True) + f"; gierig billiger als gewicht in {de(100 * d['gierig_vor_gewicht'], 0)} % der Ziehungen")
    check("„Optimum 5,73 bei H = 7,51“", f"„Optimum {de(b['opt'], 2)} bei H = {de(b['H'], 2)}“")


def test_preset_help_statements_hold_in_their_cells():
    """Aussagen der Preset-Hilfen (huf_constants.PRESET_HELP), die eine Messung behaupten."""
    _res, s = _cell("Dirichlet (zufällig)", "zufällig", 127)                       # Preset „Zufällige Gewichte (Dirichlet)“
    assert s["gewicht"]["mean"] < s["voll"]["mean"] and s["gewicht"]["mean"] < s["gierig"]["mean"]
    assert "bei Dirichlet-Gewichten liegt „gewicht“ bei n = 127, 255 und 1023 vor „voll“ und „gierig“" in README       # n = 255, 1023: Tabellenzeilen oben
    _res, s = _cell("Zipf s = 1", "absteigend", 255)                               # Preset „Zipf absteigend (gierig-Falle)“
    assert s["gierig"]["mean"] > 6.0 and s["gewicht"]["mean"] < 0.01
    _res, s = _cell("Zipf s = 3", "absteigend", 63)                                 # Preset „Sehr schiefe Gewichte“
    assert s["gewicht"]["mean"] < 0.01
    r = _code("Zipf s = 3", 1024)
    assert r.R > 0.3 and r.pmax > 0.8 and r.H < 1.0
    _res, s = _cell("gleichverteilt", "zufällig", 63)                               # Preset „Zweierpotenz (ohne Effekt)“
    assert all(abs(s[x]["mean"]) < 1e-12 for x in C.REGELN)
    assert abs(_code("gleichverteilt", 16).R) < 1e-12


def test_frozen_tables_equal_a_fresh_computation():
    """Entspricht `python tools/huf_make_tables.py --check` (rund 16 s)."""
    assert TB.differences(TB.load(), TB.compute()) == []


# --- Experiment 4 ----------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("how,n", [("zufällig", 15), ("absteigend", 15), ("zufällig", 63), ("absteigend", 63), ("zufällig", 255), ("absteigend", 255)])
def test_entropy_grid_statements(how, n):
    grid = ev.zipf_grid(n, how, SEED)
    for g in grid:
        s = float(g["label"].replace("Zipf s = ", "").replace(",", "."))
        assert g["bound_ok"] == g["draws"]                                      # Untergrenze in jeder Ziehung
        if s <= 2:
            assert g["under"] == g["draws"] and g["over"] == 0, (n, how, g["label"])
        else:
            assert g["over"] == g["draws"] and g["over_h_below_1"] == g["draws"], (n, how, g["label"])
    if (how, n) == ("zufällig", 63):
        by = {g["label"]: g for g in grid}
        check("(H = 0,98 bzw. 0,48 bei n = 63)", f"(H = {de(by['Zipf s = 3']['H'], 2)} bzw. {de(by['Zipf s = 4']['H'], 2)} bei n = 63)")
    assert "Optimum unter H in jeder Ziehung" in README and "Optimum über H in jeder Ziehung, und in jeder dieser Ziehungen ist H < 1 Bit" in README


def test_hand_instances():
    h = ev.hand_instances()
    a, b, c = h[0], h[1], h[2]
    check("Optimum 1,95 Knoten unter H = 2,1087 Bit; H/log₂3 = 1,3304; Regeln voll 2,55, gewicht 2,00, gierig 2,15",
          f"Optimum {de(a['opt'], 2)} Knoten unter H = {de(a['H'], 4)} Bit; H/log₂3 = {de(a['log3'], 4)}; Regeln voll {de(a['rules']['voll'], 2)}, "
          f"gewicht {de(a['rules']['gewicht'], 2)}, gierig {de(a['rules']['gierig'], 2)}")
    check("(0,1; 0,7; 0,1; 0,1): Optimum 1,40 über H = 1,3568; (0,05; 0,05; 0,8; 0,05; 0,05): 1,30 über H = 1,1219",
          f"(0,1; 0,7; 0,1; 0,1): Optimum {de(b['opt'], 2)} über H = {de(b['H'], 4)}; (0,05; 0,05; 0,8; 0,05; 0,05): {de(c['opt'], 2)} über H = {de(c['H'], 4)}")
    assert b["opt"] > b["H"] > 1.0 and c["opt"] > c["H"] > 1.0


def test_tree_counts_in_the_readme():
    cat = lambda n: comb(2 * n, n) // (n + 1)       # noqa: E731
    check("(132 Bäume für n = 6, 1430 für n = 8)", f"({cat(6)} Bäume für n = 6, {cat(8)} für n = 8)")


# --- Experiment 5 ----------------------------------------------------------------------------------------------------------------------------

def test_dp_effort_numbers():
    r = {n: ev.dp_experiment("Zipf s = 1", "absteigend", n, SEED) for n in (15, 63, 255, 1023)}

    def cell(n):
        x = r[n]
        f = x.cubic / x.steps
        return f"n = {n}: {de_int(x.steps)} gegen {de_int(x.cubic)} (Faktor {de(f, 0 if f >= 10 else 1)})"

    check("n = 15: 224 gegen 680 (Faktor 3,0); n = 63: 4.359 gegen 43.680 (Faktor 10); n = 255: 73.552 gegen 2.796.160 (Faktor 38); n = 1023: 1.201.475 gegen 178.956.800 (Faktor 149)",
          "; ".join(cell(n) for n in (15, 63, 255, 1023)))
    check("Schranke bei n = 1023: 1.567.237", f"Schranke bei n = 1023: {de_int(r[1023].bound)}")
    assert all(x.steps <= x.bound for x in r.values())
    check("der Plan nannte 1.201.474 Kandidatenwurzeln, gemessen sind 1.201.475", f"der Plan nannte 1.201.474 Kandidatenwurzeln, gemessen sind {de_int(r[1023].steps)}")


# --- Absatz „Preis der Ordnung“ ---------------------------------------------------------------------------------------------------------------

def test_order_price_numbers():
    huff, alph = ev.order_price_hand()
    check("Huffman 15/8 = 1,875, alphabetisch 2", f"Huffman {int(huff * 8)}/8 = {de(float(huff), 3)}, alphabetisch {int(alph)}")
    rows = {(r["n"], r["verteilung"], r["anordnung"]): r for r in TB.load()["ordnung"]}
    z = lambda how: rows[(64, "Zipf s = 1", how)]       # noqa: E731
    check("absteigend 0,0000, aufsteigend 0,0000, berg 0,0347, wechsel 0,3312, zufällig 0,1204 (± 0,0047, 100 Ziehungen)",
          f"absteigend {de(z('absteigend')['price'], 4)}, aufsteigend {de(z('aufsteigend')['price'], 4)}, berg {de(z('berg')['price'], 4)}, "
          f"wechsel {de(z('wechsel')['price'], 4)}, zufällig {de(z('zufällig')['price'], 4)} (± {de(z('zufällig')['se'], 4)}, {z('zufällig')['draws']} Ziehungen)")
    check("der Plan nannte „zufällig +0,115“ (n = 64); neu gemessen +0,1204 ± 0,0047", f"der Plan nannte „zufällig +0,115“ (n = 64); neu gemessen +{de(z('zufällig')['price'], 4)} ± {de(z('zufällig')['se'], 4)}")
    check("„wechsel“ +0,3312 (Plan 0,331)", f"„wechsel“ +{de(z('wechsel')['price'], 4)} (Plan 0,331)")
    check("Der Fall „berg“ (+0,0347)", f"Der Fall „berg“ (+{de(z('berg')['price'], 4)})")


def test_every_decimal_number_of_the_findings_section_is_checked_here():
    """Jede Dezimalzahl und jede Zahl mit Tausenderpunkt in den Abschnitten „Befunde“ und „Befunde und Korrekturen“ steht als Wortlaut in dieser Datei."""
    start = README.index("## Befunde (gemessen")
    end = README.index("## Ehrliche Grenzen")
    section = README[start:end]
    source = Path(__file__).read_text(encoding="utf-8")
    allowed = {"0,0861", "0,5", "0,8", "0,7", "0,1", "0,05", "0,0001", "0,4", "0,2", "0,3"}      # Eingabewerte und Konstanten (Reglerwerte, Gewichte), keine Messungen
    missing = []
    for token in sorted(set(re.findall(r"\d{1,3}(?:\.\d{3})+|\d+,\d+", section))):
        if token not in source and token not in allowed:
            missing.append(token)
    assert not missing, f"nicht nachgerechnet: {missing}"
