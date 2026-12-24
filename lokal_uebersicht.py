#!/usr/bin/env python3
"""Lokale Übersicht über den laufenden Dungeonmaster. Aktualisiert sich selbst, ohne KI.

Ablauf: Alle paar Sekunden liest das Programm den Spielstand (`zustand.json`) per SSH vom Server,
baut daraus dieselbe Lehreransicht wie `/lehrer` (Übersicht, Verlauf-Tooltips, Erfolge, nächste TANs)
und zeigt sie auf http://127.0.0.1:8899/. Die Seite lädt sich alle 30 Sekunden neu.
Zusätzlich führt es eine Liste der Ereignisse (neue Station, Endkampf, Ausgang, neue Erfolge).

Es liest nur. Auf dem Server wird nichts verändert, und die Adresse ist nur lokal erreichbar.

Aufruf:  python3 lokal_uebersicht.py            (Standard: Server per SSH, Port 8899)
         python3 lokal_uebersicht.py --quelle zustand.json   (Datei statt Server, zum Ausprobieren)

Voraussetzungen: Der SSH-Schlüssel für den Server ist im Agenten geladen (Alias `migration-new`),
und `~/.config/material-ui/dungeonmaster.env` enthält `TAN_GEHEIM`. `CODE_SEED` muss als Umgebungsvariable
oder mit `--seed` angegeben werden; optional wird `LEHRER_CODE` aus der Umgebung als Testcode übernommen.
Läuft nur mit der Standardbibliothek.
"""
import argparse
import html
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

import app  # noqa: E402  (nutzt dieselbe Darstellung wie der Dienst)
import rueckblick  # noqa: E402
from erfolge import SIEGEL, sammlung  # noqa: E402
from kampagne import KLASSEN, STATIONSNAMEN, Kampagne, neue_codes  # noqa: E402
from geschichten import VOELKER  # noqa: E402

STANDARD_SSH = "migration-new"
HOLEN = ("sudo -n -u containers env XDG_RUNTIME_DIR=/run/user/1002 DOCKER_HOST=unix:///run/user/1002/docker.sock "
         "docker exec dungeonmaster_app cat /data/zustand.json")
ENV_DATEI = Path.home() / ".config" / "material-ui" / "dungeonmaster.env"
LOGDATEI = Path.home() / ".local" / "state" / "dungeonmaster-uebersicht" / "ereignisse.log"


def lies_geheimnis():
    """TAN_GEHEIM aus der Umgebung oder der lokalen Konfiguration."""
    if os.environ.get("TAN_GEHEIM"):
        return os.environ["TAN_GEHEIM"]
    if ENV_DATEI.exists():
        for zeile in ENV_DATEI.read_text(encoding="utf-8").splitlines():
            if zeile.startswith("TAN_GEHEIM="):
                return zeile.split("=", 1)[1].strip()
    raise SystemExit("TAN_GEHEIM fehlt (Umgebung oder %s)." % ENV_DATEI)


def hole_vom_server(ssh, timeout):
    """Spielstand als Text vom Server. Wirft RuntimeError mit lesbarer Meldung."""
    try:
        ergebnis = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", ssh, HOLEN],
            capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise RuntimeError("Zeitüberschreitung beim Abruf (Netz oder Server nicht erreichbar).")
    if ergebnis.returncode != 0:
        fehler = (ergebnis.stderr or "").strip().splitlines()
        text = fehler[-1] if fehler else "Fehler %d" % ergebnis.returncode
        if "Permission denied" in text:
            text += " Der SSH-Schlüssel im Agenten fehlt oder ist abgelaufen. Bitte neu laden (ssh-add)."
        raise RuntimeError(text)
    return ergebnis.stdout


class Beobachter:
    """Hält den letzten Stand, die fertige Seite und die Ereignisse."""

    def __init__(self, args, geheimnis):
        self.args = args
        self.geheimnis = geheimnis
        self.startcodes = neue_codes(args.anzahl, args.seed)
        self.sperre = threading.Lock()
        self.seite = None
        self.klasse = None
        self.fehler = ""
        self.stand = None
        self.vorher = None
        self.ereignisse = []

    def lade(self):
        if self.args.quelle:
            return Path(self.args.quelle).read_text(encoding="utf-8")
        return hole_vom_server(self.args.ssh, self.args.timeout)

    def kampagne(self, text):
        json.loads(text)  # früh scheitern, wenn die Ausgabe kein Spielstand ist
        with tempfile.TemporaryDirectory() as ordner:
            datei = Path(ordner) / "zustand.json"
            datei.write_text(text, encoding="utf-8")
            testcodes = [c.strip().upper() for c in os.environ.get("LEHRER_CODE", "").split(",") if c.strip()]
            return Kampagne(str(datei), self.startcodes, testcodes, self.geheimnis)

    @staticmethod
    def zusammenfassung(ka):
        """Je Karte: Held, Station, Ausgang und Erfolge (ohne Testcode)."""
        daten = {}
        for wurzel, _, z in ka.uebersicht():
            if wurzel in ka.testcodes:
                continue
            if not z["start"]:
                daten[wurzel] = None
                continue
            name = "%s-%s" % (VOELKER[z["volk"]], KLASSEN[z["klasse"]])
            daten[wurzel] = {"name": name, "station": z["station"], "fertig": z["fertig"],
                             "ergebnis": z.get("ergebnis", ""), "runde": z.get("runde", 0),
                             "erfolge": set(sammlung(z)), "hp": (z["hp"], z["hp_max"])}
        return daten

    def vergleiche(self, neu, jetzt):
        if self.vorher is None:
            return
        for wurzel, z in neu.items():
            if z is None:
                continue
            alt = self.vorher.get(wurzel)
            kennung = "%s (%s)" % (wurzel, z["name"])
            if alt is None:
                self.melde(jetzt, "%s hat den Dungeon betreten" % kennung)
                continue
            if z["fertig"] and not alt["fertig"]:
                self.melde(jetzt, "%s ist fertig: %s" % (kennung, z["ergebnis"].split(":")[0]))
            elif z["station"] == 6 and alt["station"] != 6:
                self.melde(jetzt, "%s steht vor dem Endkampf" % kennung)
            elif z["station"] != alt["station"] and not z["fertig"]:
                self.melde(jetzt, "%s ist an Station %d (%s)" % (kennung, z["station"], STATIONSNAMEN.get(z["station"], "")))
            elif z["station"] == 6 and z["runde"] != alt["runde"]:
                self.melde(jetzt, "%s hat Runde %d des Endkampfs gespielt" % (kennung, z["runde"]))
            for k in sorted(z["erfolge"] - alt["erfolge"]):
                self.melde(jetzt, "%s: Erfolg „%s“" % (kennung, SIEGEL[k][0]))

    def melde(self, jetzt, text):
        zeile = "%s  %s" % (time.strftime("%H:%M:%S", time.localtime(jetzt)), text)
        self.ereignisse.insert(0, zeile)
        del self.ereignisse[80:]
        try:
            LOGDATEI.parent.mkdir(parents=True, exist_ok=True)
            with LOGDATEI.open("a", encoding="utf-8") as f:
                f.write(time.strftime("%Y-%m-%d ", time.localtime(jetzt)) + zeile + "\n")
        except OSError:
            pass

    def baue_seite(self, ka):
        inhalt = app.baue_handler(ka, "x")._lehrerseite(None)
        i = inhalt.find("<div class='kasten'><h2>Testlauf")
        if i != -1:  # der Testlauf mit Zurücksetzen gehört nicht in die Nur-Lese-Ansicht
            inhalt = inhalt[:i]
        return inhalt

    def aktualisiere(self):
        jetzt = time.time()
        try:
            text = self.lade()
            ka = self.kampagne(text)
            neu = self.zusammenfassung(ka)
            inhalt = self.baue_seite(ka)
            klasse = rueckblick.zusammenfassen(ka)
        except Exception as e:  # nie abstürzen, sondern den letzten Stand mit Hinweis zeigen
            with self.sperre:
                self.fehler = "%s  %s" % (time.strftime("%H:%M:%S", time.localtime(jetzt)), e)
            return
        with self.sperre:
            self.vergleiche(neu, jetzt)
            self.vorher = neu
            self.stand = jetzt
            self.fehler = ""
            self.seite = inhalt
            self.klasse = klasse

    def schleife(self):
        while True:
            self.aktualisiere()
            time.sleep(self.args.intervall)

    def html(self):
        with self.sperre:
            seite, stand, fehler, ereignisse = self.seite, self.stand, self.fehler, list(self.ereignisse)
        if seite is None:
            kopf = "<div class='kasten ausgabe'><h2>Warte auf den ersten Abruf</h2><p>%s</p></div>" % (
                html.escape(fehler) if fehler else "Der Spielstand wird geladen.")
            return kopf
        warnung = ("<div class='kasten ausgabe'><p class='nok'>Letzter Abruf fehlgeschlagen: %s<br>Angezeigt wird der Stand von %s.</p></div>" % (
            html.escape(fehler), time.strftime("%H:%M:%S", time.localtime(stand)))) if fehler else ""
        zeit = ("<p class='klein'>Stand vom Server: <b>%s</b> · aktualisiert sich alle %d Sekunden · nur Lesezugriff</p>" % (
            time.strftime("%H:%M:%S", time.localtime(stand)), self.args.intervall))
        if ereignisse:
            liste = "".join("<li>%s</li>" % html.escape(e) for e in ereignisse)
        else:
            liste = "<li class='klein'>Noch nichts passiert seit dem Start dieser Ansicht.</li>"
        box = ("<div class='kasten'><h2>Ereignisse seit dem Start</h2><ul class='ereignisse'>%s</ul></div>" % liste)
        return zeit + warnung + box + seite


STIL = ("<style>.ereignisse{list-style:none;margin:.2rem 0 0;padding:0;max-height:16rem;overflow:auto;font-size:.95rem}"
        ".ereignisse li{padding:.15rem 0;border-bottom:1px dotted #c9c1ac}</style>")


def baue_handler(beobachter, intervall):
    statisch = HIER / "static"

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            pfad = self.path.split("?")[0]
            if pfad in ("/arena.css", "/wirth.svg"):
                datei = statisch / pfad.lstrip("/")
                typ = "text/css" if pfad.endswith(".css") else "image/svg+xml"
                return self.sende(datei.read_bytes(), typ)
            if pfad == "/lehrer/rueckblick":
                with beobachter.sperre:
                    klasse = beobachter.klasse
                if klasse is None:
                    return self.sende(b"Noch kein Abruf", "text/plain", 503)
                return self.sende(rueckblick.film(klasse), "text/html; charset=utf-8")
            if pfad != "/":
                return self.sende(b"nicht gefunden", "text/plain", 404)
            meta = '<meta http-equiv="refresh" content="%d">' % max(10, 30)
            seite = app.SEITE.format(inhalt=beobachter.html(), refresh=meta).replace("</head>", STIL + "</head>", 1)
            self.sende(seite.encode("utf-8"), "text/html; charset=utf-8")

        def sende(self, daten, typ, status=200):
            self.send_response(status)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(daten)

        def log_message(self, *a):
            pass

    return Handler


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--ssh", default=STANDARD_SSH, help="SSH-Alias des Servers (Standard: %(default)s)")
    p.add_argument("--quelle", help="Spielstand-Datei statt Server (zum Ausprobieren)")
    p.add_argument("--port", type=int, default=8899)
    p.add_argument("--intervall", type=int, default=20, help="Sekunden zwischen den Abrufen")
    p.add_argument("--timeout", type=int, default=25, help="Zeitlimit je Abruf in Sekunden")
    p.add_argument("--seed", type=int, default=os.environ.get("CODE_SEED"))
    p.add_argument("--anzahl", type=int, default=int(os.environ.get("CODE_ANZAHL", "32")))
    p.add_argument("--einmal", action="store_true", help="Einmal abrufen, Seite als Datei schreiben und beenden")
    args = p.parse_args()
    if args.seed is None:
        p.error("--seed oder CODE_SEED ist erforderlich, damit die Startcodes zu den gedruckten Karten passen.")
    beobachter = Beobachter(args, lies_geheimnis())
    if args.einmal:
        beobachter.aktualisiere()
        ziel = Path(tempfile.gettempdir()) / "dungeonmaster-uebersicht.html"
        meta = ""
        ziel.write_text(app.SEITE.format(inhalt=beobachter.html(), refresh=meta).replace("</head>", STIL + "</head>", 1)
                        .replace("<head>", '<head><base href="http://127.0.0.1:%d/">' % args.port, 1), encoding="utf-8")
        print(ziel)
        return
    threading.Thread(target=beobachter.schleife, daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), baue_handler(beobachter, args.intervall))
    print("Übersicht läuft auf http://127.0.0.1:%d/  (Beenden mit Strg+C)" % args.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
