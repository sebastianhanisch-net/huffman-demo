"""Optimaler alphabetischer Baum (kubisches DP, Wert wie Hu-Tucker): die Blätter stehen in fester Reihenfolge und haben die Gewichte, Kosten = erwartete Kanten Wurzel-Blatt in **Bit je Symbol**.

Im Unterschied zum Suchbaum (huf_bst: Schlüssel an allen Knoten, Einheit „Knoten“) liegen die Symbole hier nur an den Blättern, die Reihenfolge der Blätter ist
vorgegeben. Kubisches DP; sein Wert gleicht dem des Hu-Tucker-Baums (Hu-Tucker selbst ist nicht implementiert; Lesestufe der Aussage siehe README)."""

from huf_bst import prefix_sums


def alphabetic_cost(w):
    """Kleinste erwartete Blatttiefe über alle Binärbäume mit den Blättern w[0], ..., w[n-1] in dieser Reihenfolge (Summe der Gewichte aller inneren Knoten)."""
    n = len(w)
    if n < 1:
        raise ValueError("n >= 1")
    if n == 1:
        return 0 * w[0]
    pre = prefix_sums(w)
    c = [[0 * w[0]] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            best = min(c[i][k] + c[k + 1][j] for k in range(i, j))
            c[i][j] = best + (pre[j + 1] - pre[i])
    return c[0][n - 1]
