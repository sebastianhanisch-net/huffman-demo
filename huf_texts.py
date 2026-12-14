"""Feste Texte der App (ohne Messzahlen: jede Zahl, die ein Befund ist, wird in app.py aus der Rechnung gebildet und steht in tests/test_claims.py).
Der Abschnitt „Annahmen, Grenzen und bekannte Probleme“ steht wörtlich auch in der README; tests/test_texts.py vergleicht beide."""

INTRO_MARKDOWN = """
Zwei Fragen mit denselben Zahlen. Wie kurz wird ein **Präfixcode** für eine Quelle mit bekannten Symbolwahrscheinlichkeiten, und wie billig ein **binärer Suchbaum** für Schlüssel
mit bekannten Zugriffshäufigkeiten? Für Codes zieht die **Entropie** H die Grenze: der **Huffman-Code** liegt höchstens 1 Bit je Symbol darüber. Für Suchbäume gilt sie so nicht,
weil dort in **besuchten Knoten** statt in Bit gezählt wird; als Untergrenze nutzt die Demo H/log₂3 (eigene Herleitung, nicht am Lehrbuch geprüft). Fünf Experimente messen das; in den
gemessenen Fällen war keine der drei einfachen Regeln zum Bau eines Suchbaums bei jeder Anordnung gut, bei gleichverteilten Gewichten und n = 63 sind alle drei optimal.

**Anwendungsbeispiel (alle Daten erfunden):** Ein Lager kennt, wie oft jeder Artikel gebucht wird. Der Huffman-Code kodiert die Artikelnummern mit möglichst wenigen Bit; ein Suchbaum
findet eine Artikelnummer mit möglichst wenigen Vergleichsschritten. Die Demo ist eine Rechenübung, keine Beratung.

Eine Kurzfassung ohne Formeln öffnet „💬 In einfachen Worten“. Weiter unten: **🚧 Wo die Annahmen enden**, **⚠️ Annahmen, Grenzen und bekannte Probleme** und **📐 Mathematische Formulierung**.
"""

HOW_MARKDOWN = """
1. **Huffman-Verfahren:** Verschmelze immer die zwei leichtesten Knoten zu einem neuen Knoten mit der Summe ihrer Gewichte, bis ein Baum übrig ist. Die Tiefe eines Blatts ist die Länge
   seines Codeworts in Bit (Kante links = 0, rechts = 1). Mittlere Länge L = Σ pᵢ·lᵢ, **Redundanz** R = L − H.
2. **Optimaler Suchbaum (Knuth-DP):** Für jedes Teilintervall der Schlüssel die beste Wurzel wählen; die Wurzelmonotonie begrenzt die Kandidaten und spart gegenüber dem kubischen DP viel: bei n = 1023 (Zipf s = 1 absteigend) mehr als 99 % der Kandidatenwurzeln, bei n = 15 gut zwei Drittel.
   Kosten = erwartete Zahl **besuchter Knoten** je erfolgreicher Suche (Wurzel = 1).
3. **Drei einfache Regeln** für die Wurzelwahl je Teilintervall: „voll“ (Schlüsselmitte), „gewicht“ (Gewichtsmedian, in der Literatur Bisection) und „gierig“ (häufigster Schlüssel, in der Literatur Root-max).
4. **Warum die Einheiten zählen:** Bit je Symbol (Code), besuchte Knoten (Suchbaum) und Kandidatenwurzeln (Aufwand des DP) werden nie ineinander umgerechnet.
"""

LIMITS_MARKDOWN = """
| Annahme | Was passiert, wenn sie verletzt ist | Wo die Demo es zeigt |
|---|---|---|
| **Bekannte, unabhängige Verteilung, symbolweise Kodierung** | Huffman ist nur unter dieser Voraussetzung optimal. Mit Blöcken (Experiment 2) sinkt die Redundanz, aber nicht bei jedem Schritt k → k+1 und mit 2^k Codewörtern. Arithmetische Kodierung ist nicht umgesetzt. | Experiment 2 |
| **Eines von zwei Symbolen sehr selten** | Die Redundanz je Symbol kommt 1 Bit beliebig nahe, relativ zur Entropie ist sie dann riesig. | Experiment 2 (Preset „Zwei Symbole, eines selten“) |
| **Nur erfolgreiche Suchen, Dreiwegevergleich je Knoten** | Erfolglose Suchen (Lücken zwischen den Schlüsseln) und Zweiwegevergleiche ändern Kosten und Untergrenze; keine Suchbaumzahl hier gilt für sie. | Experimente 3 bis 5 |
| **Gewichte aus Zipf-, Gleich- und Dirichlet-Verteilung, absteigend oder zufällig angeordnet** | Die Rangfolge der drei Regeln hängt an Verteilung, Anordnung und Größe n; für andere Gewichtsfamilien ist nichts gemessen. | Experiment 3 |
| **H/log₂3 als Untergrenze der Suchkosten** | Eigene Herleitung, an allen Bäumen bis n = 8 (je n sechs zufällige Gewichtsvektoren) und an Stichproben geprüft, nicht am Lehrbuch. | Experiment 4 |
| **Aufwand in Kandidatenwurzeln** | Keine Zeitmessung: die Zeit hängt von Implementierung und Rechner ab. | Experiment 5 |
| **Linie p_max + 0,0861** | Nur eine Messlinie in einer Stichprobe, ihre Herkunft ist aus dem Gedächtnis belegt; keine Suche nach engen Fällen. | Experiment 1 |
"""

ASSUMPTIONS_MARKDOWN = """
**Annahmen**
* Alle Daten sind erfunden: Gewichte nach Zipf, gleichverteilt oder zufällig (Dirichlet), Zufallsgenerator SplitMix64 mit festem Zufalls-Seed.
* Die Symbole der Quelle sind unabhängig und ihre Wahrscheinlichkeiten bekannt; der Code kodiert Symbol für Symbol (Experiment 2: Blöcke gleichbleibender Länge).
* Suchbäume: Schlüssel in fester Ordnung, nur erfolgreiche Suchen, ein Dreiwegevergleich (<, =, >) je besuchtem Knoten.

**Grenzen**
* Gemessen sind die gezeigten Zellen (Verteilung, Anordnung, n); die Baumfamilie ist ein Regler, jedes Verdikt gilt nur für seine Zelle.
* Nicht umgesetzt: erfolglose Suchen, Hu-Tucker-Verfahren, arithmetische Kodierung, Zeitmessungen.
* Der alphabetische Baum (Absatz „Preis der Ordnung“) ist nur an Zipf s = 1, Zipf s = 2, Dirichlet und gleichverteilt gemessen.

**Bekannte Probleme und Unsicherheiten**
* Die Untergrenze H/log₂3 ist eine eigene Herleitung und nicht am Lehrbuch geprüft; die Linie p_max + 0,0861 stammt aus dem Gedächtnis (Lesestufe G).
* Die Namen „Bisection“ und „Root-max“ für zwei Regeln stammen aus einer Kurzfassung (Lesestufe K); die Gleichstandsregeln und die Umsetzung sind eigene.
* Die Anzeige auf dem Telefon und die Bedienung per Mausklick im Browser sind nicht mit einem echten Mausklick getestet (nur Streamlit-AppTest).
"""

MATH_INTRO_MARKDOWN = """
**Gegeben und gesucht.** Gegeben sind Wahrscheinlichkeiten p₁, …, p_m (oder Zugriffswahrscheinlichkeiten für n Schlüssel in fester Ordnung). Gesucht sind ein Präfixcode mit kleinster mittlerer Länge (Huffman) bzw. ein binärer Suchbaum mit
kleinster erwarteter Zahl besuchter Knoten (Knuth).

| Symbol | Bedeutung |
|---|---|
| $p_i$ | Wahrscheinlichkeit von Symbol bzw. Schlüssel $i$ (alle größer als 0, Summe 1) |
| $\\ell_i$ | Länge des Codeworts von Symbol $i$ in Bit |
| $L$, $H$, $R$ | mittlere Länge, Entropie und Redundanz $R = L - H$, alle in Bit je Symbol |
| $q$, $k$ | Wahrscheinlichkeit des seltenen von zwei Symbolen; Blocklänge |
| $L_k$, $R_k$ | mittlere Länge je Block und Redundanz je Quellsymbol des Blockcodes |
| $d_i$ | Tiefe von Schlüssel $i$ im Suchbaum (Wurzel = 1), gleich der Zahl besuchter Knoten |
| $e[i,j]$ | Kosten des besten Suchbaums auf den Schlüsseln $i..j$ |
| $\\mathrm{root}[i,j]$ | beste Wurzel auf $i..j$ |
| $m$, $n$ | Zahl der Symbole des Codes; Zahl der Schlüssel des Suchbaums |
| $H(q)$ | Entropie eines Symbols mit den Wahrscheinlichkeiten $q$ und $1-q$, in Bit |
| $r$ | Kandidat für die Wurzel eines Teilintervalls |
| $c[i,j]$, $w_t$, $s$ | Kosten des besten alphabetischen Baums auf den Blättern $i..j$; Gewicht von Blatt $t$; Trennstelle zwischen $s$ und $s+1$ |
| $u$ | Länge eines Teilintervalls der Schlüssel (in der Schranke der Kandidatenwurzeln) |
"""
