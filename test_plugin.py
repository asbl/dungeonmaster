"""Selbsttest der Plugin-API (classroom.plugin/1): python3 test_plugin.py"""
import json
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

import app
from app import baue_handler
from kampagne import Kampagne, neue_codes
import plugin

TOKEN = "test-plugin-token-0123456789abcdef"


def anfrage(url, token=None):
    header = {"Authorization": "Bearer " + token} if token else {}
    req = urllib.request.Request(url, headers=header)
    try:
        with urllib.request.urlopen(req, timeout=10) as antwort:
            return antwort.status, antwort.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8")


def main():
    with tempfile.TemporaryDirectory() as ordner:
        codes = neue_codes(4, 1)
        ka = Kampagne(Path(ordner) / "plugin.json", codes, [], "t-geheim")

        # Ohne konfiguriertes Token ist die Plugin-API zu.
        server = ThreadingHTTPServer(("127.0.0.1", 0), baue_handler(ka, ""))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        basis = "http://127.0.0.1:%d" % server.server_port
        status, _ = anfrage(basis + "/.well-known/classroom-plugin.json")
        assert status == 404, status
        status, _ = anfrage(basis + "/plugin/api/v1/status", TOKEN)
        assert status == 404, status
        server.shutdown()

        # Mit Token: Manifest öffentlich, API nur mit Bearer-Token.
        server = ThreadingHTTPServer(("127.0.0.1", 0), baue_handler(
            ka, "", plugin_token=TOKEN, plugin_basis_url="https://dungeon.example.org"))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        basis = "http://127.0.0.1:%d" % server.server_port
        try:
            status, roh = anfrage(basis + "/.well-known/classroom-plugin.json")
            assert status == 200, status
            m = json.loads(roh)
            assert m["protocol"] == "classroom.plugin/1"
            assert m["id"] == "dungeonmaster"
            assert m["api_base"] == "https://dungeon.example.org/plugin/api/v1"
            assert m["join_url"] == "https://dungeon.example.org/"
            assert set(m["capabilities"]) == {"status", "overview"}

            status, _ = anfrage(basis + "/plugin/api/v1/status")
            assert status == 401, status
            status, _ = anfrage(basis + "/plugin/api/v1/status", "falsch")
            assert status == 401, status
            status, roh = anfrage(basis + "/plugin/api/v1/status", TOKEN)
            assert status == 200, status
            s = json.loads(roh)
            assert s["protocol"] == "classroom.plugin/1" and s["ok"] is True
            assert s["cards"] == {"total": 4, "started": 0, "finished": 0}, s["cards"]

            # Eine gestartete Karte an Station 3 (white-box wie in anderen Tests).
            z = ka._codes[codes[0]]["z"]
            z["start"] = True
            z["station"] = 3
            status, roh = anfrage(basis + "/plugin/api/v1/status", TOKEN)
            assert json.loads(roh)["cards"]["started"] == 1
            status, roh = anfrage(basis + "/plugin/api/v1/overview", TOKEN)
            assert status == 200, status
            o = json.loads(roh)
            assert o["protocol"] == "classroom.plugin/1"
            assert len(o["cards"]) == 4
            erste = o["cards"][0]
            assert [k["nummer"] for k in o["cards"]] == [1, 2, 3, 4]
            assert erste["stand"] == "Station 3"
            assert erste["gruppe"] in ("A", "B")
            # Datenminimierung: nur die dokumentierten Felder, keine TANs, Namen oder Antworten.
            erwartet = {"nummer", "gruppe", "stand", "hp", "hp_max", "fertig"}
            for karte in o["cards"]:
                assert set(karte) == erwartet, karte

            status, _ = anfrage(basis + "/plugin/api/v1/unbekannt", TOKEN)
            assert status == 404, status

            # Brute-Force-Schutz: ab FEHL_MAX falschen Token wird die IP für SPERR_S gesperrt.
            app._fehlversuche.clear()
            for _ in range(app.FEHL_MAX):
                status, _ = anfrage(basis + "/plugin/api/v1/status", "falsch")
                assert status == 401, status
            status, _ = anfrage(basis + "/plugin/api/v1/status", "falsch")
            assert status == 429, status
            status, _ = anfrage(basis + "/plugin/api/v1/status", TOKEN)
            assert status == 429, status  # die Sperre gilt auch für das richtige Token
            app._fehlversuche.clear()
        finally:
            server.shutdown()

    # Basis-URL: Konfiguration hat Vorrang, ungültiger Host fällt auf localhost zurück.
    assert plugin.basis_aus_host("egal.example", "https://konfig.example/") == "https://konfig.example"
    assert plugin.basis_aus_host("dungeon.example.org:8443") == "https://dungeon.example.org:8443"
    assert plugin.basis_aus_host("<script>") == "https://localhost"
    assert plugin.token_stimmt("Bearer x", "x")
    assert not plugin.token_stimmt("Basic x", "x")
    assert not plugin.token_stimmt("Bearer x", "")
    print("ok")


if __name__ == "__main__":
    main()
