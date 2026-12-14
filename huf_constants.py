"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets.

Rechenaufwand am Regler-Maximum (DEMO-PLAYBOOK 1c), jeweils mit Zeitangabe aus der Messung im Bau (Bericht, README „Rechenzeit“):
* Experiment 1: ein Huffman-Lauf mit m <= 1024 Symbolen, O(m log m); dazu 2000 Dirichlet-Ziehungen mit m <= 128 (Stichprobentabelle).
* Experiment 2: Huffman-Läufe über 2^k Blöcke, k <= 14 (insgesamt rund 32.000 Blöcke), O(2^k * k).
* Experiment 3 und 4: Knuth-DP O(n^2) je Ziehung, n <= 255, Ziehungen je n in DRAWS (Kandidatenwurzeln höchstens 2n^2).
* Experiment 5: ein Knuth-DP mit n <= 1023 (Schranke 1.567.237 Kandidatenwurzeln); das kubische DP (n^3/6 = 178.956.800 Schritte) wird für n > 63 nur gezählt, für n <= 63 ausgeführt.
"""

# --- Quelle (gemeinsam für Experimente 1, 3, 4, 5) -----------------------------------------------------------------------------------------
# Zipf-Exponenten sind Vielfache von 0,5, damit die Gewichte ohne pow() der C-Bibliothek (Windows gegen Linux) rechenbar sind: s2 = 2 s.
VERTEILUNGEN = ("Zipf s = 0,5", "Zipf s = 1", "Zipf s = 1,5", "Zipf s = 2", "Zipf s = 3", "Zipf s = 4", "gleichverteilt", "Dirichlet (zufällig)")
ZIPF_S2 = {"Zipf s = 0,5": 1, "Zipf s = 1": 2, "Zipf s = 1,5": 3, "Zipf s = 2": 4, "Zipf s = 3": 6, "Zipf s = 4": 8}
DEFAULT_VERTEILUNG = "Zipf s = 1"
SEED_MAX, DEFAULT_SEED = 999999, 35

# --- Experiment 1: Huffman-Code ------------------------------------------------------------------------------------------------------------
M_MIN, M_MAX, DEFAULT_M = 2, 1024, 1024
TREE_MAX_M = 16                      # Codebaum nur bis m = 16 Symbole gezeichnet
GLEICHSTAND = ("älteres zuerst", "neueres zuerst")
DEFAULT_GLEICHSTAND = GLEICHSTAND[0]
GALLAGER_C = 0.0861                  # aufgerundet aus log2(2 log2(e) / e) = 0,0860713; Herkunft (Gallager 1978) nur Lesestufe G: hier nur als Messlinie
SAMPLE_SIZES = (3, 8, 32, 128)       # Dirichlet-Stichprobe: Symbolzahlen
SAMPLE_DRAWS = 500                   # Ziehungen je Symbolzahl (zusammen 2000)

# --- Experiment 2: zwei Symbole und Blöcke -----------------------------------------------------------------------------------------------
Q_OPTIONS = (0.0001, 0.001, 0.01, 0.05, 0.1, 0.2, 0.3, 0.5)
DEFAULT_Q = 0.1
K_MIN, K_MAX, DEFAULT_K = 1, 14, 6

# --- Experimente 3 und 4: Suchbaum -------------------------------------------------------------------------------------------------------
ANORDNUNGEN = ("absteigend", "zufällig")
DEFAULT_ANORDNUNG = "zufällig"
N_SUCH_OPTIONS = (15, 31, 63, 127, 255)          # alle 2^k - 1: die Gleichverteilung gibt dann allen drei Regeln das Optimum
DEFAULT_N_SUCH = 63
DRAWS = {15: 300, 31: 300, 63: 200, 127: 100, 255: 60}   # Ziehungen je n bei zufälliger Anordnung oder Dirichlet-Gewichten
GRID_DRAWS = {15: 50, 31: 50, 63: 40, 127: 20, 255: 10}   # Ziehungen je Zipf-Exponent in der Tabelle von Experiment 4
REGELN = ("voll", "gewicht", "gierig")
RULE_LABEL = {"voll": "voll (Schlüsselmitte)", "gewicht": "gewicht (Bisection)", "gierig": "gierig (Root-max)"}   # Knuths Heuristiken, nur dem Namen und der Idee nach
TREE_MAX_N = 31                                    # Baumbilder nur bis n = 31 Schlüssel

# --- Experiment 5: Aufwand des Optimums -----------------------------------------------------------------------------------------------
N_DP_OPTIONS = (15, 63, 255, 511, 1023)
DEFAULT_N_DP = 255

# Presets wirken auf jeden Regler; was ein Preset nicht nennt, bekommt den Standardwert (huf_presets.aktives_preset).
STANDARD = {
    "verteilung": DEFAULT_VERTEILUNG, "seed": DEFAULT_SEED, "m": DEFAULT_M, "gleichstand": DEFAULT_GLEICHSTAND,
    "q": DEFAULT_Q, "k_block": DEFAULT_K, "anordnung": DEFAULT_ANORDNUNG, "n_such": DEFAULT_N_SUCH, "n_dp": DEFAULT_N_DP,
}
PRESETS = {
    "Zipf-Artikel (Standard)": {},
    "Zweierpotenz (ohne Effekt)": {"verteilung": "gleichverteilt", "m": 16},
    "Zwei Symbole, eines selten": {"q": 0.0001, "k_block": 1},
    "Zipf absteigend (gierig-Falle)": {"anordnung": "absteigend", "n_such": 255, "n_dp": 1023},
    "Sehr schiefe Gewichte": {"verteilung": "Zipf s = 3", "anordnung": "absteigend"},
    "Zufällige Gewichte (Dirichlet)": {"verteilung": "Dirichlet (zufällig)", "m": 32, "n_such": 127},
}
PRESET_HELP = {
    "Zipf-Artikel (Standard)": "Häufigkeiten von Artikelnummern nach Zipf (s = 1), erfunden: 1024 Symbole für den Huffman-Code, 63 Schlüssel zufällig angeordnet für den Suchbaum.",
    "Zweierpotenz (ohne Effekt)": "Gleichverteilt, 16 Symbole (2^4): der Huffman-Code hat keine Redundanz; Suchbaum mit 63 Schlüsseln (2^6 - 1): alle drei einfachen Regeln sind optimal.",
    "Zwei Symbole, eines selten": "Zwei Symbole, eines mit Wahrscheinlichkeit 0,0001, ohne Blockbildung (k = 1): Der Huffman-Code gibt jedem Symbol 1 Bit und verschenkt fast das ganze Bit.",
    "Zipf absteigend (gierig-Falle)": "Zipf s = 1 mit absteigenden Gewichten in Schlüsselreihenfolge, 255 Schlüssel (Experimente 3 und 4) und 1023 Schlüssel (Experiment 5): „gierig“ baut eine Kette.",
    "Sehr schiefe Gewichte": "Zipf s = 3 absteigend: p_max ist groß; Huffman hat hohe Redundanz, und im Suchbaum liegt das Optimum über H, weil H unter 1 Bit liegt.",
    "Zufällige Gewichte (Dirichlet)": "Dirichlet-Gewichte (zufällig gezogen), 32 Symbole und 127 Schlüssel: hier ist „gewicht“ die beste einfache Regel.",
}

COLOR_PRIMARY = "#2F6B65"
COLOR_OTHER = "rgba(150,150,150,0.65)"
COLOR_LINE = "#4c78a8"
COLOR_WARN = "#c0504d"
COLOR_RULES = {"voll": "#9aa5b1", "gewicht": "#4c78a8", "gierig": "#e08a2c"}
