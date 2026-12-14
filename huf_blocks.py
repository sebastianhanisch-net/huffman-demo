"""Blockcodes für zwei Symbole: Huffman-Code über Blöcke von k Quellsymbolen (Einheit: Bit je Quellsymbol; Zahl der Codewörter 2^k).

Zwei Symbole mit Wahrscheinlichkeiten q und 1 - q, unabhängig gezogen. Ein Block mit j seltenen Symbolen hat die Wahrscheinlichkeit q^j (1-q)^(k-j) und kommt
C(k, j)-mal vor. Potenzen werden durch wiederholte Multiplikation gebildet (nicht pow() der C-Bibliothek), damit die Werte auf jeder Plattform bitgleich sind."""

from math import comb

from huf_codes import binary_entropy, huffman_lengths, mean_length


def ipow(x, e: int):
    """x hoch e (e >= 0) durch binäres Potenzieren; mit Brüchen exakt."""
    if e < 0:
        raise ValueError("e >= 0")
    result = 1 + 0 * x
    base = x
    while e:
        if e & 1:
            result = result * base
        base = base * base
        e >>= 1
    return result


def block_probs(q, k: int) -> list:
    """Wahrscheinlichkeiten aller 2^k Blöcke (gruppiert nach der Zahl j der seltenen Symbole: j = 0 zuerst, jeweils C(k, j) gleiche Werte)."""
    if k < 1:
        raise ValueError("k >= 1")
    if not 0 < q < 1:
        raise ValueError("0 < q < 1")
    out = []
    for j in range(k + 1):
        out.extend([ipow(q, j) * ipow(1 - q, k - j)] * comb(k, j))
    return out


def block_length(q, k: int, ties: str = "alt"):
    """Mittlere Länge L_k des Huffman-Codes über Blöcken der Länge k, in Bit je Block."""
    probs = block_probs(q, k)
    return mean_length(probs, huffman_lengths(probs, ties))


def block_redundancy(q, k: int, ties: str = "alt") -> float:
    """R_k = L_k / k - H(q) in Bit je Quellsymbol."""
    return float(block_length(q, k, ties)) / k - binary_entropy(float(q))


def block_table(q: float, kmax: int) -> list:
    """Zeilen k = 1..kmax: Codewörter 2^k, L_k je Block, L_k / k, R_k, Schranke 1 / k."""
    h = binary_entropy(q)
    rows = []
    for k in range(1, kmax + 1):
        lk = float(block_length(q, k))
        rows.append({"k": k, "words": 1 << k, "L_block": lk, "L_per": lk / k, "R": lk / k - h, "bound": 1.0 / k})
    return rows


def rises(rows: list) -> list:
    """Alle k mit R_(k+1) > R_k (Anstieg beim Übergang k -> k+1) innerhalb der Zeilen."""
    return [rows[i]["k"] for i in range(len(rows) - 1) if rows[i + 1]["R"] > rows[i]["R"]]
