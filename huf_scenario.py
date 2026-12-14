"""Quellen und Gewichte (alle Daten erfunden): Zipf-, Gleich- und Dirichlet-Verteilungen und ihre Anordnung auf die Schlüssel.

Zipf-Exponenten sind Vielfache von 0,5 (s2 = 2 s): Die Gewichte brauchen dann nur ganzzahlige Potenzen und eine Quadratwurzel (nach IEEE 754 exakt gerundet),
nie das pow() der C-Bibliothek, das unter Windows und Linux in der letzten Binärstelle abweichen kann. Summen laufen von links nach rechts in einer Schleife
(nicht über sum(): dessen Summationsweg hat sich zwischen Python-Versionen geändert)."""

import math

import huf_constants as C
from huf_rng import SplitMix64


def plain_sum(values):
    """Summe von links nach rechts, in genau dieser Reihenfolge (Gleichstände und Schrittzahlen hängen an ihr)."""
    total = 0.0
    for v in values:
        total += v
    return total


def _zipf_denominator(i: int, s2: int) -> float:
    base = float(i ** (s2 // 2))
    return base * math.sqrt(i) if s2 % 2 else base


def zipf_probs(n: int, s2: int) -> list:
    """Zipf-Gewichte p_i ~ 1 / i^s mit s = s2 / 2, normiert, absteigend in i."""
    if n < 1:
        raise ValueError("n >= 1")
    w = [1.0 / _zipf_denominator(i, s2) for i in range(1, n + 1)]
    t = plain_sum(w)
    return [x / t for x in w]


def uniform_probs(n: int) -> list:
    if n < 1:
        raise ValueError("n >= 1")
    return [1.0 / n] * n


def dirichlet_probs(n: int, rng: SplitMix64) -> list:
    """Dirichlet(1, ..., 1): gleichverteilt auf dem Simplex, als Abstände von n - 1 sortierten Gleichverteilten (kein Logarithmus nötig).
    Gewichte gleich 0 werden verworfen und neu gezogen (Wahrscheinlichkeit praktisch 0)."""
    if n < 1:
        raise ValueError("n >= 1")
    while True:
        u = sorted(rng.random() for _ in range(n - 1))
        pts = [0.0] + u + [1.0]
        p = [pts[i + 1] - pts[i] for i in range(n)]
        if min(p) > 0.0:
            return p


def make_probs(verteilung: str, n: int, anordnung: str, rng: SplitMix64) -> list:
    """Gewichte der gewählten Verteilung in der gewählten Anordnung auf die Schlüssel 1..n.
    absteigend: größtes Gewicht beim kleinsten Schlüssel; zufällig: Fisher-Yates-Mischung mit dem übergebenen Generator."""
    if verteilung in C.ZIPF_S2:
        p = zipf_probs(n, C.ZIPF_S2[verteilung])
    elif verteilung == "gleichverteilt":
        p = uniform_probs(n)
    elif verteilung == "Dirichlet (zufällig)":
        p = sorted(dirichlet_probs(n, rng), reverse=True)
    else:
        raise ValueError(f"unbekannte Verteilung: {verteilung}")
    if anordnung == "zufällig":
        rng.shuffle(p)
    elif anordnung != "absteigend":
        raise ValueError(f"unbekannte Anordnung: {anordnung}")
    return p


def is_deterministic(verteilung: str, anordnung: str) -> bool:
    """True, wenn die Gewichte nicht vom Zufall abhängen (Zipf oder gleichverteilt, absteigend): eine Ziehung genügt."""
    return anordnung == "absteigend" and verteilung != "Dirichlet (zufällig)"


def stream_seed(seed: int, stream: int) -> int:
    """Eigener Zufallsstrom je Experiment aus dem gemeinsamen Zufalls-Seed der Seitenleiste (getrennte Ströme: nie derselbe Anfang)."""
    return seed * 16 + stream


def order_weights(w_desc: list, how: str, rng: SplitMix64) -> list:
    """Anordnungen für den „Preis der Ordnung“ (Absatz): w_desc absteigend sortiert.
    absteigend, aufsteigend, wechsel (größtes, kleinstes, zweitgrößtes, ...), berg (unimodal, größte in der Mitte), zufällig."""
    q = list(w_desc)
    if how == "absteigend":
        return q
    if how == "aufsteigend":
        return q[::-1]
    if how == "zufällig":
        rng.shuffle(q)
        return q
    if how == "wechsel":
        out, lo, hi = [], 0, len(q) - 1
        while lo <= hi:
            out.append(q[lo])
            lo += 1
            if lo <= hi:
                out.append(q[hi])
                hi -= 1
        return out
    if how == "berg":
        left, right = [], []
        for i, x in enumerate(q):
            (left if i % 2 else right).append(x)
        return left[::-1] + right
    raise ValueError(how)
