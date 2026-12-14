"""Huffman-Code und optimale Suchbäume – was die Entropie sagt und wo nicht: interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Fünf Experimente: Redundanz des Huffman-Codes, zwei Symbole und Blöcke, einfache Regeln gegen das Optimum beim Suchbaum, Entropie als Untergrenze (Falle), Aufwand des Knuth-DP.
Aufbau und Regeln: DEMO-PLAYBOOK §2. Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import streamlit as st

import huf_codes as K
import huf_constants as C
import huf_evaluation as ev
import huf_tables as TB
import huf_texts as TX
import huf_visualization as V
from huf_layout import dunkles_design, kopf_css
from huf_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Huffman-Code und optimale Suchbäume – Sebastian Hanisch", layout="wide")


# --- zwischengespeicherte Rechnungen (Schlüssel = alle Eingaben inklusive Zufalls-Seed) ----------------------------------------------------

@st.cache_data(show_spinner=False)
def _code(verteilung, m, gleichstand, seed):
    return ev.code_experiment(verteilung, m, gleichstand, seed)


@st.cache_data(show_spinner=False)
def _sample(seed):
    return ev.dirichlet_sample(seed)


@st.cache_data(show_spinner=False)
def _blocks(q):
    return ev.block_experiment(q)


@st.cache_data(show_spinner=False)
def _rules(verteilung, anordnung, n, seed):
    res = ev.rules_experiment(verteilung, anordnung, n, seed)
    return res, ev.example_trees(res.first_p) if res.first_p else None


@st.cache_data(show_spinner=False)
def _grid(n, anordnung, seed):
    return ev.zipf_grid(n, anordnung, seed)


@st.cache_data(show_spinner=False)
def _dp(verteilung, anordnung, n, seed):
    return ev.dp_experiment(verteilung, anordnung, n, seed)


@st.cache_data(show_spinner=False)
def _hand():
    return ev.hand_instances(), ev.hand_code(), ev.hand_ties()


@st.cache_data(show_spinner=False)
def _tables():
    return TB.load()


def _show(verdict):
    kind, text = verdict
    getattr(st, kind)(text)


# --- Kopf, Einleitung, „So funktioniert“ ------------------------------------------------------------------------------------------------------

st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🌳 Huffman-Code und optimale Suchbäume – was die Entropie sagt und wo nicht")
st.markdown(TX.INTRO_MARKDOWN)

# erklaerseite:einfach:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/huffman-erklaert.json, nicht von Hand ändern)
with st.expander("💬 In einfachen Worten"):
    st.markdown(
        """
Dieses Programm vergleicht zwei Bäume, die mit denselben Häufigkeiten arbeiten. Der erste ist ein Kürzelsystem: Häufig gebuchte Artikel bekommen kurze Codewörter, seltene lange, und das Huffman-Verfahren findet dafür die kürzeste mittlere Länge, wenn jedes Symbol einzeln kodiert wird. Als Maß dient die **Entropie**, gemessen in Bit. Der zweite Baum ist ein Suchbaum: Man läuft ihn Knoten für Knoten ab, und gezählt werden besuchte Knoten statt Bit. Deshalb gilt die Entropie dort nicht als Untergrenze, und die Experimente zeigen Fälle, in denen der beste Suchbaum darunter und darüber liegt. Außerdem vergleicht das Programm drei einfache Regeln zum Bau eines Suchbaums mit dem besten Baum. Alle Daten sind erfunden. Welche Regel gut baut, hängt von der Verteilung und der Anordnung der Häufigkeiten ab.

[Ausführlich und verständlich erklärt, mit Fachteil](https://sebastianhanisch.net/huffman-erklaert.html)
        """
    )
# erklaerseite:einfach:end

hand_rows, hand_code, hand_ties = _hand()
with st.expander("So funktioniert Huffman-Code und optimale Suchbäume", expanded=True):
    st.markdown(TX.HOW_MARKDOWN)
    st.markdown("**Von Hand gerechnet (exakte Brüche, live aus dem Code):**")
    pcs = ", ".join(ev.de(float(x), 2) for x in hand_code["p"])
    st.markdown(
        f"Huffman für p = ({pcs}): Längen {tuple(hand_code['lens'])}, L = {ev.de(float(hand_code['L']), 2)} Bit, H = {ev.de(hand_code['H'], 4)} Bit, "
        f"R = {ev.de(hand_code['R'], 4)} Bit; die Shannon-Längen ⌈−log₂ p⌉ kosten {ev.de(float(hand_code['shannon_L']), 2)} Bit, Huffman ist nie schlechter."
    )
    h0 = hand_rows[0]
    st.markdown(
        f"Suchbaum für Gewichte {h0['label']}: Optimum {ev.de(h0['opt'], 2)} Knoten, „voll“ {ev.de(h0['rules']['voll'], 2)}, „gewicht“ {ev.de(h0['rules']['gewicht'], 2)}, "
        f"„gierig“ {ev.de(h0['rules']['gierig'], 2)}; dabei ist H = {ev.de(h0['H'], 4)} Bit größer als das Optimum, aber H/log₂3 = {ev.de(h0['log3'], 4)} liegt darunter."
    )
    st.markdown(
        "Gleichstand von Hand, p = (0,4; 0,2; 0,2; 0,1; 0,1): "
        + "; ".join(f"„{r['regel']}“: Längen {tuple(r['lens'])}, L = {ev.de(float(r['L']), 2)}, Varianz {ev.de(r['variance'], 2)}, längstes Wort {r['longest']}" for r in hand_ties)
        + ". Die mittlere Länge ändert sich nie, nur die Form des Baums."
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Quelle der Gewichte")
    st.caption("Gilt für die Experimente 1, 3, 4 und 5 (erfundene Daten).")
    verteilung = st.selectbox("Verteilung der Gewichte", C.VERTEILUNGEN, key="verteilung",
                              help="Zipf: p_i ∝ 1/i^s (wenige häufige, viele seltene Artikel); gleichverteilt; Dirichlet: eine zufällige Verteilung (hängt vom Zufalls-Seed ab).")
    seed = st.number_input("Zufalls-Seed", *bounds("seed"), key="seed", step=1, help="Wirkt auf Dirichlet-Gewichte, zufällige Anordnung und die Stichprobe in Experiment 1.")
    st.button("🎲 Neue Zufallsziehung", width="stretch", on_click=randomize_seed)
    st.header("⚙️ Experiment 1: Huffman-Code")
    m = st.slider("Zahl der Symbole m", *bounds("m"), key="m", help="Der Codebaum wird bis m = 16 gezeichnet.")
    gleichstand = st.selectbox("Gleichstand beim Verschmelzen", C.GLEICHSTAND, key="gleichstand",
                               help="Welcher von zwei gleich schweren Knoten zuerst verschmilzt. Ändert die Form des Baums, nie die mittlere Länge.")
    st.header("⚙️ Experiment 2: Blockcode")
    q = st.select_slider("Wahrscheinlichkeit q des seltenen Symbols", options=C.Q_OPTIONS, key="q", format_func=lambda x: ev.de(x, 4))
    k_block = st.slider("Blocklänge k", *bounds("k_block"), key="k_block", help="Quellsymbole je Block; der Code hat 2^k Codewörter.")
    st.header("⚙️ Experimente 3 bis 5: Suchbaum")
    anordnung = st.selectbox("Anordnung der Gewichte auf die Schlüssel", C.ANORDNUNGEN, key="anordnung",
                             help="absteigend: das größte Gewicht gehört zum kleinsten Schlüssel; zufällig: gemischt mit dem Zufalls-Seed.")
    n_such = st.select_slider("Schlüssel n (Experimente 3 und 4)", options=C.N_SUCH_OPTIONS, key="n_such", help="Alle Werte sind 2^k − 1.")
    n_dp = st.select_slider("Schlüssel n (Experiment 5)", options=C.N_DP_OPTIONS, key="n_dp")

sync_query_params({k: st.session_state[k] for k in ("verteilung", "seed", "m", "gleichstand", "q", "k_block", "anordnung", "n_such", "n_dp")})

# --- Experiment 1 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 1: Wie viel Redundanz hat der Huffman-Code?")
st.caption(f"Einheit: Bit je Symbol. Regler: Verteilung und Zufalls-Seed (Quelle), Symbolzahl m und Gleichstandsregel (Experiment 1). Zufalls-Seed {int(seed)}.")
r1 = _code(verteilung, int(m), gleichstand, int(seed))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Entropie H", f"{ev.de(r1.H, 4)} Bit")
c2.metric("Mittlere Länge L", f"{ev.de(r1.L, 4)} Bit", delta=f"{ev.de(r1.L - r1.H, 4)} gegen H", delta_color="inverse")
c3.metric("Redundanz R = L − H", f"{ev.de(r1.R, 4)} Bit")
c4.metric("Größte Wahrscheinlichkeit p_max", ev.de(r1.pmax, 4))
if r1.m <= C.TREE_MAX_M:
    st.plotly_chart(V.build_code_tree(K.code_tree(r1.p, ev.TIE_KEY[gleichstand]), r1.p, r1.lens), width="stretch", key="code_tree")
    st.caption("Codebaum: Kante links = 0, rechts = 1; Blätter mit Symbol und Wahrscheinlichkeit, innere Knoten mit dem Hover-Gewicht.")
else:
    st.plotly_chart(V.build_length_chart(r1.p, r1.lens), width="stretch", key="code_lengths")
    st.caption(f"Bei m > {C.TREE_MAX_M} Symbolen wird kein Baum gezeichnet: Summe der Wahrscheinlichkeiten je Codewortlänge.")
_show(ev.verdict_code(r1))
other = _code(verteilung, int(m), next(x for x in C.GLEICHSTAND if x != gleichstand), int(seed))
st.markdown(
    "**Gleichstandsregel:** dieselbe Quelle mit beiden Regeln. Die mittlere Länge ist immer gleich; die Form des Baums unterscheidet sich nur, wenn es beim Verschmelzen "
    + ("Gleichstände gibt und sie hier die Längen ändern." if r1.lens != other.lens else "keine Gleichstände gibt, die die Längen ändern (hier ist die Form gleich; ein Fall mit verschiedener Form steht oben im Handbeispiel).")
)
st.dataframe(
    [{"Regel": x.gleichstand, "L (Bit)": ev.de(x.L, 4), "längstes Codewort (Bit)": x.longest, "Varianz der Länge": ev.de(x.variance, 3)} for x in (r1, other)],
    hide_index=True, width="stretch",
)
sample = _sample(int(seed))
with st.expander("Stichprobe: zufällige Verteilungen (Dirichlet) und die Messlinie p_max + 0,0861"):
    st.caption(f"{C.SAMPLE_DRAWS} Ziehungen je Symbolzahl, Zufalls-Seed {int(seed)}. Spalten: Mittel und Größtwert von R, Zahl der Ziehungen mit R ≥ 1 und mit R > p_max + 0,0861.")
    st.dataframe(
        [{"m": s.m, "Ziehungen": s.draws, "Mittel R (Bit)": ev.de(s.mean_R, 4), "größtes R (Bit)": ev.de(s.max_R, 4), "R ≥ 1": s.over_one, "R > p_max + 0,0861": s.over_line} for s in sample],
        hide_index=True, width="stretch",
    )
    _show(ev.verdict_sample(sample))

st.markdown("---")

# --- Experiment 2 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 2: Zwei Symbole und Blockcodes")
st.caption("Einheit: Bit je Quellsymbol (Blocklänge k, 2^k Codewörter). Regler: q und k. Zwei unabhängige Symbole mit Wahrscheinlichkeiten q und 1 − q.")
rows2 = _blocks(float(q))
st.plotly_chart(V.build_block_chart(rows2, int(k_block)), width="stretch", key="block_chart")
_show(ev.verdict_blocks(float(q), int(k_block), rows2))
st.dataframe(
    [{"k": r["k"], "Codewörter 2^k": ev.de_int(r["words"]), "L_k je Block (Bit)": ev.de(r["L_block"], 4), "L_k / k (Bit je Quellsymbol)": ev.de(r["L_per"], 5),
      "R_k (Bit je Quellsymbol)": ev.de(r["R"], 5), "Schranke 1/k": ev.de(r["bound"], 5)} for r in rows2],
    hide_index=True, width="stretch",
)

st.markdown("---")

# --- Experiment 3 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 3: Welche einfache Regel gibt einen guten Suchbaum?")
st.caption("Einheit: erwartete besuchte Knoten je erfolgreicher Suche (Wurzel = 1). Mehraufwand = (Kosten − Optimum) / Optimum. Regler: Verteilung, Anordnung, n, Zufalls-Seed.")
with st.spinner("Rechnet das Knuth-DP und die drei Regeln für alle Ziehungen …"):
    res3, trees = _rules(verteilung, anordnung, int(n_such), int(seed))
for problem in ev.validate_rules(res3):
    st.error(problem)
summ3 = ev.rule_summary(res3)
st.plotly_chart(V.build_rules_chart(summ3), width="stretch", key="rules_chart")
_show(ev.verdict_rules(res3))
st.dataframe(
    [{"Regel": C.RULE_LABEL[r], "Mehraufwand Mittel": ev.pct(summ3[r]["mean"]), "Standardfehler (Prozentpunkte)": ev.de(100 * summ3[r]["se"], 2),
      "Median": ev.pct(summ3[r]["median"])} for r in C.REGELN],
    hide_index=True, width="stretch",
)
if trees:
    st.plotly_chart(V.build_bst_trees(res3.first_p, trees), width="stretch", key="bst_trees")
    st.caption("Die vier Bäume zur ersten Ziehung; Schlüssel in Schlüsselordnung von links nach rechts, Knotengröße nach Gewicht.")
else:
    st.caption(f"Baumbilder gibt es nur bis n = {C.TREE_MAX_N}.")
tables = _tables()
with st.expander("Eingefroren: n = 1023 (zu groß für den Live-Lauf)"):
    st.caption(f"Erzeuger: tools/huf_make_tables.py (Zufalls-Seed {tables['e3_n1023'][0]['seed']}). Mehraufwand Mittel (± Standardfehler in Prozentpunkten), Einheit besuchte Knoten.")
    st.dataframe(
        [{"Verteilung": r["verteilung"], "Anordnung": r["anordnung"], "Ziehungen": r["draws"],
          **{r_: (ev.pct(r["rules"][r_]["mean"]) + (f" (± {ev.de(100 * r['rules'][r_]['se'], 1)})" if r["draws"] > 1 else "")) for r_ in C.REGELN},
          "gierig billiger als gewicht": f"{ev.de(100 * r['gierig_vor_gewicht'], 0)} % der Ziehungen"} for r in tables["e3_n1023"]],
        hide_index=True, width="stretch",
    )

st.markdown("---")

# --- Experiment 4 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 4: Falle – ist die Entropie eine Untergrenze?")
st.caption("Optimum in **besuchten Knoten**, Entropie H in **Bit**: zwei verschiedene Einheiten. Für Codes ist H eine Untergrenze, für Suchbäume gilt nur max(1; H/log₂3) (eigene Herleitung). Dieselbe Quelle und Zufallsziehung wie Experiment 3.")
_show(ev.verdict_entropy(res3))
with st.spinner("Rechnet das Optimum für alle Zipf-Exponenten …"):
    grid = _grid(int(n_such), anordnung, int(seed))
st.plotly_chart(V.build_entropy_chart(grid), width="stretch", key="entropy_chart")
st.dataframe(
    [{"Verteilung": g["label"], "Ziehungen": g["draws"], "Optimum (Knoten)": ev.de(g["opt"], 2), "H (Bit)": ev.de(g["H"], 2), "max(1; H/log₂3)": ev.de(g["lb"], 2),
      "Optimum unter H": f"{g['under']} von {g['draws']}", "Optimum über H": f"{g['over']} von {g['draws']}", "davon mit H unter 1 Bit": g["over_h_below_1"]} for g in grid],
    hide_index=True, width="stretch",
)
st.markdown("**Von Hand, exakte Brüche** (Optimum aus allen Bäumen ausgewählt, im Test gegen Aufzählung geprüft):")
st.dataframe(
    [{"Gewichte": h["label"], "H (Bit)": ev.de(h["H"], 4), "H/log₂3": ev.de(h["log3"], 4), "max(1; H/log₂3)": ev.de(h["lb"], 4), "Optimum (Knoten)": ev.de(h["opt"], 4),
      "voll": ev.de(h["rules"]["voll"], 4), "gewicht": ev.de(h["rules"]["gewicht"], 4), "gierig": ev.de(h["rules"]["gierig"], 4)} for h in hand_rows],
    hide_index=True, width="stretch",
)
st.caption(
    "Mit H unter 1 Bit liegt das Optimum schon deshalb darüber, weil jede Suche mindestens einen Knoten besucht; (0,1; 0,7; 0,1; 0,1) zeigt es mit H über 1 Bit. "
    "Nicht zu verwechseln mit der Entropiegrenze der Demo gruppentest-demo: dort hat jede Messung zwei Ausgänge, hier hat jeder Knoten drei (<, =, >)."
)

st.markdown("---")

# --- Experiment 5 -----------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Experiment 5: Was kostet das Optimum?")
st.caption("Einheit: Kandidatenwurzeln (geprüfte Wurzeln je Teilintervall), nicht Zeit. Regler: Verteilung, Anordnung, n und Zufalls-Seed.")
with st.spinner("Rechnet das Knuth-DP …"):
    r5 = _dp(verteilung, anordnung, int(n_dp), int(seed))
d1, d2, d3 = st.columns(3)
d1.metric("Knuth-DP", ev.de_int(r5.steps))
d2.metric("kubisches DP (Formel n(n+1)(n+2)/6)", ev.de_int(r5.cubic))
d3.metric("Schranke Σ(2n − l)", ev.de_int(r5.bound))
st.plotly_chart(V.build_dp_chart(r5.steps, r5.cubic, r5.bound), width="stretch", key="dp_chart")
_show(ev.verdict_dp(r5))
if r5.cross_checked:
    st.caption("Für n ≤ 63 wurde das kubische DP ausgeführt (nicht nur gezählt): gleiche Kosten, gleiche Zahl von Kandidatenwurzeln wie die Formel.")
else:
    st.caption("Für n > 63 wird das kubische DP nur gezählt (Formel, in den Tests für n = 1 bis 30 durch Ausführen bestätigt), nicht ausgeführt.")

st.markdown("---")

# --- Absatz: Preis der Ordnung ------------------------------------------------------------------------------------------------------------

st.subheader("📎 Absatz: Der Preis der Ordnung")
st.markdown(ev.order_text(tables["ordnung"]))
with st.expander("Tabelle zum Absatz (eingefroren)"):
    st.caption("Einheit: Bit je Symbol. Aufschlag = optimaler alphabetischer Baum − Huffman-Code; Zufalls-Seed 7001; Erzeuger tools/huf_make_tables.py.")
    st.dataframe(
        [{"n": r["n"], "Verteilung": r["verteilung"], "Anordnung": r["anordnung"], "Ziehungen": r["draws"], "Huffman (Bit)": ev.de(r["huffman"], 4),
          "alphabetisch (Bit)": ev.de(r["alphabetisch"], 4), "Aufschlag (Bit)": ev.de(r["price"], 4), "Standardfehler": ev.de(r["se"], 4),
          "Anteil Aufschlag 0": ev.de(r["share_zero"], 2)} for r in tables["ordnung"]],
        hide_index=True, width="stretch",
    )

st.markdown("---")

# --- Grenzen ----------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(TX.LIMITS_MARKDOWN)

with st.expander("⚠️ Annahmen, Grenzen und bekannte Probleme"):
    st.markdown(TX.ASSUMPTIONS_MARKDOWN)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    # erklaerseite:lesehilfe:start (erzeugt von tools/set_demo_explainer.py (Website-Repo) aus tools/content/explainers/huffman-erklaert.json, nicht von Hand ändern)
    st.markdown(
        r"""
**Lesehilfe.** Gegeben sind Wahrscheinlichkeiten $p_1, \dots, p_m$ (oder Zugriffswahrscheinlichkeiten für $n$ Schlüssel in fester Ordnung). Gesucht sind ein Präfixcode mit kleinster mittlerer Länge (Huffman) bzw. ein binärer Suchbaum mit kleinster erwarteter Zahl besuchter Knoten (Knuth).

| Symbol | Bedeutung |
|---|---|
| $p_i$ | Wahrscheinlichkeit von Symbol bzw. Schlüssel $i$ (alle größer als 0, Summe 1) |
| $m$, $n$ | Zahl der Symbole des Codes bzw. der Schlüssel des Suchbaums |
| $\ell_i$ | Länge des Codeworts von Symbol $i$ in Bit |
| $L$, $H$, $R$ | mittlere Länge, Entropie und Redundanz $R = L - H$, alle in Bit je Symbol |
| $q$, $k$ | Wahrscheinlichkeit des seltenen von zwei Symbolen; Blocklänge |
| $H(q)$ | Entropie der Quelle mit den Wahrscheinlichkeiten $q$ und $1 - q$, in Bit je Quellsymbol |
| $L_k$, $R_k$ | mittlere Länge je Block und Redundanz je Quellsymbol des Blockcodes |
| $d_i$ | Tiefe von Schlüssel $i$ im Suchbaum (Wurzel = 1), gleich der Zahl besuchter Knoten |
| $e[i,j]$, $r$ | Kosten des besten Suchbaums auf den Schlüsseln $i..j$; $r$ ist die gewählte Wurzel |
| $\mathrm{root}[i,j]$ | beste Wurzel auf $i..j$ |
| $\ell$ in der Schranke der Kandidatenwurzeln | Länge des betrachteten Teilintervalls (Summationsindex, nicht die Codewortlänge $\ell_i$) |
| $c[i,j]$, $w_t$, $s$ | alphabetischer Baum: Kosten des besten Baums auf den Blättern $i..j$, Gewicht von Blatt $t$, Trennstelle |

[Schritt für Schritt erklärt, mit Herleitung und Literatur](https://sebastianhanisch.net/huffman-erklaert.html#fachleute)
        """
    )
    # erklaerseite:lesehilfe:end
    st.markdown(TX.MATH_INTRO_MARKDOWN)
    st.markdown("**Entropie, mittlere Länge und Redundanz** (Einheit Bit je Symbol):")
    st.markdown(r"""$$H = -\sum_{i=1}^{m} p_i \log_2 p_i$$""")
    st.markdown(r"""$$L = \sum_{i=1}^{m} p_i\,\ell_i, \qquad R = L - H$$""")
    st.markdown("**Kraft-Ungleichung:** Für jeden Präfixcode gilt")
    st.markdown(r"""$$\sum_{i=1}^{m} 2^{-\ell_i} \le 1$$""")
    st.markdown(
        "Der Huffman-Code (Huffman 1952) verschmilzt stets die zwei leichtesten Knoten und minimiert $L$ unter allen Präfixcodes. Die Shannon-Längen "
        r"$\lceil -\log_2 p_i \rceil$ erfüllen die Kraft-Ungleichung und haben $L < H + 1$; da Huffman nie schlechter ist, gilt $L < H + 1$ auch für ihn, und $H \le L$ folgt für jeden Präfixcode aus der Kraft- und der Gibbs-Ungleichung. Zusammen:"
    )
    st.markdown(r"""$$H \le L < H + 1$$""")
    st.markdown("**Blockcode** (zwei Symbole, Block aus $k$ Symbolen; einfache Herleitung, kein Literaturzitat): aus $L_k < kH + 1$ folgt")
    st.markdown(r"""$$R_k = \frac{L_k}{k} - H(q) < \frac{1}{k}$$""")
    st.markdown(r"""Zwei $k$-Blockcodes hintereinander geben einen Präfixcode für $2k$-Blöcke, also $L_{2k} \le 2 L_k$ und""")
    st.markdown(r"""$$R_{2k} \le R_k$$""")
    st.markdown("Dagegen ist $R_k$ nicht monoton in $k$: der Übergang $k \\to k+1$ kann ansteigen (Experiment 2).")
    st.markdown("**Knuth-DP** (Knuth 1971; Kosten $e[i,j]$ in besuchten Knoten, $e[i,i-1] = 0$):")
    st.markdown(r"""$$e[i,j] = \min_{r}\bigl(e[i,r-1] + e[r+1,j]\bigr) + \sum_{t=i}^{j} p_t$$""")
    st.markdown(r"""Die Wurzelmonotonie begrenzt die Kandidaten auf $\mathrm{root}[i,j-1] \le r \le \mathrm{root}[i+1,j]$. Daraus folgt die Schranke der Kandidatenwurzeln""")
    st.markdown(r"""$$\sum_{u=2}^{n}(2n-u) \quad\text{gegen}\quad \frac{n(n+1)(n+2)}{6} \text{ im kubischen DP}$$""")
    st.markdown("Dabei ist $u$ die Länge des Teilintervalls (nicht zu verwechseln mit der Codewortlänge $\\ell_i$).")
    st.markdown(
        "**Untergrenze der Suchkosten (eigene Herleitung, nicht am Lehrbuch geprüft).** Der Suchweg zu Schlüssel $i$ (Zeichen $<$ oder $>$ je Knoten, am Ende $=$) ist ein Wort der Länge $d_i$ "
        "über dem Alphabet $\\{<, >, =\\}$; kein Wort ist Anfang eines anderen. Für diesen Präfixcode über drei Zeichen gilt die Kraft-Ungleichung"
    )
    st.markdown(r"""$$\sum_{i} 3^{-d_i} \le 1$$""")
    st.markdown("und mit der Gibbs-Ungleichung für die erwartete Zahl besuchter Knoten")
    st.markdown(r"""$$\sum_i p_i\, d_i \;\ge\; -\sum_i p_i \log_3 p_i = \frac{H}{\log_2 3}, \qquad \sum_i p_i\, d_i \ge 1$$""")
    st.markdown("**Alphabetischer Baum** (Blätter in fester Reihenfolge mit Gewichten $w_t$, Kosten = erwartete Blatttiefe in Bit):")
    st.markdown(r"""$$c[i,j] = \min_{i \le s < j}\bigl(c[i,s] + c[s+1,j]\bigr) + \sum_{t=i}^{j} w_t, \qquad c[i,i] = 0$$""")
    st.markdown(
        "**Literatur** (Lesestufe: K = Kurzfassung gelesen, G = aus dem Gedächtnis): D. A. Huffman (1952), A Method for the Construction of Minimum-Redundancy Codes (K); "
        "D. E. Knuth (1971), Optimum Binary Search Trees, Acta Informatica 1 (K); T. C. Hu und A. C. Tucker (1971) zum alphabetischen Baum (K); "
        "R. G. Gallager (1978), Variations on a Theme by Huffman, zur Schranke p_max + 0,086 (G, vor Nennung am Original zu prüfen)."
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
