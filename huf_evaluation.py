"""Auswertung: Kennzahlen je Experiment und Verdikte als reine Funktionen `verdict_*(...) -> (Art, Text)` (Art ist ein Streamlit-Aufruf: success, info, warning, error).

Zähleinheiten, nie vermischt: Bit je Symbol bzw. je Quellsymbol (Codes, Entropie), besuchte Knoten je erfolgreicher Suche (Suchbäume), Kandidatenwurzeln (Aufwand des
Dynamischen Programms), Codewörter (2^k). Zeit wird nirgends gemessen. Jede Zahl in einem Verdikt kommt aus der Rechnung dieses Moduls."""

import math
from dataclasses import dataclass
from fractions import Fraction

import huf_blocks as B
import huf_bst as T
import huf_codes as K
import huf_constants as C
import huf_scenario as S
from huf_rng import SplitMix64

LOG2_3 = math.log2(3.0)
TIE_KEY = {"älteres zuerst": "alt", "neueres zuerst": "neu"}
STREAM = {"code": 1, "sample": 2, "regeln": 3, "raster": 4, "aufwand": 5, "ordnung": 6}
_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


# --- Formatierung (Dezimalkomma, Tausenderpunkt) -------------------------------------------------------------------------------------------

def de(x: float, d: int = 2) -> str:
    """Zahl mit Dezimalkomma; eine auf 0 gerundete negative Zahl bekommt kein Minuszeichen."""
    s = f"{x:.{d}f}"
    if s.startswith("-") and float(s) == 0.0:
        s = s[1:]
    return s.replace(".", ",")


def de_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def pct(x: float, d: int = 1, signed: bool = True) -> str:
    """Anteil als Prozent: pct(0.1916) = '+19,2 %'."""
    s = de(100.0 * x, d)
    positive = float(s.replace(",", ".")) > 0.0
    return f"+{s} %" if signed and positive else f"{s} %"


def sub(n: int) -> str:
    """Tiefgestellte Zahl: sub(14) = '₁₄'."""
    return str(n).translate(_SUB)


def plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


# --- Einstellungen ---------------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Settings:
    verteilung: str = C.DEFAULT_VERTEILUNG
    seed: int = C.DEFAULT_SEED
    m: int = C.DEFAULT_M
    gleichstand: str = C.DEFAULT_GLEICHSTAND
    q: float = C.DEFAULT_Q
    k_block: int = C.DEFAULT_K
    anordnung: str = C.DEFAULT_ANORDNUNG
    n_such: int = C.DEFAULT_N_SUCH
    n_dp: int = C.DEFAULT_N_DP


def draws_for(verteilung: str, anordnung: str, n: int) -> int:
    """Ziehungen: 1 bei deterministischen Gewichten (Zipf oder gleichverteilt, absteigend), sonst C.DRAWS[n]."""
    return 1 if S.is_deterministic(verteilung, anordnung) else C.DRAWS[n]


def mean_se(xs) -> tuple:
    """Mittelwert und Standardfehler des Mittels (Stichprobenvarianz mit n - 1; eine Ziehung: SE = 0)."""
    n = len(xs)
    mu = sum(xs) / n
    if n < 2:
        return mu, 0.0
    var = sum((x - mu) ** 2 for x in xs) / (n - 1)
    return mu, math.sqrt(var / n)


def median(xs) -> float:
    s = sorted(xs)
    n = len(s)
    return s[n // 2] if n % 2 else 0.5 * (s[n // 2 - 1] + s[n // 2])


# --- Experiment 1: Redundanz des Huffman-Codes ------------------------------------------------------------------------------------------

@dataclass
class CodeResult:
    verteilung: str
    m: int
    gleichstand: str
    p: list
    lens: list
    H: float
    L: float
    R: float
    pmax: float
    line: float
    variance: float
    longest: int
    complete: bool


def code_experiment(verteilung: str, m: int, gleichstand: str, seed: int) -> CodeResult:
    """Huffman-Code der gewählten Verteilung über m Symbole (absteigend sortiert; die Reihenfolge ändert L nicht)."""
    rng = SplitMix64(S.stream_seed(seed, STREAM["code"]))
    p = S.make_probs(verteilung, m, "absteigend", rng)
    lens = K.huffman_lengths(p, TIE_KEY[gleichstand])
    big_l = float(K.mean_length(p, lens))
    h = K.entropy(p)
    pmax = max(p)
    return CodeResult(verteilung, m, gleichstand, p, lens, h, big_l, big_l - h, pmax, pmax + C.GALLAGER_C,
                      K.length_variance(p, lens), max(lens), K.kraft_sum(lens) == 1)


def verdict_code(r: CodeResult):
    head = f"{r.verteilung}, m = {r.m}: H = {de(r.H, 4)} Bit, L = {de(r.L, 4)} Bit, Redundanz R = L − H = {de(r.R, 4)} Bit je Symbol"
    if r.R < 1e-9:
        return "success", (f"{head}. Ohne Effekt: R = 0, jede Wahrscheinlichkeit ist hier eine Zweierpotenz und das Codewort der Länge −log₂ p ist ganzzahlig. "
                           f"(Es gilt immer H ≤ L < H + 1.)")
    if r.R <= r.line:
        line = (f"R liegt unter p_max + 0,0861 = {de(r.line, 4)} (p_max = {de(r.pmax, 4)}); diese Messlinie ist nur aus dem Gedächtnis belegt, "
                f"die Stichprobe unten zählt ihre Verletzungen.")
    else:
        line = (f"R liegt über p_max + 0,0861 = {de(r.line, 4)} (p_max = {de(r.pmax, 4)}): die Linie gilt hier nicht, "
                f"sie ist nur eine Messlinie aus dem Gedächtnis und kein bewiesener Satz.")
    kind = "success" if r.R < 0.1 else "warning"
    return kind, f"{head}; es gilt H ≤ L < H + 1. {line}"


@dataclass
class SampleRow:
    m: int
    draws: int
    mean_R: float
    max_R: float
    over_one: int
    over_line: int


def dirichlet_sample(seed: int, sizes=C.SAMPLE_SIZES, draws: int = C.SAMPLE_DRAWS) -> list:
    """Stichprobe zufälliger Verteilungen (Dirichlet): Redundanz je Symbolzahl. Zählt R >= 1 und R > p_max + 0,0861. Eine Stichprobe, keine Suche nach engen Fällen."""
    rng = SplitMix64(S.stream_seed(seed, STREAM["sample"]))
    rows = []
    for m in sizes:
        rs, over_one, over_line = [], 0, 0
        for _ in range(draws):
            p = S.dirichlet_probs(m, rng)
            lens = K.huffman_lengths(p)
            r = K.redundancy(p, lens)
            rs.append(r)
            over_one += r >= 1.0
            over_line += r > max(p) + C.GALLAGER_C
        rows.append(SampleRow(m, draws, sum(rs) / draws, max(rs), over_one, over_line))
    return rows


def verdict_sample(rows: list):
    total = sum(r.draws for r in rows)
    one = sum(r.over_one for r in rows)
    line = sum(r.over_line for r in rows)
    worst = max(rows, key=lambda r: r.max_R)
    text = (f"In {de_int(total)} gezogenen Verteilungen (Dirichlet, m = {', '.join(str(r.m) for r in rows)}): R ≥ 1 in {one}, R > p_max + 0,0861 in {line}; "
            f"größtes R = {de(worst.max_R, 4)} (m = {worst.m}). Das ist eine Stichprobe, keine Suche nach den engsten Fällen.")
    return ("success" if one == 0 and line == 0 else "warning"), text


def hand_code() -> dict:
    """Handbeispiel des Verfahrens (exakte Brüche): p = (0,40; 0,25; 0,15; 0,12; 0,08). Längen, L, H, R und die Länge des Shannon-Codes ceil(−log₂ p)."""
    p = [Fraction(40, 100), Fraction(25, 100), Fraction(15, 100), Fraction(12, 100), Fraction(8, 100)]
    lens = K.huffman_lengths(p)
    big_l = K.mean_length(p, lens)
    shannon = K.mean_length(p, K.shannon_lengths(p))
    return {"p": p, "lens": lens, "L": big_l, "H": K.entropy(p), "R": float(big_l) - K.entropy(p), "shannon_L": shannon}


def hand_ties() -> list:
    """Handbeispiel Gleichstand: p = (0,4; 0,2; 0,2; 0,1; 0,1). Beide Regeln geben dieselbe mittlere Länge, aber verschiedene Formen."""
    p = [Fraction(4, 10), Fraction(2, 10), Fraction(2, 10), Fraction(1, 10), Fraction(1, 10)]
    rows = []
    for label, key in TIE_KEY.items():
        lens = K.huffman_lengths(p, key)
        rows.append({"regel": label, "lens": lens, "L": K.mean_length(p, lens), "variance": K.length_variance(p, lens), "longest": max(lens)})
    return rows


# --- Experiment 2: zwei Symbole und Blöcke -----------------------------------------------------------------------------------------------

def block_experiment(q: float, kmax: int = C.K_MAX) -> list:
    return B.block_table(q, kmax)


def verdict_blocks(q: float, k: int, rows: list):
    kmax = rows[-1]["k"]
    rk = rows[k - 1]
    if max(r["R"] for r in rows) < 1e-9:
        return "success", (f"q = {de(q, 4)}: Ohne Effekt. Zwei gleich wahrscheinliche Symbole brauchen genau 1 Bit je Symbol, H = 1: R_k = 0 für jedes k "
                           f"(Blöcke der Länge k geben 2^k gleiche Wahrscheinlichkeiten und die Länge k).")
    parts = [f"q = {de(q, 4)}, k = {k}: R{sub(k)} = {de(rk['R'], 5)} Bit je Quellsymbol (gesichert: R{sub(k)} < 1/k = {de(rk['bound'], 5)}; {de_int(rk['words'])} Codewörter)."]
    if k < kmax:
        nxt = rows[k]
        word = "Anstieg" if nxt["R"] > rk["R"] else "Abfall"
        parts.append(f"R{sub(k + 1)} = {de(nxt['R'], 5)} ({word} gegen R{sub(k)}).")
    if 2 * k <= kmax and 2 * k != k + 1:
        r2 = rows[2 * k - 1]
        parts.append(f"R{sub(2 * k)} = {de(r2['R'], 5)} ≤ R{sub(k)} (gesichert: R₂ₖ ≤ R_k).")
    elif 2 * k == k + 1:
        parts.append("Gesichert ist R₂ₖ ≤ R_k, hier also R₂ ≤ R₁.")
    rs = B.rises(rows)
    parts.append(f"Anstiege beim Übergang k → k+1 (k = 1..{kmax}): {', '.join(str(x) for x in rs) if rs else 'keine'}.")
    return ("warning" if rk["R"] >= 0.5 else "info"), " ".join(parts)


# --- Experiment 3: Regeln gegen das Optimum ---------------------------------------------------------------------------------------------

@dataclass
class RuleResult:
    verteilung: str
    anordnung: str
    n: int
    seed: int
    draws: int
    opt: list
    H: list
    cost: dict          # Regel -> Kosten je Ziehung
    steps: list         # Kandidatenwurzeln des Knuth-DP je Ziehung
    first_p: list = None  # Gewichte der ersten Ziehung (nur n <= 31, für die Baumbilder)


def rules_experiment(verteilung: str, anordnung: str, n: int, seed: int, draws: int = None) -> RuleResult:
    """Je Ziehung: Gewichte erzeugen, Knuth-DP (Optimum), drei Regeln, Entropie. Einheit: erwartete besuchte Knoten."""
    if draws is None:
        draws = draws_for(verteilung, anordnung, n)
    rng = SplitMix64(S.stream_seed(seed, STREAM["regeln"]))
    res = RuleResult(verteilung, anordnung, n, seed, draws, [], [], {r: [] for r in C.REGELN}, [])
    for i in range(draws):
        p = S.make_probs(verteilung, n, anordnung, rng)
        if i == 0 and n <= C.TREE_MAX_N:
            res.first_p = list(p)
        opt, _root, steps = T.knuth_dp(p)
        res.opt.append(opt)
        res.H.append(K.entropy(p))
        res.steps.append(steps)
        for rule in C.REGELN:
            res.cost[rule].append(T.rule_cost(p, rule))
    return res


def example_trees(p: list) -> dict:
    """Optimaler Baum und die drei Regelbäume für dieselben Gewichte: Anzeigename -> (Knoten, Kosten in besuchten Knoten)."""
    cost, root, _ = T.knuth_dp(p)
    pre = T.prefix_sums(p)
    trees = {"optimal (Knuth-DP)": (T.tree_by_chooser(len(p), T.chooser_optimal(root)), cost)}
    for rule in C.REGELN:
        nodes = T.tree_by_chooser(len(p), T.CHOOSERS[rule](p, pre))
        trees[C.RULE_LABEL[rule]] = (nodes, T.cost_of_tree(p, nodes))
    return trees


def validate_rules(res: RuleResult) -> list:
    """Unabhängige Prüfung vor der Anzeige: keine Regel unter dem Optimum, Optimum >= max(1, H / log2 3) in jeder Ziehung. Rückgabe: Liste der Verletzungen (leer = in Ordnung)."""
    bad = []
    for i in range(res.draws):
        for rule in C.REGELN:
            if res.cost[rule][i] < res.opt[i] - 1e-9:
                bad.append(f"Ziehung {i + 1}: Regel „{rule}“ kostet weniger als das Optimum")
        if res.opt[i] < max(1.0, res.H[i] / LOG2_3) - 1e-9:
            bad.append(f"Ziehung {i + 1}: Optimum unter max(1; H/log₂3)")
    return bad


def rule_summary(res: RuleResult) -> dict:
    """Mehraufwand (Kosten − Optimum) / Optimum je Regel: Mittel, Standardfehler, Median; dazu paarweise gierig gegen gewicht."""
    out = {}
    for rule in C.REGELN:
        rel = [(c - o) / o for c, o in zip(res.cost[rule], res.opt)]
        mu, se = mean_se(rel)
        out[rule] = {"mean": mu, "se": se, "median": median(rel), "rel": rel}
    diff = [(g - w) / o for g, w, o in zip(res.cost["gewicht"], res.cost["gierig"], res.opt)]   # > 0: gierig billiger als gewicht
    mu, se = mean_se(diff)
    out["gierig_vor_gewicht"] = {"share": sum(1 for x in diff if x > 1e-12) / len(diff), "diff": mu, "se": se}
    return out


def verdict_rules(res: RuleResult):
    summ = rule_summary(res)
    cell = f"{res.verteilung}, {res.anordnung} angeordnet, n = {res.n}, {plural(res.draws, 'Ziehung', 'Ziehungen')}"
    means = {r: summ[r]["mean"] for r in C.REGELN}
    if max(means.values()) < 1e-9:
        return "success", f"{cell}: Ohne Effekt. Alle drei Regeln bauen hier das optimale Gewicht (Mehraufwand 0 % gegen das Knuth-Optimum von {de(sum(res.opt) / res.draws, 3)} Knoten)."
    shown = "; ".join(f"{r} {pct(summ[r]['mean'])}" + (f" (± {de(100 * summ[r]['se'], 1)})" if res.draws > 1 else "") for r in C.REGELN)
    ranked = sorted(C.REGELN, key=lambda r: means[r])
    best, second = ranked[0], ranked[1]
    text = (f"{cell}: Mehraufwand gegen das Optimum (Knuth-DP, {de(sum(res.opt) / res.draws, 3)} Knoten im Mittel): {shown} "
            f"(Mittel ± Standardfehler in Prozentpunkten, Einheit: besuchte Knoten). Beste der drei Regeln in dieser Zelle: „{best}“")
    if res.draws > 1:
        d = [(res.cost[second][i] - res.cost[best][i]) / res.opt[i] for i in range(res.draws)]
        mu, se = mean_se(d)
        if abs(mu) < 2 * se:
            text += f"; Abstand zu „{second}“ {de(100 * mu, 1)} ± {de(100 * se, 1)} Prozentpunkte: nicht zu unterscheiden."
        else:
            text += f"; vor „{second}“ um {de(100 * mu, 1)} ± {de(100 * se, 1)} Prozentpunkte."
        g = summ["gierig_vor_gewicht"]
        text += f" „gierig“ ist billiger als „gewicht“ in {de(100 * g['share'], 1)} % der Ziehungen."
    else:
        text += "."
    text += " Die Rangfolge gilt nur für diese Verteilung, Anordnung und Größe."
    return ("warning" if max(means.values()) >= 1.0 else "info"), text


# --- Experiment 4: Entropie als Untergrenze? ----------------------------------------------------------------------------------------------

def entropy_summary(res: RuleResult) -> dict:
    d = res.draws
    opt, h = sum(res.opt) / d, sum(res.H) / d
    lbs = [max(1.0, x / LOG2_3) for x in res.H]
    return {
        "opt": opt, "H": h, "log3": h / LOG2_3, "lb": sum(lbs) / d, "under": sum(1 for o, x in zip(res.opt, res.H) if o < x - 1e-12),
        "over": sum(1 for o, x in zip(res.opt, res.H) if o > x + 1e-12), "over_h_below_1": sum(1 for o, x in zip(res.opt, res.H) if o > x + 1e-12 and x < 1.0),
        "bound_ok": sum(1 for o, lb in zip(res.opt, lbs) if o >= lb - 1e-9), "draws": d,
    }


def verdict_entropy(res: RuleResult):
    s = entropy_summary(res)
    d = s["draws"]
    cell = f"{res.verteilung}, {res.anordnung} angeordnet, n = {res.n}"
    nums = (f"Optimum {de(s['opt'], 2)} Knoten (besuchte Knoten je Suche), H = {de(s['H'], 2)} Bit, H/log₂3 = {de(s['log3'], 2)}, "
            f"Untergrenze max(1; H/log₂3) = {de(s['lb'], 2)}")
    if d > 1:
        nums += f" (Mittel über {d} Ziehungen)"
    if s["under"] == d:
        body = "Das Optimum liegt unter H: die Entropie ist für Suchbäume in dieser Einheit keine Untergrenze (Knoten statt Bit)."
        kind = "info"
    elif s["over"] == d and s["over_h_below_1"] == d:
        body = "Das Optimum liegt über H, aber nur weil H unter 1 Bit liegt und jede Suche mindestens 1 Knoten besucht (Kosten ≥ 1): kein Befund über die Schiefe allein."
        kind = "info"
    elif s["over"] == d:
        body = "Das Optimum liegt über H, obwohl H nicht unter 1 Bit liegt: die Entropie ist hier auch keine Obergrenze."
        kind = "warning"
    else:
        body = f"Das Optimum liegt in {s['under']} von {d} Ziehungen unter H und in {s['over']} darüber."
        kind = "info"
    ok = s["bound_ok"] == d
    tail = (f" Die Untergrenze gilt in {s['bound_ok']} von {d} Ziehungen (eigene Herleitung, nicht am Lehrbuch geprüft)."
            if ok else f" Die Untergrenze max(1; H/log₂3) ist in {d - s['bound_ok']} von {d} Ziehungen verletzt: Fehler, bitte melden.")
    return ("error" if not ok else kind), f"{cell}: {nums}. {body}{tail}"


def zipf_grid(n: int, anordnung: str, seed: int) -> list:
    """Optimum, H, H/log2 3 für jede Zipf-Verteilung der Auswahl (Exponenten 0,5 bis 4): Mittel über GRID_DRAWS[n] Ziehungen bei zufälliger Anordnung, eine bei absteigender."""
    rows = []
    for label in C.ZIPF_S2:
        d = 1 if anordnung == "absteigend" else C.GRID_DRAWS[n]
        res = rules_experiment(label, anordnung, n, seed, draws=d)
        s = entropy_summary(res)
        rows.append({"label": label, "draws": d, **s})
    return rows


HAND_INSTANCES = (
    ("(1; 1; 1; 3; 6; 8) / 20", (1, 1, 1, 3, 6, 8)),
    ("(0,1; 0,7; 0,1; 0,1)", (1, 7, 1, 1)),
    ("(0,05; 0,05; 0,8; 0,05; 0,05)", (1, 1, 16, 1, 1)),
    ("(0,9; 0,05; 0,05)", (18, 1, 1)),
)


def hand_instances() -> list:
    """Von Hand rechenbare Instanzen in exakten Brüchen: Optimum (Knoten), H, H/log₂3, Untergrenze max(1; H/log₂3); die Regeln voll / gewicht / gierig."""
    rows = []
    for label, w in HAND_INSTANCES:
        total = sum(w)
        p = [Fraction(x, total) for x in w]
        opt, _, _ = T.knuth_dp(p)
        h = K.entropy(p)
        rows.append({"label": label, "opt": float(opt), "H": h, "log3": h / LOG2_3, "lb": max(1.0, h / LOG2_3),
                     "rules": {r: float(T.rule_cost(p, r)) for r in C.REGELN}, "opt_exact": opt})
    return rows


# --- Experiment 5: Aufwand des Optimums --------------------------------------------------------------------------------------------------

@dataclass
class DpResult:
    verteilung: str
    anordnung: str
    n: int
    opt: float
    steps: int
    cubic: int
    bound: int
    cross_checked: bool      # kubisches DP wirklich ausgeführt (nur n <= 63) und mit demselben Optimum


def dp_experiment(verteilung: str, anordnung: str, n: int, seed: int) -> DpResult:
    rng = SplitMix64(S.stream_seed(seed, STREAM["aufwand"]))
    p = S.make_probs(verteilung, n, anordnung, rng)
    opt, _root, steps = T.knuth_dp(p)
    cross = False
    if n <= 63:
        cub, cub_steps = T.cubic_dp(p)
        if abs(cub - opt) > 1e-9 * max(1.0, opt) or cub_steps != T.cubic_steps(n):
            raise AssertionError("kubisches DP und Knuth-DP weichen ab")
        cross = True
    return DpResult(verteilung, anordnung, n, opt, steps, T.cubic_steps(n), T.knuth_step_bound(n), cross)


def verdict_dp(r: DpResult):
    factor = r.cubic / r.steps
    cell = f"n = {r.n}, {r.verteilung}, {r.anordnung} angeordnet"
    text = (f"{cell}: Knuth-DP {de_int(r.steps)} Kandidatenwurzeln gegen {de_int(r.cubic)} im kubischen DP (Faktor {de(factor, 0 if factor >= 10 else 1)}); "
            f"Schranke Σ(2n − l) = {de_int(r.bound)}. Gezählt wird nur diese eine Einheit, Zeit wurde nicht gemessen.")
    if r.steps > r.bound:
        return "error", text + " Die Schranke ist verletzt: Fehler, bitte melden."
    return "info", text


# --- Absatz „Preis der Ordnung“ ------------------------------------------------------------------------------------------------------------

def order_text(rows: list, n: int = 64) -> str:
    """Absatz „Preis der Ordnung“ aus den eingefrorenen Zeilen (Einheit: Bit je Symbol, Zipf s = 1, n Symbole) und dem Handbeispiel (exakte Brüche)."""
    huff, alph = order_price_hand()
    by = {(r["verteilung"], r["anordnung"]): r for r in rows if r["n"] == n}
    z = lambda how: by[("Zipf s = 1", how)]          # noqa: E731
    rnd = z("zufällig")
    return (
        f"Muss die Reihenfolge der Symbole erhalten bleiben (alphabetischer Baum: die Blätter stehen in fester Reihenfolge), kostet das gegenüber dem Huffman-Code, "
        f"der die Reihenfolge frei wählt, in den gemessenen Fällen im Mittel nur Bruchteile eines Bits je Symbol. **Von Hand:** Gewichte (1; 3; 3; 1)/8: Huffman {int(huff * 8)}/8 = {de(float(huff), 3)} Bit, alphabetisch "
        f"{int(alph * 8)}/8 = {de(float(alph), 3)} Bit. **Gemessen** (Zipf s = 1, n = {n}, Einheit Bit je Symbol, Aufschlag = alphabetisch − Huffman): absteigend oder aufsteigend "
        f"angeordnet {de(z('absteigend')['price'], 3)} bzw. {de(z('aufsteigend')['price'], 3)}; „berg“ (größte Gewichte in der Mitte) {de(z('berg')['price'], 3)}; "
        f"„wechsel“ (größtes, kleinstes, zweitgrößtes, …) {de(z('wechsel')['price'], 3)}; zufällig angeordnet {de(rnd['price'], 3)} ± {de(rnd['se'], 3)} "
        f"({rnd['draws']} Ziehungen). Gemessen nur an den Zeilen der Tabelle, nicht für andere Gewichtsfamilien; Hu-Tucker ist nicht implementiert, das kubische DP "
        f"liefert denselben Wert (nach der Literatur, Lesestufe K)."
    )


def order_price_hand():
    """Von Hand: Gewichte (1, 3, 3, 1)/8: Huffman-Code gegen den optimalen alphabetischen Baum (Einheit: Bit je Symbol), exakte Brüche."""
    from huf_alphabetic import alphabetic_cost
    w = [1, 3, 3, 1]
    p = [Fraction(x, 8) for x in w]
    huff = K.mean_length(p, K.huffman_lengths(p))
    alph = alphabetic_cost(p)
    return huff, alph
