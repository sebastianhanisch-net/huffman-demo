"""Texte: der Abschnitt „Annahmen, Grenzen und bekannte Probleme“ steht in App und README gleich; Wortregeln; die Zahlen der festen Texte."""

import re
from pathlib import Path

import huf_constants as C
import huf_texts as TX

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text(encoding="utf-8")
SOURCES = {p.name: p.read_text(encoding="utf-8") for p in list(ROOT.glob("*.py")) + [ROOT / "README.md"]}
VERBOTEN = ("trägt", "tragen", "Schwanz", "Saatwert", "Random-Seed", "Seed:")


def test_assumptions_block_is_identical_in_app_and_readme():
    block = TX.ASSUMPTIONS_MARKDOWN.strip()
    assert block in README


def test_forbidden_words_are_absent_everywhere():
    for name, text in SOURCES.items():
        for word in VERBOTEN:
            assert word not in text.replace("Zufalls-Seed:", ""), (name, word)


def test_seed_is_always_called_zufalls_seed():
    for name in ("README.md", "app.py", "huf_texts.py", "huf_evaluation.py", "huf_presets.py", "huf_constants.py"):
        for m in re.finditer(r"(?<!Zufalls-)\bSeeds?\b", SOURCES[name]):
            raise AssertionError((name, SOURCES[name][max(0, m.start() - 30): m.end() + 10]))


def test_umlauts_are_real():
    for name in ("README.md", "app.py", "huf_texts.py", "huf_evaluation.py", "huf_constants.py", "huf_visualization.py"):
        text = SOURCES[name].replace("baeume-struktur", "")
        for bad in ("fuer ", "ueber ", "Ueber", "waehl", "moeglich", "Baeume", "groesse", "Groesse"):
            assert bad not in text, (name, bad)


def test_repo_and_app_addresses_in_the_readme():
    assert "github.com/sebastianhanisch-net/huffman-demo" in README
    assert "sebastianhanisch-huffman-demo" in README
    assert "github.com/sebastian-hanisch" not in README


def test_other_demos_are_named_not_linked_and_no_planned_words():
    assert "gruppentest-demo" in README and "streamlit.app/" in README
    assert "gruppentest-demo.streamlit" not in README and "github.com/sebastianhanisch-net/gruppentest" not in README
    for word in ("geplant", "demnächst", "folgt bald", "kommt noch", "in Vorbereitung"):
        assert word not in README, word


def test_fixed_texts_numbers_are_the_constants():
    assert f"{str(C.GALLAGER_C).replace('.', ',')}" in TX.LIMITS_MARKDOWN
    assert "Bisection" in TX.HOW_MARKDOWN and "Root-max" in TX.HOW_MARKDOWN
