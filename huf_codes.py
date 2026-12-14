"""Präfixcodes: Huffman-Verfahren, Codewortlängen, mittlere Länge, Entropie, Redundanz, Kraft-Summe (Einheit: Bit je Symbol = Kanten von der Wurzel zum Blatt).

Jede Funktion ist eine Einheit mit eigener Mini-Instanz in tests/test_codes.py. Die Wahrscheinlichkeiten dürfen Zahlen vom Typ float oder fractions.Fraction sein
(die Tests rechnen die Handbeispiele in exakten Brüchen). Gleichstand zweier gleich schwerer Knoten: „älteres zuerst“ (kleinere Nummer: Blätter vor inneren
Knoten, unter den Blättern der kleinere Index) oder „neueres zuerst“ (umgekehrt)."""

import heapq
import math
from fractions import Fraction

TIES = ("alt", "neu")


def check_probs(p, tol: float = 1e-9) -> None:
    """Abweisen: leere Liste, ein Gewicht <= 0 (p = 0 hat im Präfixcode kein Codewort) oder Summe ungleich 1 (Brüche: genau, Zahlen: Toleranz)."""
    if len(p) == 0:
        raise ValueError("mindestens ein Symbol")
    if any(x <= 0 for x in p):
        raise ValueError("alle Wahrscheinlichkeiten müssen größer als 0 sein")
    total = sum(p)
    if (isinstance(total, Fraction) and total != 1) or (not isinstance(total, Fraction) and abs(total - 1.0) > tol):
        raise ValueError(f"Summe der Wahrscheinlichkeiten ist {total}, nicht 1")


def entropy(p) -> float:
    """Entropie H = -sum p_i log2 p_i in Bit je Symbol (Summe von links nach rechts)."""
    h = 0.0
    for x in p:
        x = float(x)
        if x > 0.0:
            h -= x * math.log2(x)
    return h


def binary_entropy(q: float) -> float:
    """H(q) = -q log2 q - (1 - q) log2 (1 - q) für zwei Symbole."""
    return entropy([q, 1.0 - q])


def merge_steps(p, ties: str = "alt") -> list:
    """Huffman-Verschmelzungen: Liste (a, b, c); Knoten 0..m-1 sind die Symbole, m, m+1, ... die inneren Knoten. Es verschmelzen stets die zwei leichtesten Knoten."""
    if ties not in TIES:
        raise ValueError(ties)
    m = len(p)
    sgn = 1 if ties == "alt" else -1
    heap = [(p[i], sgn * i, i) for i in range(m)]
    heapq.heapify(heap)
    steps, nxt = [], m
    while len(heap) > 1:
        a = heapq.heappop(heap)
        b = heapq.heappop(heap)
        steps.append((a[2], b[2], nxt))
        heapq.heappush(heap, (a[0] + b[0], sgn * nxt, nxt))
        nxt += 1
    return steps


def lengths_from_steps(m: int, steps: list) -> list:
    """Tiefe jedes Symbols aus den Verschmelzungen (rückwärts von der Wurzel); m = 1 gibt die Länge 0 (kein Codewort nötig)."""
    depth = {steps[-1][2]: 0} if steps else {0: 0}
    for a, b, c in reversed(steps):
        depth[a] = depth[c] + 1
        depth[b] = depth[c] + 1
    return [depth[i] for i in range(m)]


def huffman_lengths(p, ties: str = "alt") -> list:
    """Codewortlängen des Huffman-Codes (Bit je Symbol)."""
    return lengths_from_steps(len(p), merge_steps(p, ties))


def mean_length(p, lens):
    """L = sum p_i l_i in Bit je Symbol (mit Brüchen als Eingabe ein Bruch)."""
    total = 0 * p[0]
    for pi, li in zip(p, lens):
        total += pi * li
    return total


def redundancy(p, lens) -> float:
    """R = L - H in Bit je Symbol."""
    return float(mean_length(p, lens)) - entropy(p)


def kraft_sum(lens) -> Fraction:
    """Summe von 2^-l_i als exakter Bruch: höchstens 1 für jeden Präfixcode, genau 1 beim vollständigen Baum."""
    top = max(lens)
    return Fraction(sum(1 << (top - li) for li in lens), 1 << top)


def length_variance(p, lens) -> float:
    """Varianz der Codewortlänge: sum p_i l_i^2 - L^2."""
    mean = float(mean_length(p, lens))
    return sum(float(pi) * li * li for pi, li in zip(p, lens)) - mean * mean


def shannon_lengths(p) -> list:
    """Shannon-Längen ceil(-log2 p_i): jede Verteilung bekommt damit einen Präfixcode mit H <= L < H + 1; der Huffman-Code ist nie schlechter."""
    return [math.ceil(-math.log2(float(x))) for x in p]


def code_tree(p, ties: str = "alt") -> dict:
    """Baum zum Zeichnen: Knoten 0..m-1 Symbole, danach innere Knoten; Rückgabe {'root', 'children': {knoten: (links, rechts)}, 'weight', 'lens'}.
    Links ist der zuerst gezogene (leichtere) Knoten."""
    steps = merge_steps(p, ties)
    weight = {i: p[i] for i in range(len(p))}
    children = {}
    for a, b, c in steps:
        children[c] = (a, b)
        weight[c] = weight[a] + weight[b]
    root = steps[-1][2] if steps else 0
    return {"root": root, "children": children, "weight": weight, "lens": lengths_from_steps(len(p), steps)}
