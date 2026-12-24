"""Plugin-API des Dungeonmaster (Protokoll classroom.plugin/1).

Macht eine Dungeonmaster-Instanz zu einem Plugin für den Classroom-Marketplace
(siehe classroom_core.plugins). Ein Plugin ist ein eigenständig betriebener Dienst
auf einem beliebigen Server; der Classroom kommuniziert über HTTPS mit Bearer-Token.
Darum ist hier keine Loopback-Annahme nötig.

Öffentlich:  GET /.well-known/classroom-plugin.json  (Manifest, ohne Token)
Mit Token:   GET /plugin/api/v1/status    (Zählung der Karten)
             GET /plugin/api/v1/overview  (Stand je Karte, ohne TANs und ohne Namen)

Konfiguration (Umgebungsvariablen):
  PLUGIN_API_TOKEN  (leer = Plugin-API deaktiviert)
  PLUGIN_BASE_URL   (öffentliche Basis-URL, z. B. https://dungeonmaster.example.org;
                     ohne Angabe wird https + Host-Header verwendet)
  PLUGIN_NAME       (Anzeigename im Marketplace)
  PLUGIN_REPOSITORY (HTTPS-Adresse der Quelle, nur Anzeige)

Datenminimierung: Nur Kartennummer in Druckreihenfolge, Gruppe und Spielstand.
Startcodes, TANs, Namen und Antworten bleiben beim Spiel.
"""
import hmac
import json
import os
import re

PROTOKOLL = "classroom.plugin/1"
VERSION = "1.1.0"
PLUGIN_ID = "dungeonmaster"
PLUGIN_REPOSITORY = os.environ.get("PLUGIN_REPOSITORY", "https://github.com/asbl/dungeonmaster")

BESCHREIBUNG = ("Dungeonmaster-Klausur: Gruppen spielen eine D&D-Klausur am Rechner, "
                "der Dienst würfelt und führt durch fünf Stationen und den Endkampf. "
                "Startcode und TAN stehen auf den gedruckten Karten der Lehrkraft.")


def manifest(basis_url, name="Dungeonmaster-Klausur"):
    """Öffentliches Manifest dieser Instanz (classroom.plugin/1)."""
    basis = basis_url.rstrip("/")
    return {
        "protocol": PROTOKOLL,
        "id": PLUGIN_ID,
        "name": name,
        "version": VERSION,
        "description": BESCHREIBUNG,
        "api_base": basis + "/plugin/api/v1",
        "join_url": basis + "/",
        "capabilities": ["status", "overview"],
        "repository": PLUGIN_REPOSITORY,
    }


def _stand(z):
    if z["fertig"]:
        return "fertig"
    if not z["start"]:
        return "noch nicht gestartet"
    if z["station"] == 6:
        return "Endkampf · %d/4" % z.get("runde", 0)
    return "Station %d" % z["station"]


def status(kampagne, name="Dungeonmaster-Klausur"):
    """Zählung der Karten für den Marketplace (GET /plugin/api/v1/status)."""
    standen = kampagne.uebersicht()
    return {
        "protocol": PROTOKOLL,
        "ok": True,
        "name": name,
        "version": VERSION,
        "cards": {
            "total": len(kampagne.startcodes),
            "started": sum(1 for _, _, z in standen if z["start"]),
            "finished": sum(1 for _, _, z in standen if z["fertig"]),
        },
    }


def overview(kampagne):
    """Stand je Karte ohne TANs (GET /plugin/api/v1/overview)."""
    karten = []
    for nummer, (wurzel, _code, z) in enumerate(kampagne.uebersicht(), 1):
        karten.append({
            "nummer": nummer,
            "gruppe": kampagne.gruppe(wurzel),
            "stand": _stand(z),
            "hp": z["hp"],
            "hp_max": z["hp_max"],
            "fertig": bool(z["fertig"]),
        })
    return {"protocol": PROTOKOLL, "cards": karten}


def token_stimmt(header, erwartet):
    """Bearer-Token prüfen; ohne konfiguriertes Token ist die API zu."""
    if not erwartet or not header.startswith("Bearer "):
        return False
    return hmac.compare_digest(header[7:].strip(), erwartet)


def json_antwort(daten):
    return json.dumps(daten, ensure_ascii=False).encode("utf-8")


_HOST_RE = re.compile(r"[A-Za-z0-9.-]+(:[0-9]{1,5})?")


def basis_aus_host(host_header, konfiguriert=""):
    """Öffentliche Basis-URL: Konfiguration hat Vorrang, sonst https + Host-Header."""
    if konfiguriert:
        return konfiguriert.rstrip("/")
    host = (host_header or "").strip()
    if not _HOST_RE.fullmatch(host):
        host = "localhost"
    return "https://" + host
