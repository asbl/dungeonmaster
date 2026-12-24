"""Spiellogik des Dungeonmasters zur Klausur (nur Standardbibliothek).

Jede Karte hat einen Startcode (drei Zeichen) und sieben TANs (je drei Zeichen), eine je
Teil: Start, Stationen 1 bis 5, Endkampf. Der Startcode nennt die Karte, danach fragt der
Dienst die TAN zum Teil, der gerade dran ist. Intern bildet
jede Karte eine Kette von Codes: der Server schreitet nach jeder gültigen Eingabe zum
Folgecode weiter und speichert zu jedem Code den Zustand (Trefferpunkte, Schaden,
Gegenstände). Er würfelt selbst. Nach außen zählen nur Startcode und TAN; `stand_code`
und `wurzel_von` verbinden sie mit dem Stand der Kette.
"""
import hashlib
import hmac
import time
import json
import copy
import random
import re
import threading
from pathlib import Path
import zlib

import geschichten
import spuren
from erfolge import sammlung
from geschichten import BASIS

# Ohne verwechselbare Zeichen: kein O/0, I/1, S/5, B/8, Z/2.
ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ34679"
EIGENSCHAFTEN = ("Stärke", "Geschicklichkeit", "Intelligenz", "Charisma")
KLASSEN = {1: "Magier", 2: "Dieb", 3: "Krieger", 4: "Barbar", 5: "Barde", 6: "Paladin", 7: "Waldläufer"}
ZEILEN = ("Start", "Station 1", "Station 2", "Station 3", "Station 4", "Station 5", "Endkampf")

GEGENSTAENDE = {
    "schwert": ("Rostiges Schwert", "Schaden +2"),
    "heiltrank": ("Heiltrank", "heilt einmal bis zu 10 Trefferpunkte, auch bei tödlichem Schaden"),
    "schild": ("Holzschild", "der Drache macht 1 Schaden weniger je Treffer"),
    "seil": ("Seil", "der Drache setzt in Runde 1 aus"),
    "rune": ("Brokks Schutzrune", "mindert den ersten ungeschützten Drachentreffer um bis zu 2"),
    "siegel": ("Siegel von Usingen", "ein misslungener Angriff wird einmal wiederholt"),
    "geistersegen": ("Geistersegen", "der erste Treffer des Drachen wird ignoriert"),
    "ring": ("Ring der Gier", "Schaden +3, Trefferpunkte −4"),
    "gnom": ("Brockelbock Balkenknick", "sein Hammer macht pro Runde 2 Schaden"),
    "begleiter": ("Edda", "die Geisterbegleiterin macht pro Runde 2 Schaden"),
    "klinge": ("Drachentöter-Klinge", "Schaden +3"),
    "rolle": ("Vertragsrolle des Magiers", "der Drache macht 1 Schaden weniger je Treffer"),
    "handschuh": ("Handschuh der Riesenkraft", "Angriffswürfe +2"),
}
# Schlosscode: Die Lehrkraft gibt einen Zettel aus der Truhe nach geglücktem Wurf (W20 + Geschicklichkeit, Dieb +2, mindestens 12).
# Welcher Gegenstand daraus wird, hängt von der Wahl an Station 5 ab.
SCHLOSSGEGENSTAND = {"A": "klinge", "B": "rolle", "C": "handschuh"}
MAX_SCHLOSSFEHLER = 3
SCHLOSS_ANZAHL = 32
# Auswahlaufgaben der Klausur, die am Dungeonmaster geprüft werden: je Station die Quelle im Heft,
# die Zahl der Aussagen und die richtigen Aussagen (Nummern in der Reihenfolge der Gruppe).
AUSWAHL = {
    1: {"A": ("1.2", 6, {1, 2, 4}), "B": ("1.2", 6, {2, 3, 5})},
    2: {"A": ("2.3 a)", 6, {1, 3, 5, 6}), "B": ("2.3 b)", 4, {1, 3})},
    3: {"A": ("3.1 b)", 4, {1, 4}), "B": ("3.1 b)", 4, {2, 3})},
    4: {"A": ("4.2", 5, {1, 2, 5}), "B": ("4.2", 5, {2, 3, 5})},
    # Vor dem Drachen: der jeweils andere Block aus 2.3 (im Heft nicht markiert)
    5: {"A": ("2.3 b)", 4, {3, 4}), "B": ("2.3 a)", 6, {2, 3, 4, 6})},
}
ENTSCHEIDUNG = {1: True, 3: True, 5: True}
FALLENSCHADEN = 1
STATIONSNAMEN = {1: "Das Tor", 2: "Die Schreibstube", 3: "Das Archiv",
                 4: "Die Fallenkammer", 5: "Siebelzahns Hort", 6: "Der Endkampf"}
# Endkampf: drei Handlungen je Angriff (A Angriff, B Deckung, C List).
HANDLUNGEN = ("Angriff", "Deckung", "List")
HANDLUNGSHINWEIS = (
    "Angriffswurf ab 12. Ein Treffer wirkt stark, aber Siebelzahn schlägt zurück.",
    "Sicher: Siebelzahns Schaden sinkt um 3, und dein nächster Treffer richtet 4 Schaden mehr an.",
    "Probe auf %s ab 12. Gelingt sie, weichst du aus und triffst.",
)
ANGRIFFSWURF = 12
LISTPROBE = 12
WUCHT = 2        # Zusatzschaden eines Angriffs
DECKUNG = 3      # Schaden, den eine Deckung abfängt
LUECKE = 4       # Zusatzschaden des nächsten Treffers nach einer Deckung
DRACHE = 6       # Grundschaden des Drachen, dazu die Nummer der Runde


def auswahl(gruppe, n):
    """(Quelle im Heft, Anzahl der Aussagen, richtige Aussagen) der Station oder None."""
    return AUSWAHL.get(n, {}).get(gruppe)


# Orte auf der Karte (Anteil von Breite und Höhe): 0 = Start, 1 bis 6 = Stationen
ORTE = {
    0: ("Treppenhalle", 0.694, 0.207),
    1: ("Wendelgang", 0.523, 0.305),
    2: ("Vorhalle", 0.262, 0.568),
    3: ("Rundsaal", 0.259, 0.171),
    4: ("Vorratshalle", 0.445, 0.616),
    5: ("Langer Gang", 0.274, 0.714),
    6: ("Schatzkammer", 0.140, 0.849),
}


def neue_codes(anzahl, seed):
    zufall = random.Random(seed)
    codes = []
    while len(codes) < anzahl:
        code = "".join(zufall.choice(ALPHABET) for _ in range(3))
        if code not in codes:
            codes.append(code)
    return codes


def neuer_zustand():
    return {"start": False, "eig": [0, 0, 0, 0], "klasse": 0, "hp_max": 20, "hp": 20,
            "schaden": 4, "items": [], "quellen": [], "station": 1, "volk": 1,
            "wahl": {}, "fertig": False, "ergebnis": "", "schritte": 0, "wurzel": "",
            "gefallen": {}}


class Kampagne:
    def __init__(self, zustandsdatei, startcodes, testcodes=(), tan_geheim="nur-zum-Testen"):
        self._datei = Path(zustandsdatei)
        self._tan_geheim = tan_geheim.encode("utf-8")
        self._sperre = threading.RLock()  # re-entrant: uebersicht() läuft auch innerhalb gesperrter Methoden
        self._codes = {}
        if self._datei.exists():
            self._codes = json.loads(self._datei.read_text(encoding="utf-8"))
        for e in self._codes.values():  # Zustände aus früheren Versionen ergänzen
            z = e["z"]
            z.setdefault("klasse", z.get("fert", 0))
            z.setdefault("volk", 1)
            z["items"] = [i for i in z["items"] if i in GEGENSTAENDE]
        for code in startcodes:
            if code not in self._codes:
                z = neuer_zustand()
                z["wurzel"] = code
                self._codes[code] = {"z": z, "genutzt": None}
        self._startcodes = list(startcodes)
        # Druckreihenfolge der 32 Startkarten. Testkarten laufen in Gruppe A.
        self._plaetze = {code: i for i, code in enumerate(self._startcodes)}
        self._testcodes = [c for c in testcodes if c not in self._startcodes]
        for code in self._testcodes:
            if code not in self._codes:
                z = neuer_zustand()
                z["wurzel"] = code
                self._codes[code] = {"z": z, "genutzt": None}

        # Alle Folgeschlüssel in stabiler Reihenfolge reservieren. Die Rechnung
        # hängt nur an den Startcodes und dem Geheimnis, damit ein Neustart
        # dieselben Codes vergibt wie der erste Lauf.
        self._folgecodes = {}
        belegt = set(self._startcodes) | set(self._testcodes)
        for wurzel in sorted(self._startcodes + self._testcodes):
            for station in range(1, len(ZEILEN)):
                versuch = 0
                while True:
                    daten = f"station:{wurzel}:{station}:{versuch}".encode()
                    digest = hmac.new(self._tan_geheim, daten, hashlib.sha256).digest()
                    kandidat = "".join(ALPHABET[b % len(ALPHABET)] for b in digest[:3])
                    if kandidat not in belegt:
                        break
                    versuch += 1
                self._folgecodes[wurzel, station] = kandidat
                belegt.add(kandidat)

    @staticmethod
    def zeile(z):
        """Welcher Teil der Karte ist dran? 0 = Start, 1 bis 5 = Stationen, 6 = Endkampf (Index in ZEILEN)."""
        return z["station"] if z["start"] else 0

    def tans(self, wurzel):
        """Alle sieben TANs einer Karte in der Reihenfolge von ZEILEN. Auf einer Karte kommt keine TAN zweimal vor."""
        liste = []
        for zeile in range(len(ZEILEN)):
            versuch = 0
            while True:
                daten = ("tan:%s:%d:%d" % (wurzel, zeile, versuch)).encode("utf-8")
                digest = hmac.new(self._tan_geheim, daten, hashlib.sha256).digest()
                kandidat = "".join(ALPHABET[b % len(ALPHABET)] for b in digest[:3])
                if kandidat not in liste:
                    break
                versuch += 1
            liste.append(kandidat)
        return liste

    def tan(self, wurzel, zeile):
        """TAN der Karte für einen Teil: jede Karte hat je Teil eine eigene, die nur dort gilt."""
        return self.tans(wurzel)[zeile]

    def tan_zu(self, code):
        """Die TAN, die der Stand dieses Codes jetzt verlangt (None, wenn der Code unbekannt oder fertig ist)."""
        with self._sperre:
            e = self._codes.get((code or "").strip().upper())
            if e is None or e["z"]["fertig"]:
                return None
            return self.tan(e["z"]["wurzel"], self.zeile(e["z"]))

    def zeile_von(self, code):
        """Index des Teils (siehe `zeile`), den dieser Code gerade öffnet (None, wenn unbekannt)."""
        with self._sperre:
            e = self._codes.get((code or "").strip().upper())
            return self.zeile(e["z"]) if e else None

    def teil_von(self, code):
        """Name des Teils, den dieser Code gerade öffnet, etwa „Station 2“ (None, wenn unbekannt)."""
        zeile = self.zeile_von(code)
        return None if zeile is None else ZEILEN[zeile]

    def schlosscodes(self, anzahl=SCHLOSS_ANZAHL):
        """Vorrat einmalig nutzbarer Schlosscodes (fünf Zeichen) zum Ausschneiden, aus TAN_GEHEIM abgeleitet."""
        codes, i = [], 0
        while len(codes) < anzahl:
            digest = hmac.new(self._tan_geheim, ("schloss:%d" % i).encode("utf-8"), hashlib.sha256).digest()
            code = "".join(ALPHABET[b % len(ALPHABET)] for b in digest[:5])
            if code not in codes:
                codes.append(code)
            i += 1
        return codes

    def _schloss_datei(self):
        return self._datei.with_name(self._datei.stem + "-schloss.json")

    def _schloss_benutzt(self):
        try:
            return json.loads(self._schloss_datei().read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def _speichere_schloesser(self, benutzt):
        datei = self._schloss_datei()
        tmp = datei.with_suffix(".tmp")
        tmp.write_text(json.dumps(benutzt), encoding="utf-8")
        tmp.replace(datei)

    def offener_code(self, startcode):
        """Der Code, unter dem der aktuelle Stand dieses Bogens liegt (None, wenn keiner offen ist)."""
        with self._sperre:
            for code, e in self._codes.items():
                if e["z"]["wurzel"] == startcode and e["genutzt"] is None:
                    return code
            return None

    def karte(self, startcode):
        """Der Startcode einer Karte, sonst None. Er gilt für die ganze Klausur."""
        startcode = (startcode or "").strip().upper()
        return startcode if startcode in self._startcodes or startcode in self._testcodes else None

    def wurzel_von(self, code):
        """Der Startcode der Karte, zu der ein interner Kettencode gehört (None, wenn unbekannt)."""
        with self._sperre:
            e = self._codes.get((code or "").strip().upper())
            return e["z"]["wurzel"] if e else None

    def stand_code(self, startcode):
        """Der Code mit dem aktuellen Stand dieser Karte, auch nach dem Ende (None, wenn unbekannt)."""
        offen = self.offener_code(startcode)
        if offen:
            return offen
        letzte = None
        with self._sperre:
            for code, e in self._codes.items():
                z = e["z"]
                if z["wurzel"] == startcode and (letzte is None or z["schritte"] >= self._codes[letzte]["z"]["schritte"]):
                    letzte = code
        return letzte

    @property
    def testcodes(self):
        return list(self._testcodes)

    def zuruecksetzen(self, testcode):
        """Setzt einen Lehrer-Testcode auf den Anfang zurück (löscht die ganze Kette)."""
        with self._sperre:
            if testcode not in self._testcodes:
                return False
            benutzt = self._schloss_benutzt()
            rest = {k: v for k, v in benutzt.items() if v != testcode}
            if len(rest) != len(benutzt):
                self._speichere_schloesser(rest)
            for code in [c for c, e in self._codes.items() if e["z"]["wurzel"] == testcode]:
                del self._codes[code]
            z = neuer_zustand()
            z["wurzel"] = testcode
            self._codes[testcode] = {"z": z, "genutzt": None}
            self.speichern()
            return True

    def geschichte(self, wurzel):
        """Namen und Angriffe der Figuren (für alle gleich). Den Verlauf bestimmt die Wahl des Spielers."""
        return BASIS

    @staticmethod
    def _chronik(z, n, kapitel, zeilen):
        """Hält den erzählten Text eines Abschnitts im Spielstand fest (Station 0 = Abstieg, 6 = Endkampf).

        Er bleibt auch erhalten, wenn die Erzählung später umgebaut wird, und lässt sich
        zusammen mit den Erfolgen und den Spuren (`z["spuren"]`) ausdrucken.
        """
        chronik = z.setdefault("chronik", [])
        chronik[:] = [e for e in chronik if e["n"] != n]
        chronik.append({"n": n, "kapitel": kapitel, "zeilen": [t for t in zeilen if t]})

    def chronik(self, wurzel, namen=None):
        """Die gespeicherte Geschichte einer Karte: Abschnitte, Spuren (als Text) und Erfolge.

        `namen` ordnet Startcodes echte Namen zu (nur für den Ausdruck durch die Lehrkraft);
        ohne sie stehen Volk und Klasse im Text.
        """
        namen = namen or {}
        for w, _, z in self.uebersicht():
            if w == wurzel:
                break
        else:
            return None
        abschnitte = []
        for e in sorted(z.get("chronik", []), key=lambda e: e["n"]):
            fund = [spuren.text(s, namen.get(s["von"])) for s in z.get("spuren", {}).get(str(e["n"]), [])]
            abschnitte.append({"n": e["n"], "kapitel": e["kapitel"], "spuren": fund, "zeilen": e["zeilen"]})
        return {"start": wurzel, "name": namen.get(wurzel), "klasse": KLASSEN.get(z["klasse"], ""),
                "volk": geschichten.VOELKER[z["volk"]], "ergebnis": z["ergebnis"],
                "erfolge": sammlung(z), "abschnitte": abschnitte}

    def gruppe(self, wurzel):
        return "B" if self._plaetze.get(wurzel, 0) % 32 >= 16 else "A"

    @property
    def startcodes(self):
        """Die Startcodes aller Karten in Druckreihenfolge (unveränderlich)."""
        return tuple(self._startcodes)

    def maske(self, code):
        """Was soll die Eingabemaske zu diesem Code zeigen?"""
        eintrag = self._codes.get(code.strip().upper())
        if eintrag is None:
            return {"art": "unbekannt"}
        z = eintrag["z"]
        if z["fertig"]:  # vor "benutzt": der letzte Code gilt nach dem Endkampf als verbraucht
            return {"art": "fertig"}
        if eintrag["genutzt"] is not None:
            return {"art": "benutzt"}
        gruppe = self.gruppe(z["wurzel"])
        story = dict(self.geschichte(z["wurzel"]), e1=geschichten.einleitung(1, z) if z["start"] else "",
                     e3=geschichten.einleitung(3, z) if z["start"] else "", e5=geschichten.einleitung(5, z) if z["start"] else "")
        if not z["start"]:
            return {"art": "start", "gruppe": gruppe}
        n = z["station"]
        story["spur"] = spuren.texte(z, n) if spuren.aktiv() else []
        if n == 3 and geschichten.gnom_im_archiv(z):
            story["g"] = "Edda und Brockelbock"
            story["gnom"] = True
        return {"art": "station", "gruppe": gruppe, "n": n, "eig": z["eig"],
                "runde": z.get("runde", 0) + 1, "story": story}

    def info(self, code):
        """Stand zu einem Code für die Anzeige (Karte, Heldenbogen) oder None."""
        eintrag = self._codes.get(code.strip().upper())
        if eintrag is None:
            return None
        z = eintrag["z"]
        ort = 0
        if z["start"]:
            ort = min(z["station"], 6)
        return {"ort": ort, "erfolge": sammlung(z), "start": z["start"], "fertig": z["fertig"], "hp": z["hp"], "hp_max": z["hp_max"],
                "schaden": z["schaden"], "items": [GEGENSTAENDE[i][0] for i in z["items"]],
                "volk": geschichten.VOELKER[z["volk"]], "zuege": z.get("zuege", []), "klasse": KLASSEN.get(z["klasse"], ""),
                "eig": z["eig"], "boss": z.get("boss", [32])[0],
                "runde": z.get("runde", 0), "vorher": z.get("vorher"), "effekte": z.get("effekte", [])}

    def _vergleich(self, z):
        """Erfolge im Vergleich mit den anderen Spielenden. Sie werden nur einmal vergeben."""
        if not z["start"]:
            return []
        andere = [a for w, _, a in self.uebersicht() if w != z["wurzel"] and a["start"]]
        fund = []
        if z["station"] >= 6 and not any(a["station"] >= 6 for a in andere):
            fund.append("erster_hort")
        if z["fertig"]:
            if not any(a["fertig"] for a in andere):
                fund.append("erster_ziel")
            if len(andere) >= 4 and all(a["fertig"] for a in andere):
                fund.append("letzter_ziel")
        return fund

    def speichern(self):
        tmp = self._datei.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._codes, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self._datei)

    def uebersicht(self):
        """Pro Klausur (Startcode) der jeweils letzte Stand."""
        with self._sperre:
            ketten = {}
            for code, eintrag in self._codes.items():
                z = eintrag["z"]
                alt = ketten.get(z["wurzel"])
                if alt is None or z["schritte"] >= alt[1]["schritte"]:
                    ketten[z["wurzel"]] = (code, z)
            return [(w, ketten[w][0], ketten[w][1]) for w in self._startcodes if w in ketten]

    def eingabe(self, code, text, tan=None):
        """Gibt (zeilen, naechster_code oder None) zurück. Jeder Schritt verlangt die abgefragte TAN."""
        code = code.strip().upper()
        with self._sperre:
            eintrag = self._codes.get(code)
            if eintrag is None:
                return ["Unbekannter Code. Prüfe die drei Zeichen deiner Karte."], None
            if eintrag["genutzt"] is not None:
                return ["Dieser Code ist schon benutzt. Melde dich neu mit Startcode und TAN an."], None
            z = copy.deepcopy(eintrag["z"])
            for k in ("gefallen",):
                z.setdefault(k, {})
            if z["fertig"]:
                return ["Du hast den Dungeon abgeschlossen. " + z["ergebnis"], status(z)], None
            erwartet = self.tan(z["wurzel"], self.zeile(z))
            if not tan or not tan.strip():
                return ["Gib die TAN deiner Karte ein."], None
            if tan.strip().upper() != erwartet:
                return ["Falsche TAN. Prüfe die TAN auf deiner Karte."], None
            vorher = (z["start"], z["station"], z.get("runde", 0))
            if not z["start"]:
                zeilen, verbrauchen = self._start(z, text)
            else:
                zeilen, verbrauchen = self._station(z, text)
            zeilen.append(status(z))
            if (z["start"], z["station"], z.get("runde", 0)) != vorher:
                # Zeitpunkt je Station ("1" bis "6", im Endkampf "e1" bis "e4"), nur für Erfolge
                marke = "e%d" % z["runde"] if z["station"] >= 6 and z.get("runde") else str(z["station"])
                z.setdefault("zeiten", {})[marke] = round(time.time())
            else:
                z["fehlversuche"] = z.get("fehlversuche", 0) + 1  # Formatfehler ohne Folgen
            z["trophaeen"] = sammlung(z, self._vergleich(z))  # einmal erreicht, bleibt erreicht
            if not verbrauchen:
                eintrag["z"] = z  # Trefferpunkte und Versuche bleiben erhalten, der Code ebenfalls
                self.speichern()
                return zeilen, None
            z["schritte"] += 1
            if z["fertig"]:
                eintrag["z"] = z
                eintrag["genutzt"] = {"zeilen": zeilen, "naechster": None}
                self.speichern()
                return zeilen, None
            if spuren.aktiv() and z["start"]:
                z.setdefault("spuren", {})[str(z["station"])] = spuren.ziehe(self.uebersicht(), z, z["station"])
            naechster = self._folgecodes[z["wurzel"], z["station"]]
            self._codes[naechster] = {"z": z, "genutzt": None}
            eintrag["genutzt"] = {"zeilen": zeilen, "naechster": naechster}
            self.speichern()
            return zeilen, naechster

    def _start(self, z, text):
        zahlen = [int(x) for x in re.findall(r"[+\-−]?\d+", text.replace("−", "-"))]
        if len(zahlen) == 5:  # Kompatibilität mit älteren lokalen Eingaben
            zahlen.append(1)
        if (len(zahlen) != 6 or sorted(zahlen[:4]) != [-2, -1, 1, 2]
                or zahlen[4] not in KLASSEN or zahlen[5] not in geschichten.VOELKER):
            return (["Wähle Stärke, Geschicklichkeit, Intelligenz, Charisma, "
                     "Klasse und Volk. Jeder Wert +2, +1, −1, −2 kommt genau einmal vor."], False)
        z["eig"] = zahlen[:4]
        z["klasse"], z["volk"] = zahlen[4:]
        z["beginn"] = time.time()
        z["hp_max"] = z["hp"] = 20 + 2 * z["eig"][0]
        z["schaden"] = 4 + z["eig"][0]
        z["start"] = True
        beginn = geschichten.start(z)
        self._chronik(z, 0, "Der Abstieg", beginn)
        return ["Held angelegt. Klasse: " + KLASSEN[z["klasse"]]] + geschichten.stimmung(beginn), True

    def _lies(self, n, gruppe, text):
        """Zerlegt die Eingabe: (Zahl der Fackeln, Buchstabe der Entscheidung) oder None bei falschem Format."""
        teile = [t for t in re.split(r"[\s,;]+", text.strip().upper()) if t]
        gewaehlt = 0
        if auswahl(gruppe, n):
            if not teile or not re.fullmatch(r"S\d*", teile[0]):
                return None
            anzahl = auswahl(gruppe, n)[1]
            ziffern = teile.pop(0)[1:]
            gewaehlt = int(ziffern) if ziffern else 0  # Anzahl der Fackeln
            if len(ziffern) > 2 or not 0 <= gewaehlt <= anzahl:
                return None
        buchstabe = ""
        if n in ENTSCHEIDUNG:
            if len(teile) != 1 or teile[0] not in ("A", "B", "C"):
                return None
            buchstabe, teile = teile[0], []
        if teile:
            return None
        return gewaehlt, buchstabe

    def _formathilfe(self, n):
        return "Prüfe die Eingaben für Station %d." % n

    def _station(self, z, text):
        n = z["station"]
        if n == 6:
            return self._endkampf(z, text)
        gruppe = self.gruppe(z["wurzel"])
        story = self.geschichte(z["wurzel"])
        einleitung = [geschichten.einleitung(n, z)] if n in (1, 3, 5) else []
        gelesen = self._lies(n, gruppe, text)
        if gelesen is None:
            return [self._formathilfe(n)], False
        gewaehlt, buchstabe = gelesen
        kopf = ["Station %d – %s" % (n, STATIONSNAMEN[n])]
        if n == 5:
            ergebnis, verbrauchen = self._drache(z, buchstabe, story, einleitung)
            if not verbrauchen:
                return kopf + ergebnis, False
        if n == 5:
            quelle, _, richtig = auswahl(gruppe, n)
            falsch = abs(gewaehlt - len(richtig))
            fackeln = []
            if falsch:
                z["gefallen"]["5"] = falsch
                fackeln.append(geschichten.erz(geschichten.patzer(5, z)))
                fackeln.append("Falle! Bei %s stimmt die Anzahl der Fackeln nicht (um %d daneben). Die Fackeln werden nur einmal geprüft, eine Korrektur ist nicht möglich." % (
                    quelle, falsch))
                fackeln.append(self._verliere(z, FALLENSCHADEN * falsch))
            else:
                fackeln.append("Die Anzahl der Fackeln stimmt.")
            return kopf + ergebnis[:-1] + fackeln + ergebnis[-1:], True
        if n == 1 and buchstabe == "B" and z["eig"][0] < 1:
            return kopf + ["Du bist zu schwach, das Tor aufzustemmen (Stärke +1 nötig). Wähle A oder C."], False
        quelle, _, richtig = auswahl(gruppe, n)
        falsch = abs(gewaehlt - len(richtig))  # jede Fackel zu viel oder zu wenig zählt als ein Fehler
        erzaehlung, meldungen = [], []
        if falsch:
            z["gefallen"][str(n)] = falsch
            erzaehlung.append(geschichten.patzer(n, z))
            meldungen.append("Falle! Bei %s stimmt die Anzahl der Fackeln nicht (um %d daneben). Die Fackeln werden nur einmal geprüft, eine Korrektur ist nicht möglich." % (
                quelle, falsch))
            schaden = FALLENSCHADEN * falsch
            if n == 4 and z["eig"][1] == 2:
                meldungen.append("Geschicklichkeit +2: Du weichst aus und vermeidest 1 Schaden.")
                schaden -= 1
            if schaden:
                meldungen.append(self._verliere(z, schaden))
            meldungen.append("Du erhältst keinen Heiltrank." if n == 2 else "Du erhältst keinen Ausrüstungsgegenstand aus dieser Falle.")
        else:
            meldungen.append("Die Anzahl der Fackeln stimmt.")
            meldungen += self._gib(z, {1: "schwert", 2: "heiltrank", 3: "schild", 4: "seil"}[n], "u%d" % n)
        if n in (1, 3):
            meldungen += self._wahl(z, n, buchstabe, story)
        erzaehlung += {1: geschichten.nach1, 2: geschichten.nach2, 3: geschichten.nach3, 4: geschichten.nach4}[n](z)
        self._chronik(z, n, STATIONSNAMEN[n], einleitung + erzaehlung)
        z["station"] = n + 1
        return kopf + geschichten.stimmung(erzaehlung) + meldungen + [
            "Weiter zu Station %d." % z["station"]], True

    def _gib(self, z, schluessel, quelle):
        if quelle in z["quellen"]:
            return []
        z["quellen"].append(quelle)
        name, wirkung = GEGENSTAENDE[schluessel]
        if schluessel in ("gnom", "begleiter") and z["eig"][3] == 2:
            wirkung = "durch Charisma +2 pro Runde 3 Schaden"
        z["items"].append(schluessel)
        if schluessel == "schwert":
            z["schaden"] += 2
        if schluessel == "klinge":
            z["schaden"] += 3
        if schluessel == "ring":
            z["schaden"] += 3
            z["hp_max"] -= 4
            z["hp"] = max(1, z["hp"] - 4)
        if schluessel in ("gnom", "begleiter", "geistersegen"):
            art = {"gnom": "Begleiter", "begleiter": "Begleiterin", "geistersegen": "Schutz"}[schluessel]
            return [f"{art}: {name} ({wirkung})."]
        return ["Gegenstand: %s (%s)." % (name, wirkung)]

    def _verliere(self, z, menge):
        verlust = min(menge, z["hp"] - 1)
        z["hp"] -= verlust
        if not verlust:
            return "Dein letzter Trefferpunkt bleibt dir bis zum Endkampf erhalten."
        return f"Du verlierst {verlust} Trefferpunkt{'e' if verlust != 1 else ''}."

    def _probe(self, z, eig_index, schwelle, begegnung):
        tor = begegnung == "wächter"
        grund = ""
        if tor and z["eig"][eig_index] in (2, -2):
            grund = "Vorteil durch Intelligenz" if z["eig"][eig_index] == 2 else "Nachteil durch Intelligenz"
        elif not tor:
            if "ring" in z["items"]:
                grund = "Nachteil durch den Ring der Gier"
            elif "gnom" in z["items"]:
                grund = "Vorteil durch Brockelbock"
            elif "siegel" in z["items"] or "begleiter" in z["items"]:
                grund = "Vorteil durch " + ("Edda" if "begleiter" in z["items"] else "das Siegel")
        wuerfe = [random.randint(1, 20) for _ in range(2 if grund else 1)]
        wurf = min(wuerfe) if grund.startswith("Nachteil") else max(wuerfe)
        if wurf in (1, 20):
            z.setdefault("natur", {})[str(z["station"])] = wurf
        wert = z["eig"][eig_index]
        bonus = 2 if begegnung == ("wächter" if z["klasse"] in (1, 2, 5, 7) else "drache") else 0
        summe = wurf + wert + bonus
        text = f"Probe: W20 = {wurf}"
        if grund:
            text += f" ({wuerfe[0]}/{wuerfe[1]}) · {grund}"
        text += f" · {EIGENSCHAFTEN[eig_index]} {wert:+d} · Klassenbonus +{bonus} = {summe} gegen {schwelle}"
        text += " · " + {1: "Patzer!", 20: "Kritischer Erfolg!"}.get(wurf, "Geschafft!" if summe >= schwelle else "Misslungen")
        return summe >= schwelle, text

    def _wahl(self, z, n, buchstabe, story):
        zeilen = []
        if n == 1:
            if buchstabe == "A":
                zeilen += self._gib(z, "siegel", "e1")
            elif buchstabe == "B":
                z["quellen"].append("e1")
                z["schaden"] += 1
                zeilen.append("Dein Schaden steigt um 1.")
            else:
                ok, text = self._probe(z, 2, 12, "wächter")
                z.setdefault("proben", {})["1"] = ok
                zeilen.append(text)
                if ok:
                    zeilen += self._gib(z, "siegel", "e1")
                    zeilen += self._gib(z, "rune", "raetsel")
                else:
                    z["quellen"].append("e1")
                    zeilen.append(self._verliere(z, 2))
        else:
            if buchstabe == "A":
                zeilen += self._gib(z, "geistersegen", "e2")
            elif buchstabe == "B":
                zeilen += self._gib(z, "ring", "e2")
            else:
                begleiter = "gnom" if geschichten.gnom_im_archiv(z) else "begleiter"
                zeilen += self._gib(z, begleiter, "e2")
        z["wahl"][str(n)] = buchstabe
        return zeilen

    def _drache(self, z, buchstabe, story, einleitung=()):
        zeilen = []
        boss_hp = 32
        boss_abzug = 0
        if buchstabe == "A":
            zeilen.append("Schuppenlücke: Dein erster Angriff im Endkampf trifft automatisch.")
        elif buchstabe == "B":
            if z["eig"][3] < 1:
                return ["Dir fehlt das Charisma zum Verhandeln (Charisma +1 nötig). Wähle A oder C."], False
            zeilen.append("Vertrag: Der Drache macht 1 Schaden weniger je Treffer.")
            boss_abzug = 1
        else:
            ok, text = self._probe(z, 0, 14, "drache")
            z.setdefault("proben", {})["5"] = ok
            zeilen.append(text)
            if ok:
                zeilen.append("Der Drache beginnt den Endkampf mit 8 Trefferpunkten weniger.")
                boss_hp -= 8
            else:
                zeilen.append(self._verliere(z, 4))
        z["wahl"]["5"] = buchstabe
        z["boss"] = [boss_hp, boss_abzug]
        z["station"] = 6
        erzaehlung = geschichten.nach5(z)
        self._chronik(z, 5, STATIONSNAMEN[5], [*einleitung, *erzaehlung])
        zeilen = geschichten.stimmung(erzaehlung) + zeilen
        zeilen.append("Siebelzahn erwartet dich. Für den Endkampf wieder Startcode und TAN eingeben; die ersten beiden Angriffe gelten der Panzerung, danach fällt die Entscheidung. Jede richtige Antwort wehrt den Angriff ab und verursacht 4 Schaden.")
        return zeilen, True

    def _endkampf(self, z, text):
        t = "".join(re.split(r"[\s,;]+", text.strip().upper()))
        runde = z.get("runde", 0) + 1
        treffer = re.fullmatch(r"([1-4])([ABC])(?:K:([A-Z0-9]{1,5}))?", t)
        if not treffer or int(treffer[1]) != runde or (runde > 1 and treffer[3]):
            return [f"Wähle eine Handlung für Angriff {runde}. Prüfe gegebenenfalls den Schlosscode."], False
        stil, schloss = "ABC".index(treffer[2]), treffer[3]
        boss_hp, boss_abzug = z.get("boss", [32, 0])
        story = self.geschichte(z["wurzel"])
        zeilen = [f"Angriff {runde} – {story['a'][runde - 1]}"]
        if schloss:
            if z.get("schloss_fehler", 0) >= MAX_SCHLOSSFEHLER:
                return ["Der Schlosscode wird nicht mehr angenommen. Lass das Feld leer."], False
            benutzt = self._schloss_benutzt()
            if schloss not in self.schlosscodes(SCHLOSS_ANZAHL):
                z["schloss_fehler"] = z.get("schloss_fehler", 0) + 1
                return ["Der Schlosscode stimmt nicht. Prüfe den Zettel oder lass das Feld leer."], False
            if schloss in benutzt:
                z["schloss_fehler"] = z.get("schloss_fehler", 0) + 1
                return ["Dieser Schlosscode wurde schon benutzt. Lass das Feld leer."], False
            benutzt[schloss] = z["wurzel"]
            self._speichere_schloesser(benutzt)
            geg = SCHLOSSGEGENSTAND.get(z["wahl"].get("5"), "handschuh")
            zeilen.append("Der Schlosscode öffnet die Ausrüstungstruhe.")
            zeilen += self._gib(z, geg, "schloss")
        z["runde"] = runde
        z["vorher"] = [z["hp"], boss_hp]
        z["effekte"] = []
        zeilen.append(geschichten.erz(geschichten.ZUEGE[runde - 1]["ankuendigung"]))
        if runde == 3:
            rest = z.pop("ueberhang", 0)
            natur = z.get("natur", {})
            if natur.get("5") == 1:
                zeilen.append(geschichten.erz("Durch Siebelzahns Augen siehst du, wie er zum Flügelschlag ausholt. Du tauchst unter dem Flügel hindurch und hältst deine Position."))
                z["effekte"].append("Tausch-Rune · Flügelschlag umgangen")
            elif rest:
                abwehr = min(6, rest)
                rest -= abwehr
                zeilen.append(geschichten.erz(f"Siebelzahns Flügelschlag schleudert dich zurück. Er deckt die offene Flanke und fängt {abwehr} Punkte des vorgemerkten Schadens ab."))
                z["effekte"].append(f"Flügelschlag · {abwehr} abgewehrt")
            else:
                zeilen.append(geschichten.erz("Siebelzahns Flügelschlag wirbelt Goldstaub auf. Du gehst hinter einer Säule in Deckung."))
            if natur.get("1") == 20:
                boss_hp -= 3
                zeilen.append(geschichten.erz("Stein kracht auf Stein. Brokk springt vom Wehrgang und trifft Siebelzahns Schulter für 3 Schaden."))
                z["effekte"].append("Brokk · 3 Schaden")
            if rest:
                boss_hp -= rest
                z["effekte"].append(f"Panzerbruch · {rest} Schaden")
                zeilen.append(geschichten.erz(f"Die Schuppen brechen auf. Siebelzahn erleidet {rest} vorgemerkten Schaden."))
        boss_hp = self._zug(z, boss_hp, boss_abzug, stil, zeilen)
        z["boss"] = [max(0, boss_hp), boss_abzug]
        if z["boss"][0] <= 0 and z["hp"]:
            z.setdefault("siegrunde", runde)
        # 16 Panzerung + 16 Lebenspunkte. Überschuss wird zum Auftakt der
        # dritten Runde wirksam. Die Entscheidung fällt frühestens dann.
        if runde <= 2:
            if boss_hp < 16:
                z["ueberhang"] = min(15, z.get("ueberhang", 0) + 16 - boss_hp)
                z["boss"][0] = 16
                zeilen.append(f"Panzerung gebrochen. {z['ueberhang']} Schaden für Runde 3 vorgemerkt.")
            if not z["hp"]:
                z["hp"] = 1
                z["wirthschutz"] = True
                zeilen.append("Wirths Schutz hält dich bis zum Entscheidungskampf bei einem Trefferpunkt.")
            if runde == 2:
                zeilen.append(geschichten.erz("Wirth senkt den Schutzstab. Siebelzahn hebt ab. Der nächste Treffer kann den Kampf entscheiden."))
        if runde < 4 and z["hp"] and z["boss"][0] > 0:
            return zeilen, False
        if not z["hp"]:
            z["ergebnis"] = "Niederlage: Der Drache war stärker."
        elif z["boss"][0] <= 0:
            z["ergebnis"] = "Sieg: Der Drache ist besiegt."
        else:
            z["ergebnis"] = "Unentschieden: Beide sind erschöpft."
        ausklang = geschichten.ende(z)
        self._chronik(z, 6, STATIONSNAMEN[6], [z["ergebnis"], *ausklang])
        zeilen = [z["ergebnis"], *geschichten.stimmung(ausklang), *zeilen]
        zahl = [sum(1 for st, _ in z["zuege"] if st == k) for k in range(3)]
        zeilen.append("Endkampf nach %d Runden: %d× Angriff, %d× Deckung, %d× List." % (runde, *zahl))
        z["fertig"] = True
        z["station"] = 7
        return zeilen, True

    @staticmethod
    def _wurf(zeilen, titel, wurf, terme, schwelle, text_ok):
        """Eine Probezeile im Format der Anzeige. Gibt zurück, ob die Summe reicht."""
        summe = wurf + sum(wert for _, wert in terme)
        ok = summe >= schwelle
        zeilen.append(f"Probe: W20 = {wurf}{titel} · " + " · ".join(f"{name} {wert:+d}" for name, wert in terme)
                      + f" = {summe} gegen {schwelle} · " + (text_ok if ok else "Misslungen"))
        return ok

    def _zug(self, z, boss_hp, abzug, stil, zeilen):
        """Die gewählte Handlung der Runde: Angriff (0), Deckung (1) oder List (2) und Siebelzahns Antwort."""
        runde = z["runde"]
        items = z["items"]
        aktiv = z["effekte"].append
        verbraucht = z.setdefault("verbraucht", [])
        zug = geschichten.ZUEGE[runde - 1]
        _, tat, gelingt, misslingt = zug["optionen"][stil]
        zeilen.append(geschichten.erz(tat))
        treffer = ausweichen = False
        wucht = 0
        deckung = 0
        if stil == 1:
            ok = True
            deckung = DECKUNG
            z["luecke_offen"] = True
            aktiv(f"Deckung −{DECKUNG}")
        elif stil == 2:
            index = zug["liste"]
            wurf = random.randint(1, 20)
            ok = self._wurf(zeilen, "", wurf, [(EIGENSCHAFTEN[index], z["eig"][index])], LISTPROBE, "Geschafft!")
            treffer = ausweichen = ok
            if ok:
                aktiv(f"List · {EIGENSCHAFTEN[index]}")
        else:
            wucht = WUCHT
            terme = [("Geschicklichkeit", z["eig"][1])]
            if "handschuh" in items:
                terme.append(("Handschuh der Riesenkraft", 2))
            if z["eig"][2] == 2 and runde >= 3:
                terme.append(("Schwachstelle", 2))
                aktiv("Schwachstelle · Angriff +2")
            if "handschuh" in items:
                aktiv("Handschuh der Riesenkraft +2")
            if z.get("wahl", {}).get("5") == "A" and "luecke" not in verbraucht:
                verbraucht.append("luecke")
                aktiv("Schuppenlücke · sicherer Treffer")
                zeilen.append("Schuppenlücke: Dein erster Angriff trifft automatisch.")
                ok = True
            else:
                wurf = random.randint(1, 20)
                ok = sum(w for _, w in terme) + wurf >= ANGRIFFSWURF
                if not ok and "siegel" in items and "siegel" not in verbraucht:
                    verbraucht.append("siegel")
                    aktiv("Siegel · zweiter Versuch")
                    erster, wurf = wurf, random.randint(1, 20)
                    zeilen.append(f"Probe: W20 = {wurf} ({erster}/{wurf}) · Siegel: zweiter Versuch · "
                                  + " · ".join(f"{n} {w:+d}" for n, w in terme)
                                  + f" = {wurf + sum(w for _, w in terme)} gegen {ANGRIFFSWURF} · "
                                  + ("Treffer!" if wurf + sum(w for _, w in terme) >= ANGRIFFSWURF else "Misslungen"))
                    ok = wurf + sum(w for _, w in terme) >= ANGRIFFSWURF
                else:
                    self._wurf(zeilen, "", wurf, terme, ANGRIFFSWURF, "Treffer!")
            treffer = ok
        if not ok and runde == 1 and "seil" in items:
            misslingt = "Siebelzahn reißt an seinen Fesseln. Dein Versuch geht ins Leere."
        zeilen.append(geschichten.erz(gelingt if ok else misslingt))
        z.setdefault("zuege", []).append([stil, ok])
        if treffer:
            schaden = random.randint(1, 6) + z["schaden"] + wucht
            if z.pop("luecke_offen", False):
                schaden += LUECKE
                aktiv(f"Lücke · +{LUECKE} Schaden")
            boss_hp -= schaden
            zeilen.append(f"Du triffst Siebelzahn für {schaden} Schaden.")
            for item, wert in (("schwert", 2), ("ring", 3), ("klinge", 3)):
                if item in items:
                    aktiv(f"{GEGENSTAENDE[item][0]} +{wert}")
        if "gnom" in items or "begleiter" in items:
            hilfe = 3 if z["eig"][3] == 2 else 2
            boss_hp -= hilfe
            name = "Brockelbock · Hammerschlag" if "gnom" in items else "Edda"
            aktiv(f"{name} · {hilfe} Schaden")
            zeilen.append(f"{'Brockelbock' if 'gnom' in items else 'Edda'} hilft mit {hilfe} Schaden.")
        lebt = boss_hp > 0 or runde <= 2
        if ausweichen:
            zeilen.append("Siebelzahns Angriff geht ins Leere.")
        elif runde == 1 and "seil" in items:
            aktiv("Seil · Siebelzahn ist gefesselt")
            zeilen.append("Das Seil hält Siebelzahn fest. Er kann in dieser Runde nicht zuschlagen.")
        elif lebt:
            schaden = DRACHE + runde - abzug
            if abzug:
                aktiv("Vertrag −1")
            if stil == 2 and not ok:
                schaden += 1
            schaden -= deckung
            for item in ("schild", "rolle"):
                if item in items:
                    schaden -= 1
                    aktiv(GEGENSTAENDE[item][0] + " −1")
            schaden = max(0, schaden)
            if not schaden:
                zeilen.append("Siebelzahns Angriff richtet bei dir nichts aus.")
            elif "geistersegen" in items and "geistersegen" not in verbraucht:
                verbraucht.append("geistersegen")
                aktiv("Geistersegen · Treffer geblockt")
                zeilen.append("Der Geistersegen blockt Siebelzahns Treffer.")
            else:
                if "rune" in items and "rune" not in verbraucht:
                    verbraucht.append("rune")
                    schutz = min(2, schaden)
                    schaden -= schutz
                    aktiv(f"Schutzrune −{schutz}")
                z["hp"] -= schaden
                zeilen.append(f"Siebelzahn trifft dich für {schaden} Schaden.")
                if z["hp"] <= 8 and "heiltrank" in items and "heiltrank" not in verbraucht:
                    verbraucht.append("heiltrank")
                    heilung = min(10, z["hp_max"] - z["hp"])
                    z["hp"] += heilung
                    aktiv(f"Heiltrank +{heilung}")
                z["hp"] = max(0, z["hp"])
        return boss_hp


def status(z):
    if not z["start"]:
        return "Status: noch kein Held angelegt."
    namen = ", ".join(GEGENSTAENDE[i][0] for i in z["items"]) or "keine"
    return "Status: Trefferpunkte %d/%d · Schaden %d · Gegenstände: %s" % (z["hp"], z["hp_max"], z["schaden"], namen)


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        raise SystemExit("Aufruf: python3 kampagne.py ANZAHL SEED")
    anzahl = int(sys.argv[1])
    seed = int(sys.argv[2])
    for c in neue_codes(anzahl, seed):
        print(c)
