"""OBS controller for Schlag das Brautpaar.

Manages three independent score groups:
1. Current game score (Team Brautpaar vs. Team Publikum -> Counter Team A / B)
2. Global show score across all games (Counter Team A Global / B Global)
3. 4-round game scoreboard (Runde 1/4..4/4, CtrAR1..4 / CtrBR1..4 + auto-totals CtrAR / CtrBR)

Automatically configured when installed via `tools/setup-obs.ps1` / `tools/setup-obs.sh`,
or load manually via OBS -> Tools -> Scripts -> +.
"""

import obspython as obs


NUM_ROUNDS = 4

# Local game score (Team A = Brautpaar right, Team B = Publikum left)
score_a = 0
score_b = 0
# Global show score (independent of current game!)
global_a = 0
global_b = 0
# 4-round game tracker (round_a = Publikum left CtrAR*, round_b = Brautpaar right CtrBR*)
round_index = 0
round_scores_a = [0] * NUM_ROUNDS
round_scores_b = [0] * NUM_ROUNDS

sources = {}
hotkey_ids = {}
callbacks = {}


def script_description():
    return (
        "<h2>Schlag das Brautpaar – OBS Controller</h2>"
        "Steuert Spiel-Punkte (Brautpaar & Publikum), den unabhängigen Gesamtpunktestand "
        "sowie das 4-Runden-Scoreboard inklusive automatischer Runden-Summe."
    )


def _text_sources():
    result = []
    obs_sources = obs.obs_enum_sources()
    if obs_sources is not None:
        for source in obs_sources:
            source_id = obs.obs_source_get_unversioned_id(source)
            if source_id in ("text_gdiplus", "text_ft2_source"):
                result.append(obs.obs_source_get_name(source))
        obs.source_list_release(obs_sources)
    return result


def _source_property(props, key, label):
    prop = obs.obs_properties_add_list(
        props,
        key,
        label,
        obs.OBS_COMBO_TYPE_LIST,
        obs.OBS_COMBO_FORMAT_STRING,
    )
    obs.obs_property_list_add_string(prop, "— nicht verwenden —", "")
    for name in _text_sources():
        obs.obs_property_list_add_string(prop, name, name)


def script_properties():
    props = obs.obs_properties_create()
    _source_property(props, "score_a", "Brautpaar – Spielpunkte (rechts)")
    _source_property(props, "score_b", "Publikum – Spielpunkte (links)")
    _source_property(props, "score_a_global", "Brautpaar – Gesamtpunkte")
    _source_property(props, "score_b_global", "Publikum – Gesamtpunkte")
    _source_property(props, "round", "4 Runden – Aktuelle Runde")
    _source_property(props, "round_total_a", "4 Runden – Summe Publikum (links)")
    _source_property(props, "round_total_b", "4 Runden – Summe Brautpaar (rechts)")
    for index in range(NUM_ROUNDS):
        _source_property(props, f"round_a_{index}", f"4 Runden – Publikum R{index + 1}")
        _source_property(props, f"round_b_{index}", f"4 Runden – Brautpaar R{index + 1}")
    return props


def _set_text(source_name, value):
    if not source_name:
        return
    source = obs.obs_get_source_by_name(source_name)
    if source is None:
        return
    settings = obs.obs_data_create()
    obs.obs_data_set_string(settings, "text", str(value))
    obs.obs_source_update(source, settings)
    obs.obs_data_release(settings)
    obs.obs_source_release(source)


def _refresh():
    _set_text(sources.get("score_a"), score_a)
    _set_text(sources.get("score_b"), score_b)
    _set_text(sources.get("score_a_global"), global_a)
    _set_text(sources.get("score_b_global"), global_b)
    _set_text(sources.get("round"), f"Runde {round_index + 1}")
    _set_text(sources.get("round_total_a"), sum(round_scores_a))
    _set_text(sources.get("round_total_b"), sum(round_scores_b))
    for index in range(NUM_ROUNDS):
        _set_text(sources.get(f"round_a_{index}"), round_scores_a[index])
        _set_text(sources.get(f"round_b_{index}"), round_scores_b[index])


def _when_pressed(action):
    def callback(pressed):
        if pressed:
            action()

    return callback


def _change_score(team, delta):
    global score_a, score_b
    if team == "a":
        score_a = max(0, score_a + delta)
    else:
        score_b = max(0, score_b + delta)
    _refresh()


def _change_global(team, delta):
    global global_a, global_b
    if team == "a":
        global_a = max(0, global_a + delta)
    else:
        global_b = max(0, global_b + delta)
    _refresh()


def _reset_game():
    global score_a, score_b, round_index, round_scores_a, round_scores_b
    score_a = 0
    score_b = 0
    round_index = 0
    round_scores_a = [0] * NUM_ROUNDS
    round_scores_b = [0] * NUM_ROUNDS
    _refresh()


def _change_round_score(team, delta):
    if team == "a":
        round_scores_a[round_index] = max(0, round_scores_a[round_index] + delta)
    else:
        round_scores_b[round_index] = max(0, round_scores_b[round_index] + delta)
    _refresh()


def _next_round():
    global round_index
    round_index = min(NUM_ROUNDS - 1, round_index + 1)
    _refresh()


def _previous_round():
    global round_index
    round_index = max(0, round_index - 1)
    _refresh()


def _reset_all():
    global score_a, score_b, global_a, global_b, round_index, round_scores_a, round_scores_b
    score_a = 0
    score_b = 0
    global_a = 0
    global_b = 0
    round_index = 0
    round_scores_a = [0] * NUM_ROUNDS
    round_scores_b = [0] * NUM_ROUNDS
    _refresh()


HOTKEYS = {
    "sdb_score_a_up": ("Schlag das Brautpaar: Spiel Brautpaar +1", lambda: _change_score("a", 1)),
    "sdb_score_a_down": ("Schlag das Brautpaar: Spiel Brautpaar -1", lambda: _change_score("a", -1)),
    "sdb_score_b_up": ("Schlag das Brautpaar: Spiel Publikum +1", lambda: _change_score("b", 1)),
    "sdb_score_b_down": ("Schlag das Brautpaar: Spiel Publikum -1", lambda: _change_score("b", -1)),
    "sdb_global_a_up": ("Schlag das Brautpaar: Gesamt Brautpaar +1", lambda: _change_global("a", 1)),
    "sdb_global_a_down": ("Schlag das Brautpaar: Gesamt Brautpaar -1", lambda: _change_global("a", -1)),
    "sdb_global_b_up": ("Schlag das Brautpaar: Gesamt Publikum +1", lambda: _change_global("b", 1)),
    "sdb_global_b_down": ("Schlag das Brautpaar: Gesamt Publikum -1", lambda: _change_global("b", -1)),
    "sdb_round_a_up": ("Schlag das Brautpaar: 4-Runden Publikum +1", lambda: _change_round_score("a", 1)),
    "sdb_round_a_down": ("Schlag das Brautpaar: 4-Runden Publikum -1", lambda: _change_round_score("a", -1)),
    "sdb_round_b_up": ("Schlag das Brautpaar: 4-Runden Brautpaar +1", lambda: _change_round_score("b", 1)),
    "sdb_round_b_down": ("Schlag das Brautpaar: 4-Runden Brautpaar -1", lambda: _change_round_score("b", -1)),
    "sdb_next_round": ("Schlag das Brautpaar: 4-Runden nächste Runde", _next_round),
    "sdb_prev_round": ("Schlag das Brautpaar: 4-Runden vorherige Runde", _previous_round),
    "sdb_reset_game": ("Schlag das Brautpaar: Spiel- & Rundenpunkte zurücksetzen", _reset_game),
    "sdb_reset_all": ("Schlag das Brautpaar: Alles zurücksetzen (inkl. Gesamt)", _reset_all),
}


def script_defaults(settings):
    defaults = {
        "score_a": "Counter Team A",
        "score_b": "Counter Team B",
        "score_a_global": "Counter Team A Global",
        "score_b_global": "Counter Team B Global",
        "round": "Runde",
        "round_total_a": "CtrAR",
        "round_total_b": "CtrBR",
    }
    for index in range(NUM_ROUNDS):
        defaults[f"round_a_{index}"] = f"CtrAR{index + 1}"
        defaults[f"round_b_{index}"] = f"CtrBR{index + 1}"
    for key, value in defaults.items():
        obs.obs_data_set_default_string(settings, key, value)


def script_update(settings):
    keys = ["score_a", "score_b", "score_a_global", "score_b_global", "round", "round_total_a", "round_total_b"]
    keys += [f"round_{team}_{index}" for index in range(NUM_ROUNDS) for team in ("a", "b")]
    for key in keys:
        sources[key] = obs.obs_data_get_string(settings, key)
    _refresh()


def script_load(settings):
    global score_a, score_b, global_a, global_b, round_index, round_scores_a, round_scores_b
    score_a = obs.obs_data_get_int(settings, "value_score_a")
    score_b = obs.obs_data_get_int(settings, "value_score_b")
    global_a = obs.obs_data_get_int(settings, "value_global_a")
    global_b = obs.obs_data_get_int(settings, "value_global_b")
    round_index = max(0, min(NUM_ROUNDS - 1, obs.obs_data_get_int(settings, "value_round")))
    round_scores_a = [obs.obs_data_get_int(settings, f"value_round_a_{i}") for i in range(NUM_ROUNDS)]
    round_scores_b = [obs.obs_data_get_int(settings, f"value_round_b_{i}") for i in range(NUM_ROUNDS)]

    for key, (label, action) in HOTKEYS.items():
        callback = _when_pressed(action)
        callbacks[key] = callback
        hotkey_id = obs.obs_hotkey_register_frontend(key, label, callback)
        hotkey_ids[key] = hotkey_id
        saved = obs.obs_data_get_array(settings, key)
        obs.obs_hotkey_load(hotkey_id, saved)
        obs.obs_data_array_release(saved)
    _refresh()


def script_save(settings):
    obs.obs_data_set_int(settings, "value_score_a", score_a)
    obs.obs_data_set_int(settings, "value_score_b", score_b)
    obs.obs_data_set_int(settings, "value_global_a", global_a)
    obs.obs_data_set_int(settings, "value_global_b", global_b)
    obs.obs_data_set_int(settings, "value_round", round_index)
    for index in range(NUM_ROUNDS):
        obs.obs_data_set_int(settings, f"value_round_a_{index}", round_scores_a[index])
        obs.obs_data_set_int(settings, f"value_round_b_{index}", round_scores_b[index])
    for key, hotkey_id in hotkey_ids.items():
        saved = obs.obs_hotkey_save(hotkey_id)
        obs.obs_data_set_array(settings, key, saved)
        obs.obs_data_array_release(saved)
