"""End-to-end Smoke-Test über Streamlits AppTest: Standardeinstellungen, jeder Preset-Button, jeder Regler an seinen Grenzen und jede Auswahl,
dazu Eckfälle der Reglerkombinationen. Geprüft wird, dass kein Python-Fehler auftritt (insbesondere `StreamlitDuplicateElementId` bei Diagrammen ohne `key=`
und Fehler bei Reglern mit berechneten Grenzen) und dass kein Verdikt eine Fehlermeldung ist."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import huf_presets as P

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))  # unter Last (parallele Läufe) reichen 180 s nicht immer; Umgebungsvariable zum Anpassen
REGLER = ("slider", "number_input", "select_slider", "selectbox")


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _ok(at, what=""):
    assert not at.exception, (what, [str(e) for e in at.exception])
    assert not at.error, (what, [e.value for e in at.error])        # kein Verdikt „Fehler, bitte melden“, keine Verletzung der Prüfungen


def _regler(at, key):
    for art in REGLER:
        try:
            return getattr(at.sidebar, art)(key=key)
        except KeyError:
            continue
    raise AssertionError(key)


def test_app_loads_without_exception_and_without_error_verdict():
    _ok(_fresh_app())


def test_every_view_is_present_in_the_default_run():
    at = _fresh_app()
    titles = " ".join(s.value for s in at.subheader)
    for part in ("Experiment 1", "Experiment 2", "Experiment 3", "Experiment 4", "Experiment 5", "Preis der Ordnung", "Wo die Annahmen enden"):
        assert part in titles, part
    assert len(at.dataframe) >= 7


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels, "keine Buttons gefunden"
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run(timeout=TIMEOUT)
        _ok(at, label)


@pytest.mark.parametrize("key", list(P.SETTING_SPECS))
def test_every_control_at_its_limits_and_every_choice_does_not_raise(key):
    spec = P.SETTING_SPECS[key]
    values = list(spec.options) if spec.options is not None else [spec.lo, spec.hi]
    for value in values:
        at = _fresh_app()
        _regler(at, key).set_value(value).run(timeout=TIMEOUT)
        _ok(at, (key, value))


ECKFAELLE = [
    {"verteilung": "gleichverteilt", "m": 2, "n_such": 15, "n_dp": 15, "anordnung": "absteigend"},
    {"verteilung": "Zipf s = 4", "m": 2, "q": 0.0001, "k_block": 14, "anordnung": "absteigend", "n_such": 255},
    {"verteilung": "Dirichlet (zufällig)", "m": 16, "gleichstand": "neueres zuerst", "q": 0.5, "n_such": 15},
    {"verteilung": "Zipf s = 0,5", "m": 17, "k_block": 1, "anordnung": "zufällig", "n_such": 31, "n_dp": 1023},
    {"verteilung": "Zipf s = 3", "m": 1024, "q": 0.2, "k_block": 13, "n_such": 127, "n_dp": 511},
]


@pytest.mark.parametrize("fall", ECKFAELLE)
def test_corner_cases_of_control_combinations(fall):
    at = _fresh_app()
    for key, value in fall.items():
        _regler(at, key).set_value(value)
    at.run(timeout=TIMEOUT)
    _ok(at, fall)


def test_tree_figures_appear_only_in_their_ranges():
    at = _fresh_app()
    assert len(at.get("plotly_chart")) >= 5                          # Längenbild (m = 1024), Blöcke, Regeln, Bäume (n = 63: keine), Raster, Aufwand
    at.sidebar.button(key="preset_Zweierpotenz (ohne Effekt)").click().run(timeout=TIMEOUT)
    _ok(at)
    keys = {c.proto.id for c in at.get("plotly_chart")}
    assert len(keys) == len(at.get("plotly_chart"))                  # jede Abbildung hat eine eigene Kennung
