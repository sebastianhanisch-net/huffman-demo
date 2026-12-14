"""Gewichte und Zufall: Zipf-Handwerte, Normierung, Anordnungen, getrennte Zufallsströme, Kopie des SplitMix64 (Hash)."""

import hashlib
from pathlib import Path

import pytest

import huf_constants as C
import huf_scenario as S
from huf_rng import SplitMix64

ROOT = Path(__file__).resolve().parent.parent
RNG_SHA256 = "d69b2b2fd67c1234cc0d79249676a662a2189d02803eea7d2edfb04b7a505a3f"
TEMPLATE = ROOT.parent / "sebastianhanisch-website" / "tools" / "templates" / "rng_splitmix64_exact.py"


def _normalised(path: Path) -> bytes:
    return path.read_bytes().replace(b"\r\n", b"\n")


def test_rng_copy_is_the_stored_template_version():
    assert hashlib.sha256(_normalised(ROOT / "huf_rng.py")).hexdigest() == RNG_SHA256


def test_rng_copy_equals_the_template_if_it_is_there():
    if not TEMPLATE.exists():
        pytest.skip("Vorlage liegt in dieser Umgebung nicht vor")
    assert _normalised(ROOT / "huf_rng.py") == _normalised(TEMPLATE)


def test_rng_is_deterministic_and_in_range():
    a, b = SplitMix64(35), SplitMix64(35)
    xs = [a.random() for _ in range(5)]
    assert xs == [b.random() for _ in range(5)] and all(0.0 <= x < 1.0 for x in xs)
    assert SplitMix64(1).next_u64() != SplitMix64(2).next_u64()


def test_zipf_hand_values():
    """s = 1, n = 3: Gewichte 1, 1/2, 1/3, Summe 11/6: p = 6/11, 3/11, 2/11."""
    p = S.zipf_probs(3, 2)
    assert p == pytest.approx([6 / 11, 3 / 11, 2 / 11], abs=1e-15)
    q = S.zipf_probs(4, 4)          # s = 2: 1, 1/4, 1/9, 1/16
    assert q[1] / q[0] == pytest.approx(0.25, abs=1e-15) and q[3] / q[0] == pytest.approx(1 / 16, abs=1e-15)
    h = S.zipf_probs(3, 1)          # s = 0,5: 1, 1/sqrt(2), 1/sqrt(3)
    assert h[1] / h[0] == pytest.approx(2 ** -0.5, abs=1e-15)


@pytest.mark.parametrize("label", list(C.VERTEILUNGEN))
@pytest.mark.parametrize("n", [1, 2, 15, 63])
def test_every_distribution_is_positive_and_normalised(label, n):
    for how in C.ANORDNUNGEN:
        p = S.make_probs(label, n, how, SplitMix64(11))
        assert len(p) == n and min(p) > 0 and abs(sum(p) - 1.0) < 1e-12


def test_descending_arrangement_is_sorted_and_random_is_a_permutation():
    d = S.make_probs("Zipf s = 1", 31, "absteigend", SplitMix64(1))
    assert d == sorted(d, reverse=True)
    r = S.make_probs("Zipf s = 1", 31, "zufällig", SplitMix64(1))
    assert sorted(r) == sorted(d) and r != d


def test_dirichlet_depends_on_the_seed_only():
    a = S.make_probs("Dirichlet (zufällig)", 16, "zufällig", SplitMix64(5))
    assert a == S.make_probs("Dirichlet (zufällig)", 16, "zufällig", SplitMix64(5))
    assert a != S.make_probs("Dirichlet (zufällig)", 16, "zufällig", SplitMix64(6))


def test_is_deterministic():
    assert S.is_deterministic("Zipf s = 1", "absteigend") and S.is_deterministic("gleichverteilt", "absteigend")
    assert not S.is_deterministic("Zipf s = 1", "zufällig") and not S.is_deterministic("Dirichlet (zufällig)", "absteigend")


def test_streams_are_separate():
    assert len({S.stream_seed(35, s) for s in range(1, 7)}) == 6
    assert S.stream_seed(0, 1) != S.stream_seed(1, 1)


def test_order_weights_hand_values():
    w = [5, 4, 3, 2, 1]
    assert S.order_weights(w, "absteigend", None) == w
    assert S.order_weights(w, "aufsteigend", None) == [1, 2, 3, 4, 5]
    assert S.order_weights(w, "wechsel", None) == [5, 1, 4, 2, 3]
    berg = S.order_weights(w, "berg", None)
    assert sorted(berg) == [1, 2, 3, 4, 5] and berg.index(5) in (1, 2, 3)
    assert berg == sorted(berg[: berg.index(5) + 1]) + sorted(berg[berg.index(5) + 1:], reverse=True)


def test_unknown_names_are_rejected():
    with pytest.raises(ValueError):
        S.make_probs("Pareto", 5, "absteigend", SplitMix64(1))
    with pytest.raises(ValueError):
        S.make_probs("Zipf s = 1", 5, "sortiert", SplitMix64(1))
    with pytest.raises(ValueError):
        S.zipf_probs(0, 2)
