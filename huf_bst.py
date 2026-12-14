"""Optimale binäre Suchbäume (nur erfolgreiche Suchen) und drei einfache Wurzelregeln.

Einheit der Kosten: erwartete Zahl **besuchter Knoten** je erfolgreicher Suche (Wurzel = 1; ein Dreiwegevergleich <, =, > je Knoten). Das ist nicht „Bit“: Die
Einheit der Entropie ist eine andere (siehe huf_evaluation, Experiment 4). Schlüssel 0..n-1 in fester Reihenfolge, p[i] die Zugriffswahrscheinlichkeit.
Aufwand des Dynamischen Programms in **Kandidatenwurzeln** (geprüfte Wurzeln r je Teilintervall): eine eigene Einheit, nie mit Zeit oder Knoten vermischt.

Gleitkomma-Reihenfolge: `e[i][j] = best + (pre[j] - pre[i-1])`, Summen von links nach rechts. Sie ist festgeschrieben, weil die Gleichstände zwischen
Kandidatenwurzeln (und damit die Schrittzahlen) an der Reihenfolge der Rundungen hängen (tests/test_bst.py)."""

import bisect

RULES = ("voll", "gewicht", "gierig")


def prefix_sums(p) -> list:
    """pre[0] = 0, pre[i + 1] = p[0] + ... + p[i], von links nach rechts addiert."""
    pre = [0 * p[0]]
    for x in p:
        pre.append(pre[-1] + x)
    return pre


def knuth_dp(p):
    """Optimaler Suchbaum nach Knuth (1971) mit Wurzelmonotonie root[i][j-1] <= root[i][j] <= root[i+1][j]: Rückgabe (Kosten, root, Kandidatenwurzeln).
    Schlüssel 1-basiert in den Tabellen: root[i][j] ist die Wurzel (1..n) des besten Baums auf den Schlüsseln i..j. Bei Gleichstand gewinnt die kleinste Wurzel."""
    n = len(p)
    if n < 1:
        raise ValueError("n >= 1")
    pre = prefix_sums(p)
    zero = 0 * p[0]
    e = [[zero] * (n + 2) for _ in range(n + 2)]
    root = [[0] * (n + 2) for _ in range(n + 2)]
    steps = 0
    for i in range(1, n + 1):
        e[i][i] = p[i - 1]
        root[i][i] = i
    for length in range(2, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            lo, hi = root[i][j - 1], root[i + 1][j]
            if hi < lo:
                lo, hi = hi, lo
            best, br = None, lo
            for r in range(lo, hi + 1):
                steps += 1
                c = e[i][r - 1] + e[r + 1][j]
                if best is None or c < best:
                    best, br = c, r
            e[i][j] = best + (pre[j] - pre[i - 1])
            root[i][j] = br
    return e[1][n], root, steps


def cubic_dp(p):
    """Dasselbe DP ohne Wurzelmonotonie: alle Wurzeln r = i..j je Intervall; Rückgabe (Kosten, Kandidatenwurzeln). Nur als Gegenprobe und Zählung (n <= etwa 100)."""
    n = len(p)
    pre = prefix_sums(p)
    zero = 0 * p[0]
    e = [[zero] * (n + 2) for _ in range(n + 2)]
    steps = 0
    for length in range(1, n + 1):
        for i in range(1, n - length + 2):
            j = i + length - 1
            best = None
            for r in range(i, j + 1):
                steps += 1
                c = e[i][r - 1] + e[r + 1][j]
                if best is None or c < best:
                    best = c
            e[i][j] = best + (pre[j] - pre[i - 1])
    return e[1][n], steps


def cubic_steps(n: int) -> int:
    """Kandidatenwurzeln des kubischen DP: n (n + 1) (n + 2) / 6 (für n = 1..30 in den Tests gezählt)."""
    return n * (n + 1) * (n + 2) // 6


def knuth_step_bound(n: int) -> int:
    """Obergrenze der Kandidatenwurzeln des Knuth-DP: Summe über l = 2..n von (2n - l) (Teleskopsumme der Wurzelmonotonie)."""
    return sum(2 * n - length for length in range(2, n + 1))


def _q12(x):
    return round(x, 12) if isinstance(x, float) else x


def chooser_voll(p, pre):
    """Regel „voll“: Wurzel in der Schlüsselmitte (bei gerader Schlüsselzahl die linke der beiden mittleren)."""
    return lambda i, j: (i + j) // 2


def chooser_gewicht(p, pre):
    """Regel „gewicht“: Wurzel am Gewichtsmedian = kleinste Ungleichheit der Gewichtssummen links und rechts (auf 12 Stellen gerundet);
    Gleichstand: näher an der Schlüsselmitte, dann der kleinere Index. Suche per Bisektion über die Präfixsummen, geprüft werden drei Kandidaten."""
    def pick(i, j):
        if i == j:
            return i
        half = (pre[j + 1] - pre[i]) / 2.0
        r0 = bisect.bisect_left(pre, pre[i] + half, i + 1, j + 2) - 1
        r0 = min(max(r0, i), j)
        best, br = None, r0
        for c in (r0 - 1, r0, r0 + 1):
            if i <= c <= j:
                imb = abs((pre[c] - pre[i]) - (pre[j + 1] - pre[c + 1]))
                key = (_q12(imb), abs(2 * c - (i + j)), c)
                if best is None or key < best:
                    best, br = key, c
        return br
    return pick


def chooser_gierig(p, pre):
    """Regel „gierig“: das häufigste Gewicht des Intervalls wird Wurzel; Gleichstand: näher an der Schlüsselmitte, dann der kleinere Index
    („kleinster Index“ allein machte die Gleichverteilung zur Kette)."""
    def pick(i, j):
        top = max(p[i:j + 1])
        pos = p.index(top, i, j + 1)
        best, br = (abs(2 * pos - (i + j)), pos), pos
        while True:
            try:
                pos = p.index(top, pos + 1, j + 1)
            except ValueError:
                break
            key = (abs(2 * pos - (i + j)), pos)
            if key < best:
                best, br = key, pos
        return br
    return pick


CHOOSERS = {"voll": chooser_voll, "gewicht": chooser_gewicht, "gierig": chooser_gierig}


def chooser_optimal(root):
    """Wurzelwahl aus der Tabelle des Knuth-DP (0-basierte Schlüssel i..j)."""
    return lambda i, j: root[i + 1][j + 1] - 1


def tree_by_chooser(n: int, choose) -> list:
    """Baum, der durch rekursive Wurzelwahl entsteht: Liste (Schlüssel, Tiefe, Vater, Seite) in der Reihenfolge der Erzeugung; Tiefe der Wurzel = 1, Vater -1 bei der Wurzel."""
    nodes = []
    stack = [(0, n - 1, 1, -1, "")]
    while stack:
        i, j, depth, parent, side = stack.pop()
        if i > j:
            continue
        r = choose(i, j)
        nodes.append((r, depth, parent, side))
        stack.append((r + 1, j, depth + 1, r, "R"))
        stack.append((i, r - 1, depth + 1, r, "L"))
    return nodes


def cost_of_tree(p, nodes) -> float:
    """Erwartete besuchte Knoten: Summe p[Schlüssel] * Tiefe (Summe in der Reihenfolge der Knoten)."""
    total = 0 * p[0]
    for key, depth, _parent, _side in nodes:
        total += p[key] * depth
    return total


def rule_cost(p, rule: str):
    """Kosten (erwartete besuchte Knoten) des Baums der Regel „voll“, „gewicht“ oder „gierig“."""
    if rule not in CHOOSERS:
        raise ValueError(rule)
    pre = prefix_sums(p)
    return cost_of_tree(p, tree_by_chooser(len(p), CHOOSERS[rule](p, pre)))


def optimal_tree(p):
    """Optimaler Baum: Rückgabe (Kosten, Knoten, Kandidatenwurzeln)."""
    cost, root, steps = knuth_dp(p)
    return cost, tree_by_chooser(len(p), chooser_optimal(root)), steps


def tree_depths(nodes, n: int) -> list:
    """Tiefe (Wurzel = 1) je Schlüssel 0..n-1."""
    out = [0] * n
    for key, depth, _parent, _side in nodes:
        out[key] = depth
    return out
