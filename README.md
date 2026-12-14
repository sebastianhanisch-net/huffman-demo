# Huffman-Code und optimale Suchbäume – was die Entropie sagt und wo nicht – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-huffman-demo.streamlit.app/)** (Adresse `sebastianhanisch-huffman-demo`). Quellcode: [github.com/sebastianhanisch-net/huffman-demo](https://github.com/sebastianhanisch-net/huffman-demo).

Die Demo geht der Frage nach, was die **Entropie** über einen Baum sagt: Für einen **Präfixcode** (Huffman-Code) ist sie die Untergrenze der mittleren Codelänge, für einen **binären Suchbaum** nicht, weil dort in besuchten Knoten statt in Bit gezählt wird. Fünf Experimente und ein Absatz messen das an erfundenen Daten. Eine andere Demo wird hier nur beim Namen genannt: `gruppentest-demo` hat ebenfalls eine Entropiegrenze, aber mit zwei Ausgängen je Messung statt drei je Knoten.

## Warum dieses Problem

Ein Lager kennt (erfunden), wie oft jeder Artikel gebucht wird. Wie wenige Bit braucht ein Code für die Artikelnummern, und wie wenige Vergleiche braucht ein Suchbaum, der eine Artikelnummer findet? Beides sind Bäume mit Gewichten an den Blättern bzw. Knoten, und beide kennen eine Entropie-Zahl, die verführt: **H ≤ L < H + 1** gilt für Huffman, aber das Optimum eines Suchbaums liegt bei den gemessenen Zipf-Exponenten s ≤ 2 unter H, bei sehr schiefen Gewichten (s = 3, 4) darüber. Die Demo zeigt, wo das Lehrbuchwissen gilt, wo es nur in einer anderen Einheit gilt und welche einfache Regel zum Bau eines Suchbaums wo gut ist.

## Modell

* **Code:** m Symbole mit Wahrscheinlichkeiten p_i > 0, Summe 1. Huffman verschmilzt immer die zwei leichtesten Knoten. L = Σ p_i·ℓ_i, H = −Σ p_i·log₂ p_i, Redundanz R = L − H, alles in **Bit je Symbol**.
* **Blockcode (Experiment 2):** zwei Symbole mit q und 1 − q, Huffman über Blöcken von k Symbolen (2^k Codewörter), R_k in **Bit je Quellsymbol**.
* **Suchbaum (Experimente 3 bis 5):** n Schlüssel in fester Ordnung mit Zugriffswahrscheinlichkeiten, nur erfolgreiche Suchen, ein Dreiwegevergleich (<, =, >) je Knoten. **Zählweise der Bäume:** binäre Suchbäume auf n Schlüsseln in fester Ordnung (132 Bäume für n = 6, 1430 für n = 8). Kosten in **besuchten Knoten** (Wurzel = 1), Aufwand in **Kandidatenwurzeln** des Dynamischen Programms.
* **Untergrenze (eigene Herleitung, nicht am Lehrbuch geprüft):** Suchwege samt Endzeichen „=“ bilden einen Präfixcode über drei Zeichen, daraus folgen Kosten ≥ H/log₂3 und Kosten ≥ 1.
* Formeln stehen im 📐-Expander der App, je Display-Gleichung ein `$$`-Block. Diese Demo erzeugt keine zufälligen Baumformen; zufällig sind nur die Gewichte (Dirichlet) und ihre Anordnung auf die Schlüssel.

## Methodik

* **Experiment 1:** Huffman-Code für Zipf-, gleichverteilte oder Dirichlet-Gewichte (Zipf-Exponenten 0,5 bis 4); Gleichstandsregel „älteres zuerst“ gegen „neueres zuerst“; Stichprobe von 2000 Dirichlet-Verteilungen mit der Messlinie p_max + 0,0861.
* **Experiment 2:** Blockcodes für zwei Symbole, k = 1 bis 14, mit den gesicherten Eigenschaften R_k < 1/k und R_2k ≤ R_k und der **nicht** gesicherten Monotonie in k.
* **Experiment 3:** optimaler Suchbaum (Knuth-DP mit Wurzelmonotonie) gegen drei einfache Regeln der Wurzelwahl: „voll“ (Schlüsselmitte), „gewicht“ (Gewichtsmedian, in der Literatur Bisection) und „gierig“ (häufigster Schlüssel, in der Literatur Root-max). Mittelwert und Standardfehler über feste Ziehungszahlen je n (Ziehungen sind kein Regler, siehe unten); n = 1023 eingefroren.
* **Experiment 4:** Optimum gegen H und gegen max(1; H/log₂3) für alle Zipf-Exponenten; vier Handinstanzen in exakten Brüchen.
* **Experiment 5:** Zahl der Kandidatenwurzeln im Knuth-DP gegen das kubische DP (n(n+1)(n+2)/6, für n ≤ 63 ausgeführt und gezählt, sonst per Formel) und gegen die Schranke Σ(2n − l).
* **Absatz „Preis der Ordnung“:** optimaler alphabetischer Baum (kubisches DP) gegen Huffman, eingefroren.
* Zufall: SplitMix64 mit eigenem Strom je Experiment (`seed·16 + Strom`), Zufalls-Seed 35 als Standard. Zipf-Exponenten sind Vielfache von 0,5 (Potenzen nur ganzzahlig und Quadratwurzel), Summen laufen von links nach rechts: Gewichte, Zufallsstrom und Schrittzahlen sind auf Windows und Linux bitgleich gebaut (Linux prüft die CI); die Entropie H nutzt `math.log2` der C-Bibliothek und wird nur auf 4 Stellen verglichen.

## Befunde (gemessen, keine Behauptungen)

Alle Werte mit dem Standard-Zufalls-Seed 35, wenn nicht anders genannt. `tests/test_claims.py` rechnet die Messwerte dieses Abschnitts neu und vergleicht sie mit dem Wortlaut; die Sammelprüfung am Ende der Datei erfasst nur Dezimalzahlen und Zahlen mit Tausenderpunkt, ganze Zahlen ohne Dezimalstellen (z. B. Ziehungszahlen) nicht. Die Einheit steht in jeder Zeile.

| Frage | Befund |
|---|---|
| Redundanz des Huffman-Codes bei Zipf s = 1, m = 1024 (Bit je Symbol) | H = 7,5106, L = 7,5370, R = 0,0263, p_max = 0,1332 |
| Bei Zipf s = 3, m = 1024 | H = 0,9789, L = 1,3345, R = 0,3557, p_max = 0,8319 |
| Zweierpotenz | gleichverteilt, m = 16: R = 0 (alle Wahrscheinlichkeiten Zweierpotenzen) |
| Gleichstandsregel am Handbeispiel (0,4; 0,2; 0,2; 0,1; 0,1) | beide Regeln L = 2,2; Längen (2, 2, 2, 3, 3) gegen (1, 2, 3, 4, 4); Varianz 0,16 gegen 1,36 |
| Dirichlet-Stichprobe, 2000 Verteilungen (m = 3, 8, 32, 128) | R ≥ 1 in 0, R über p_max + 0,0861 in 0; größtes R = 0,8187 (m = 3). Zufalls-Seeds 0 bis 4: ebenfalls 0 und 0. Stichprobe, keine Suche nach engen Fällen |
| Zwei Symbole, q = 0,1 (Bit je Quellsymbol) | R₆ = 0,00116, R₇ = 0,00535: Anstieg beim Übergang 6 → 7; Anstiege beim Übergang k → k + 1 für k = 6, 7, 9, 12, 13 (k + 1 ≤ 14) |
| Zwei Symbole, q = 0,0001 | R₁ = 0,99853, R₂ = 0,49868: ohne Blöcke geht fast das ganze Bit verloren |
| Gesicherte Blockeigenschaften | R_k < 1/k für alle k ≤ 14 und R_2k ≤ R_k für alle k ≤ 7 (2k ≤ 14), jeweils für alle acht q der Auswahl |
| Regeln, Zipf s = 1 zufällig, n = 63, 200 Ziehungen (Mehraufwand gegen das Optimum, das im Mittel 3,656 Knoten kostet) | voll +38,5 % (± 0,6), gewicht +16,2 % (± 0,5), gierig +10,6 % (± 0,4); gierig billiger als gewicht in 70,5 % der Ziehungen, Abstand 5,6 ± 0,7 Prozentpunkte |
| Zipf s = 1 absteigend, n = 255 (eine Ziehung) | voll +30,8 %, gewicht +0,5 %, gierig +653,9 % |
| Zipf s = 2 zufällig, n = 255, 60 Ziehungen | voll +282,1 %, gewicht +22,4 %, gierig +1,1 % |
| Dirichlet, n = 255, 60 Ziehungen | voll +16,5 %, gewicht +9,9 %, gierig +24,2 % (gierig billiger als gewicht in 5,0 % der Ziehungen) |
| Gleichverteilt, n = 63 (2^6 − 1) | alle drei Regeln 0 % Mehraufwand |
| n = 1023, eingefroren (Zufalls-Seed 8002), Zipf s = 1 absteigend | voll +35,8 %, gewicht +0,8 %, gierig +1915,1 % |
| n = 1023, Zipf s = 1 zufällig, 10 Ziehungen | voll +58,5 % (± 1,5), gewicht +19,4 % (± 1,3), gierig +15,8 % (± 1,5); gierig billiger als gewicht in 80 % der Ziehungen |
| n = 1023, Zipf s = 2 zufällig, 10 Ziehungen | voll +401,1 % (± 10,9), gewicht +27,3 % (± 5,9), gierig +1,1 % (± 0,3); gierig billiger als gewicht in 100 % der Ziehungen |
| n = 1023, Dirichlet, 10 Ziehungen | voll +13,7 % (± 0,2), gewicht +7,8 % (± 0,2), gierig +25,4 % (± 2,2); gierig billiger als gewicht in 0 % der Ziehungen |
| Entropie als Untergrenze? Zipf s = 0,5 bis 2 (n = 15, 63, 255; zufällig und absteigend) | Optimum unter H in jeder Ziehung |
| Zipf s = 3 und 4 (dieselben Zellen) | Optimum über H in jeder Ziehung, und in jeder dieser Ziehungen ist H < 1 Bit (H = 0,98 bzw. 0,48 bei n = 63): der Befund folgt aus Kosten ≥ 1, nicht aus der Schiefe allein |
| Handinstanz (1; 1; 1; 3; 6; 8) / 20 | Optimum 1,95 Knoten unter H = 2,1087 Bit; H/log₂3 = 1,3304; Regeln voll 2,55, gewicht 2,00, gierig 2,15 |
| Handinstanzen mit H über 1 Bit | (0,1; 0,7; 0,1; 0,1): Optimum 1,40 über H = 1,3568; (0,05; 0,05; 0,8; 0,05; 0,05): 1,30 über H = 1,1219 |
| Untergrenze max(1; H/log₂3) | in keiner Ziehung der Tabellen und an keinem der aufgezählten Bäume (n ≤ 8) verletzt |
| Aufwand, Zipf s = 1 absteigend (Kandidatenwurzeln) | n = 15: 224 gegen 680 (Faktor 3,0); n = 63: 4.359 gegen 43.680 (Faktor 10); n = 255: 73.552 gegen 2.796.160 (Faktor 38); n = 1023: 1.201.475 gegen 178.956.800 (Faktor 149); Schranke bei n = 1023: 1.567.237 |
| Preis der Ordnung, von Hand (1; 3; 3; 1) / 8 (Bit je Symbol) | Huffman 15/8 = 1,875, alphabetisch 2 |
| Preis der Ordnung, Zipf s = 1, n = 64 (Eingefroren, Zufalls-Seed 7001) | absteigend 0,0000, aufsteigend 0,0000, berg 0,0347, wechsel 0,3312, zufällig 0,1204 (± 0,0047, 100 Ziehungen) |

## Befunde und Korrekturen

Abweichungen von einer Vorab-Planung, die Erwartungen und Messwerte vor dem Bau der Demo festhielt (im Folgenden „der Plan“); alles wurde neu gemessen, mit anderem Generator, auf Windows und Linux:

* **Experiment 5 des Plans entfällt als Experiment** und ist der Absatz „Preis der Ordnung“ (Entscheidung der Planung vor dem Bau; der Plan selbst sah noch ein Experiment vor). Die Experimente sind dadurch neu nummeriert: 1 Redundanz, 2 Zwei Symbole und Blöcke, 3 Welche Regel, 4 Entropie als Untergrenze, 5 Aufwand des Optimums.
* **Schrittzahl bei n = 1023:** der Plan nannte 1.201.474 Kandidatenwurzeln, gemessen sind 1.201.475. Ursache: ab Python 3.12 summiert `sum()` kompensiert; hier laufen alle Summen von links nach rechts in einer Schleife, damit die Zahl auf jeder Python-Version gleich ist. Die Aussage „Faktor 149“ bleibt.
* **Ziehungen sind kein Regler:** die Planung sah einen Regler für die Zahl der Ziehungen vor. Er wäre ohne Wirkung auf deterministische Zellen (Zipf absteigend: eine Ziehung genügt), darum sind die Ziehungen je n fest (15 → 300, 31 → 300, 63 → 200, 127 → 100, 255 → 60).
* **„+28 %“ für die Regel „gewicht“ hatte 10 Ziehungen.** Der Plan nannte den Wert ohne Zelle; gemeint ist n = 1023, Zipf s = 2 zufällig, 10 Ziehungen. Neu gemessen (anderer Generator, Zufalls-Seed 8002): +27,3 % mit Standardfehler 5,9 Prozentpunkten, „gierig“ +1,1 %. Genannt wird darum die Zelle mit ihren Ziehungen und dem Fehler, dazu die Zeile mit 60 Ziehungen bei n = 255 (+22,4 %).
* **Zipf s = 1 zufällig: „gierig“ liegt leicht vorn,** der Plan sagte „nicht für Zipf(1) zufällig“. Gemessen: billiger als „gewicht“ in 70,5 % der Ziehungen bei n = 63 (Abstand 5,6 ± 0,7 Prozentpunkte) und in 65,0 % bei n = 255 (Abstand 4,0 ± 1,1); bei n = 1023 (nur 10 Ziehungen) in 80 % mit einem Abstand von 3,6 Prozentpunkten bei Standardfehlern von rund 1,5: dort offen. Die Rangfolge ist eine Aussage je Verteilung und Anordnung: bei Zipf s = 1 absteigend ist „gewicht“ klar vorn und „gierig“ baut eine Kette (+653,9 % bei n = 255), bei Zipf s = 3 absteigend (n = 63) liegen „gewicht“ (+0,1 %) und „gierig“ (+2,7 %) beide nahe am Optimum, bei Dirichlet-Gewichten liegt „gewicht“ bei n = 127, 255 und 1023 vor „voll“ und „gierig“; für n = 15, 31 und 63 ist das hier nicht nachgerechnet.
* **Entropie-Falle schärfer gefasst:** „Optimum über H ab Zipf s ≥ 3“ ist in jeder gemessenen Zelle nur ein Randeffekt (H < 1 Bit und Kosten ≥ 1), kein Befund über die Schiefe. Das echte Gegenbeispiel mit H über 1 Bit sind die zwei Handinstanzen (Tabelle oben). Die Kernbotschaft beginnt darum mit der Untergrenze max(1; H/log₂3); „Optimum 5,73 bei H = 7,51“ (n = 1023, Zipf s = 1 zufällig) steht nur als Beispiel dahinter.
* **Gallager-Linie** p_max + 0,0861: der Plan zählte 0 von 8000 (R ≥ 1) und 0 von 8035 (Linie) in größeren Stichproben, hier sind es 2000 Ziehungen (500 je Symbolzahl), Ergebnis gleich: 0 und 0. Das ist eine Messlinie aus dem Gedächtnis (Lesestufe G) in einer Stichprobe, keine Suche nach engen Fällen und kein Beleg des Satzes.
* **Absatz „Preis der Ordnung“:** der Plan nannte „zufällig +0,115“ (n = 64); neu gemessen +0,1204 ± 0,0047 mit anderem Generator, „wechsel“ +0,3312 (Plan 0,331). Der Fall „berg“ (+0,0347) ist ergänzt; „absteigend oder aufsteigend: 0“ gilt nur für die gemessenen Zellen (Zipf s = 1 und gleichverteilt), nicht für die Anordnung allgemein.
* **Gestrichen:** die Kante zu einem Vorgängerstück der Reihe (Plan: B1 → B5) und die Messung „34 von 50 Werten von q“ (nicht neu gemessen, nicht übernommen). Verweise auf andere Demos der Reihe nur beim Namen.
* **Zwischenbefund beim Bau:** die Gleichstandsregeln ändern bei Zipf-Gewichten in Gleitkomma die Form nicht (es gibt keine exakten Gleichstände), nur das Handbeispiel und gleichverteilte Gewichte zeigen sie.

## Ehrliche Grenzen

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

## Verifikation

Die Suite hat 251 Tests (`pytest tests`).

- **Kern gegen Handrechnung:** Huffman (0,40; 0,25; 0,15; 0,12; 0,08) in Brüchen (Längen 1, 2, 3, 4, 4, L = 2,15), Suchbaum (1; 1; 1; 3; 6; 8)/20 mit vier verschiedenen Kosten, (1; 3; 3; 1)/8 (Huffman 15/8, alphabetisch 2) (`tests/test_codes.py`, `tests/test_bst.py`, `tests/test_alphabetic.py`).
- **Orakel:** Huffman gegen die Aufzählung aller Längenvektoren mit Kraft-Ungleichung (m ≤ 6); Suchbaum gegen die Aufzählung aller binären Suchbäume (n ≤ 8, Catalan-Zahlen) in exakten Brüchen; die drei Regeln gegen eine langsame Suche; alphabetischer Baum gegen die Aufzählung (n ≤ 8) (`tests/test_oracle_huffman.py`, `tests/test_oracle_suchbaum.py`, `tests/test_alphabetic.py`).
- **Verdikte** an von Hand gesetzten Werten, jeder Zweig und jede genannte Zahl (`tests/test_verdicts.py`); Randfälle m = 1, n = 1, n = 2, p = 0, Gleichstände (`tests/test_edge_cases.py`).
- **Zahlen dieser README:** `tests/test_claims.py` rechnet die Messwerte der Befunde neu (Dezimalzahlen und Zahlen mit Tausenderpunkt zusätzlich per Sammelprüfung auf ihr Vorkommen in der Testdatei), die eingefrorenen Tabellen werden mit `tools/huf_make_tables.py --check` neu berechnet und verglichen.
- **Presets und Layout:** vollständig, innerhalb der Reglergrenzen, jeder Regler in `SETTING_SPECS`, Schnellstart oben in der Seitenleiste, jede Änderung hebt die Markierung auf (`tests/test_presets.py`, `tests/test_layout.py`).
- **Oberfläche:** AppTest-Rauchtest (jeder Button, jeder Regler an den Grenzen, jede Auswahl, Eckfälle), Footer, Laufzeit-Importe, Aktualisierung der Hilfsmodule (`tests/test_app.py`, `tests/test_footer.py`, `tests/test_runtime_imports.py`, `tests/test_modul_frisch.py`).
- **Zufall:** `huf_rng.py` ist eine Kopie der Vorlage mit gespeichertem Hash (`tests/test_scenario.py`).

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App |
| `modul_frisch.py` | lädt geänderte Hilfsmodule nach einem Update neu |
| `huf_alphabetic.py` | alphabetischer Baum (kubisches DP) für den Absatz „Preis der Ordnung“ |
| `huf_blocks.py` | Blockcodes für zwei Symbole |
| `huf_bst.py` | Knuth-DP, kubisches DP, drei Regeln, Baumaufbau |
| `huf_codes.py` | Huffman-Verfahren, Entropie, Redundanz, Kraft-Summe |
| `huf_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets |
| `huf_evaluation.py` | Kennzahlen, Verdikte, Handinstanzen, Texte des Absatzes |
| `huf_layout.py` | Fester Kopf (Stylesheet) |
| `huf_presets.py` | Adresszeile, Presets, Zufalls-Seed-Button |
| `huf_rng.py` | SplitMix64 (Kopie der Vorlage, Hash im Test) |
| `huf_scenario.py` | Zipf-, Gleich- und Dirichlet-Gewichte, Anordnungen |
| `huf_tables.py` | eingefrorene Tabellen (n = 1023, Preis der Ordnung) |
| `huf_texts.py` | feste Texte der App |
| `huf_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `data/huf_tables.json` | die eingefrorenen Tabellen |
| `tools/huf_make_tables.py` | erzeugt oder prüft (`--check`) die Tabellen |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt) |
| `tests/` | Handrechnung, Orakel, Verdikte, Randfälle, Zahlen der README, Presets, Layout, AppTest, Footer, Importe |

## Bewusst nicht umgesetzt

* **Erfolglose Suchen** (Lücken zwischen den Schlüsseln) und Zweiwegevergleiche: sie ändern Kosten und Untergrenze.
* **Hu-Tucker-Verfahren** (O(n log n) für den alphabetischen Baum): das kubische DP liefert denselben Wert und genügt für die Tabelle.
* **Arithmetische Kodierung** und Kodierung mit unbekannter Verteilung.
* **Zeitmessung:** gezählt werden Kandidatenwurzeln, nicht Sekunden.
* **Regler für die Zahl der Ziehungen** (siehe „Befunde und Korrekturen“).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Tabellen prüfen: `python tools/huf_make_tables.py --check`.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
