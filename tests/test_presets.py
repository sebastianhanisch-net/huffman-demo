"""Presets und Adresszeile: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Begrenzen der Werte aus der Adresszeile."""

import pytest

import huf_constants as C
import huf_evaluation as ev
import huf_presets as P


def _valid(state_key, value):
    spec = P.SETTING_SPECS[state_key]
    if spec.options is not None:
        return value in spec.options
    return spec.lo <= value <= spec.hi


def test_every_preset_has_help_and_only_known_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.SETTING_SPECS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_control_ranges():
    for name, preset in C.PRESETS.items():
        for key, value in preset.items():
            assert _valid(key, value), (name, key, value)


def test_defaults_are_inside_the_control_ranges_and_match_standard():
    for key, spec in P.SETTING_SPECS.items():
        assert _valid(key, spec.default), key
        assert C.STANDARD[key] == spec.default


def test_default_preset_equals_the_default_settings():
    first = next(iter(C.PRESETS))
    assert ev.Settings(**{**C.STANDARD, **C.PRESETS[first]}) == ev.Settings()


def test_presets_are_pairwise_different_cases():
    full = [tuple(sorted({**C.STANDARD, **p}.items())) for p in C.PRESETS.values()]
    assert len(set(full)) == len(full)


def test_setting_specs_cover_every_preset_key_and_url_params_are_unique():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    params = [s.url_param for s in P.SETTING_SPECS.values()]
    assert len(set(params)) == len(params)


def test_clean_value_clips_numbers_and_rejects_unknown_choices():
    spec = P.SETTING_SPECS["m"]
    assert P.clean_value(spec, "5000") == C.M_MAX and P.clean_value(spec, "-3") == C.M_MIN and P.clean_value(spec, "17") == 17
    assert P.clean_value(spec, "abc") is None and P.clean_value(spec, None) is None
    seed = P.SETTING_SPECS["seed"]
    assert P.clean_value(seed, "99999999") == C.SEED_MAX and P.clean_value(seed, "-1") == 0
    v = P.SETTING_SPECS["verteilung"]
    assert P.clean_value(v, "Zipf s = 2") == "Zipf s = 2" and P.clean_value(v, "Pareto") is None
    q = P.SETTING_SPECS["q"]
    assert P.clean_value(q, "0.05") == 0.05 and P.clean_value(q, "0.07") is None and P.clean_value(q, "x") is None
    n = P.SETTING_SPECS["n_such"]
    assert P.clean_value(n, "63") == 63 and P.clean_value(n, "64") is None


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_every_preset_runs_through_every_experiment_without_error(name):
    s = ev.Settings(**{**C.STANDARD, **C.PRESETS[name]})
    r1 = ev.code_experiment(s.verteilung, s.m, s.gleichstand, s.seed)
    ev.verdict_code(r1)
    rows = ev.block_experiment(s.q)
    ev.verdict_blocks(s.q, s.k_block, rows)
    res = ev.rules_experiment(s.verteilung, s.anordnung, s.n_such, s.seed)
    assert ev.validate_rules(res) == []
    ev.verdict_rules(res)
    ev.verdict_entropy(res)
    r5 = ev.dp_experiment(s.verteilung, s.anordnung, s.n_dp, s.seed)
    ev.verdict_dp(r5)
    assert r5.steps <= r5.bound
