"""Eingefrorene Tabellen (data/huf_tables.json) und ihr Erzeuger.

* `e3_n1023`: Experiment 3 bei n = 1023 (zu teuer für den Live-Lauf: ein Knuth-DP rund 0,3 s lokal, in der Cloud mehrfach so lang; 10 Ziehungen je Zeile).
* `ordnung`: Absatz „Preis der Ordnung“ (alphabetischer Baum gegen Huffman-Code, Einheit Bit je Symbol).

Der Erzeuger ist `tools/huf_make_tables.py` (`--check` rechnet neu und vergleicht mit relativer Toleranz 1e-9; Windows und Linux dürfen sich in der letzten Binärstelle
unterscheiden). Zufall: SplitMix64 mit festen Zufalls-Seeds (TABLE_SEED, ORDER_SEED), getrennt von den Seeds der Experimente."""

import json
from pathlib import Path

import huf_codes as K
import huf_constants as C
import huf_evaluation as ev
import huf_scenario as S
from huf_alphabetic import alphabetic_cost
from huf_rng import SplitMix64

PATH = Path(__file__).resolve().parent / "data" / "huf_tables.json"
TABLE_SEED = 8002
ORDER_SEED = 7001
E3_CELLS = (("Zipf s = 1", "absteigend", 1), ("Zipf s = 1", "zufällig", 10), ("Zipf s = 2", "zufällig", 10), ("Dirichlet (zufällig)", "zufällig", 10))
ORDER_N = {16: 300, 64: 100}     # Symbolzahl -> Ziehungen bei zufälliger Anordnung
ORDER_CELLS = (("Zipf s = 1", "absteigend"), ("Zipf s = 1", "aufsteigend"), ("Zipf s = 1", "berg"), ("Zipf s = 1", "wechsel"), ("Zipf s = 1", "zufällig"),
               ("Zipf s = 2", "zufällig"), ("Dirichlet (zufällig)", "zufällig"), ("gleichverteilt", "absteigend"))


def e3_n1023() -> list:
    rows = []
    for verteilung, anordnung, draws in E3_CELLS:
        res = ev.rules_experiment(verteilung, anordnung, 1023, TABLE_SEED, draws=draws)
        summ = ev.rule_summary(res)
        rows.append({
            "verteilung": verteilung, "anordnung": anordnung, "n": 1023, "draws": draws, "seed": TABLE_SEED,
            "opt": sum(res.opt) / draws, "H": sum(res.H) / draws,
            "rules": {r: {"mean": summ[r]["mean"], "se": summ[r]["se"], "median": summ[r]["median"]} for r in C.REGELN},
            "gierig_vor_gewicht": summ["gierig_vor_gewicht"]["share"],
        })
    return rows


def order_table() -> list:
    """Zeilen: Symbolzahl, Verteilung, Anordnung, Ziehungen, mittlere Länge Huffman, alphabetisch, Aufschlag (Mittel, SE), Anteil Aufschlag 0. Einheit: Bit je Symbol."""
    rows = []
    for n, draws_rand in ORDER_N.items():
        rng = SplitMix64(S.stream_seed(ORDER_SEED, ev.STREAM["ordnung"]))
        for verteilung, how in ORDER_CELLS:
            draws = draws_rand if how == "zufällig" else 1
            huff, alph, price, zero = [], [], [], 0
            for _ in range(draws):
                base = S.make_probs(verteilung, n, "absteigend", rng)
                p = S.order_weights(base, how, rng)
                lh = float(K.mean_length(p, K.huffman_lengths(p)))
                la = float(alphabetic_cost(p))
                huff.append(lh)
                alph.append(la)
                price.append(la - lh)
                zero += abs(la - lh) < 1e-12
            mu, se = ev.mean_se(price)
            rows.append({"n": n, "verteilung": verteilung, "anordnung": how, "draws": draws, "huffman": sum(huff) / draws, "alphabetisch": sum(alph) / draws,
                         "price": mu, "se": se, "share_zero": zero / draws})
    return rows


def compute() -> dict:
    return {"e3_n1023": e3_n1023(), "ordnung": order_table()}


def load() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8"))


def dump(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1) + "\n"


def differences(old, new, path: str = "", tol: float = 1e-9) -> list:
    """Alle Stellen, an denen zwei verschachtelte Strukturen abweichen (Zahlen mit relativer Toleranz)."""
    out = []
    if isinstance(old, dict) and isinstance(new, dict):
        if set(old) != set(new):
            return [f"{path}: Schlüssel {sorted(set(old) ^ set(new))}"]
        for k in old:
            out += differences(old[k], new[k], f"{path}/{k}", tol)
    elif isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return [f"{path}: Länge {len(old)} gegen {len(new)}"]
        for i, (a, b) in enumerate(zip(old, new)):
            out += differences(a, b, f"{path}[{i}]", tol)
    elif isinstance(old, (int, float)) and isinstance(new, (int, float)) and not isinstance(old, bool):
        if abs(old - new) > tol * max(1.0, abs(old), abs(new)):
            out.append(f"{path}: {old} gegen {new}")
    elif old != new:
        out.append(f"{path}: {old!r} gegen {new!r}")
    return out
