"""Vertrags-, Darstellungs- und Entry-Point-Tests des externen Adapters."""

from importlib.metadata import entry_points

import pytest

from classroom_core import plugins
from dungeonmaster_classroom import adapter


def _status(cards):
    return {
        "protocol": "classroom.plugin/1", "ok": True, "name": "DM", "version": "1",
        "cards": cards,
    }


def test_entrypoint_und_statusvalidierung():
    eintrag = next(ep for ep in entry_points(group="classroom.plugin_adapters")
                   if ep.name == "dungeonmaster")
    assert eintrag.load() is adapter

    status = adapter.validate_status(_status({"total": 32, "started": 13, "finished": 5}))
    assert status.cards.started == 13 and status.cards.finished == 5
    with pytest.raises(ValueError):
        adapter.validate_status(_status({"total": -1, "started": 0, "finished": 0}))


def test_uebersicht_reduziert_und_prueft():
    karte = {
        "gruppe": "B", "stand": "Station 3", "hp": 8, "hp_max": 20,
        "fertig": False, "tan": "privat", "name": "privat",
    }
    overview = adapter.validate_overview({"protocol": "classroom.plugin/1", "cards": [karte]})
    assert overview.cards[0].model_dump() == {
        "nummer": None, "gruppe": "B", "stand": "Station 3",
        "hp": 8, "hp_max": 20, "fertig": False,
    }

    for feld, wert in (("stand", "Geheimtext"), ("gruppe", "C"), ("hp", 21),
                       ("hp", "8"), ("fertig", True), ("nummer", 2)):
        alt = karte.get(feld)
        karte[feld] = wert
        with pytest.raises(ValueError):
            adapter.validate_overview({"protocol": "classroom.plugin/1", "cards": [karte]})
        if alt is None:
            karte.pop(feld)
        else:
            karte[feld] = alt
    with pytest.raises(ValueError):
        adapter.validate_overview({"protocol": "classroom.plugin/2", "cards": []})


def test_html_und_kennzahlen():
    status = adapter.validate_status(_status({"total": 32, "started": 13, "finished": 5}))
    werte, anteile = adapter.kennzahlen(status)
    assert werte == (("Karten", 32), ("gestartet", 13), ("fertig", 5))
    assert anteile == (5 / 32, 8 / 32)
    with pytest.raises(ValueError):
        adapter.kennzahlen(plugins.Status.model_validate(_status({"total": -1})))

    karten = adapter.validate_overview({"protocol": "classroom.plugin/1", "cards": [
        {"gruppe": "A", "stand": "Station 3", "hp": 12, "hp_max": 20, "fertig": False},
        {"gruppe": "B", "stand": "fertig", "hp": 0, "hp_max": 18, "fertig": True},
    ]}).cards
    html = adapter.karten_tabelle(karten)
    assert "1 im Spiel" in html and "1 fertig" in html
    assert "Station 3" in html and "12 / 20" in html and "<script>" not in html
    assert adapter.karten_tabelle([]) == "<p>Noch keine Karten vorhanden.</p>"


def test_core_laedt_adapter_und_generischen_fallback(monkeypatch):
    plugins.adapter.cache_clear()
    roh = _status({"total": 32, "started": 13, "finished": 5})
    monkeypatch.setattr(plugins, "hole_json", lambda *args, **kwargs: roh)
    status = plugins.status_laden("https://plugin.example.org/api", "token", plugin_id="dungeonmaster")
    assert status.cards.started == 13

    fremd = _status({"offen": 3})
    monkeypatch.setattr(plugins, "hole_json", lambda *args, **kwargs: fremd)
    status = plugins.status_laden("https://plugin.example.org/api", "token", plugin_id="anderes")
    assert status.model_extra["cards"] == {"offen": 3}

    monkeypatch.setattr(plugins, "hole_json", lambda *args, **kwargs: {
        "protocol": "classroom.plugin/1", "cards": [{"gruppe": "C", "stand": "eigen", "wert": 7}],
    })
    overview = plugins.uebersicht_laden("https://plugin.example.org/api", "token", plugin_id="anderes")
    assert overview.cards == [{"gruppe": "C", "stand": "eigen", "wert": 7}]
    plugins.adapter.cache_clear()


def test_core_reicht_plugin_id_an_uebersichtsadapter(monkeypatch):
    plugins.adapter.cache_clear()
    monkeypatch.setattr(plugins, "hole_json", lambda *args, **kwargs: {
        "protocol": "classroom.plugin/1", "cards": [
            {"gruppe": "B", "stand": "Station 3", "hp": 21, "hp_max": 20, "fertig": False},
        ],
    })
    with pytest.raises(plugins.PluginFehler, match="Widersprüchlicher Kartenstand"):
        plugins.uebersicht_laden("https://plugin.example.org/api", "token", plugin_id="dungeonmaster")
    plugins.adapter.cache_clear()
