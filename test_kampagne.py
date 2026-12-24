from pathlib import Path
"""Schneller Selbsttest: python3 test_kampagne.py"""
import copy
import os
import tempfile
from unittest.mock import patch

from kampagne import ALPHABET, auswahl, Kampagne, neue_codes, KLASSEN, ZEILEN, WUCHT, LUECKE
from geschichten import ENDE_GNOM, ENDE_EDDA, ENDE_HORT, ENDE_PAKT, PREIS, KLASSE
from app import karte_html, maskenformular, text_aus_feldern, UEBERGABE, ABGEMELDET


def mit_tan(ka, code, text):
    """Die TAN, die der Stand dieses Codes gerade verlangt. An Station 5 ergänzt der Helfer die richtige Fackelzahl."""
    m = ka.maske(code)
    if m.get("art") == "station" and m["n"] == 5 and not text.upper().startswith("S"):
        text = "S%d %s" % (len(auswahl(m["gruppe"], 5)[2]), text)
    return ka.eingabe(code, text, ka.tan_zu(code))


def mit_tan_tan(ka, code):
    """Die TAN, die zu diesem Schritt gehört."""
    return ka.tan_zu(code)


def stimmung(zeilen):
    """Stimmungssätze ohne ihr Markierungszeichen; nur die Anzeige wertet es aus."""
    return [z[1:] if z.startswith("~") else z for z in zeilen]


def lauf():
    codes = neue_codes(5, 1)
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "z.json"), codes)
    c = codes[0]
    zeilen, n = mit_tan(ka, c, "1 2 -2 -1 4")
    assert n and "Held angelegt" in zeilen[0]
    zeilen2, n2 = mit_tan(ka, c, "irgendwas")
    assert n2 is None and "schon benutzt" in zeilen2[0], "alter Code verrät den neuen Code nicht"
    # TAN: fehlt oder falsch -> nichts passiert
    z, nn = ka.eingabe(n, "S3 A")
    assert nn is None and "Gib die TAN deiner Karte ein" in z[0], z
    z, nn = ka.eingabe(n, "S3 A", "AAAA")
    assert nn is None and "Falsche TAN" in z[0], z
    hp = ka.info(n)["hp"]
    assert ka.offener_code(codes[0]) == n and ka.info(n)["hp"] == hp, "das Nachsehen kostet nichts"
    assert ka.maske(n)["n"] == 1 and ka.tan(codes[0], 1) == mit_tan_tan(ka, n)
    # Station 1: Die Fackeln werden genau einmal geprüft. Fehler kosten je 1 HP, es gibt keine zweite Prüfung.
    hp = ka.info(n)["hp"]
    z, n = mit_tan(ka, n, "S2 A")
    assert n and any("um 1 daneben" in x for x in z), z
    assert not any("✘" in x for x in z), "es wird nicht verraten, welche Aussage falsch ist"
    assert any("verlierst 1 Trefferpunkt" in x for x in z), z
    assert ka.info(n)["hp"] == hp - 1 and "Rostiges Schwert" not in ka.info(n)["items"]
    # Formatfehler zählt nicht
    z, nn = mit_tan(ka, n, "S9")
    assert nn is None and "Station 2" in z[0]
    z, nn = mit_tan(ka, n, "135")
    assert nn is None and "Station 2" in z[0]
    z, n = mit_tan(ka, n, "S4")
    assert n and not any("Rätselfrage" in x for x in z), z
    maske = ka.maske(n)
    formular = maskenformular(maske, "TANX", "CODE")
    assert formular.count("<form ") == 1 and 'href="/abmelden"' in formular
    assert 'name="tan" value="TANX"' in formular and 'name="code" value="CODE"' in formular
    assert formular.count('name="a"') == 4 and 'class="fackel"' in formular
    assert "Rundsaal" in karte_html(ka.info(n))
    z, nn = mit_tan(ka, n, "S20 B")
    assert nn is None and not any("Falle!" in x for x in z)
    assert ka.maske(n)["n"] == 3
    maske = ka.maske(n)
    eingabe = text_aus_feldern(maske, {"a": ["4", "1"], "w": ["B"]})
    assert eingabe == "S2 B"
    z, n = mit_tan(ka, n, eingabe)
    assert n, z
    z, n = mit_tan(ka, n, "S3")
    assert n, z
    z, n = mit_tan(ka, n, "A")
    assert n and any("Für den Endkampf wieder Startcode und TAN eingeben" in x for x in z), z
    maske = ka.maske(n)
    formular = maskenformular(maske, "TANX", "CODE")
    assert "Feueratem" in formular and "Todesstoß" not in formular
    assert formular.count('type="radio"') == 3
    z, nn = mit_tan(ka, n, "BCA")
    assert nn is None and ka.maske(n)["runde"] == 1
    for i, antwort in enumerate("BCAB", 1):
        maske = ka.maske(n)
        assert maske["runde"] == i
        assert maske["story"]["a"][i-1] in maskenformular(maske, "TANX", "CODE")
        eingabe = text_aus_feldern(maske, {f"e{i}": [antwort]})
        assert eingabe == f"{i}{antwort}"
        z, nn = mit_tan(ka, n, eingabe)
        assert nn is None
        if ka.info(n)["fertig"]:
            break
        stand = ka.info(n)
        mit_tan(ka, n, eingabe)
        assert ka.info(n) == stand
    assert any("Endkampf nach" in x for x in z), z
    ende = [v for v in ka._codes.values() if v["z"]["fertig"]][0]["z"]
    assert 3 <= len(ende["zuege"]) <= 4 and i == len(ende["zuege"]), ende["zuege"]
    c2 = codes[1]
    z, n = mit_tan(ka, c2, "1 2 -2 -1 4")
    # Die Fackeln werden genau einmal geprüft: Fehler kosten je 1 HP, es gibt keine zweite Chance.
    z, nn = mit_tan(ka, n, "S2 A")
    assert nn and "keinen Ausrüstungsgegenstand" in " ".join(z), z
    assert ka.info(nn)["hp"] < ka.info(n)["hp"] and "Rostiges Schwert" not in ka.info(nn)["items"]
    for start, richtig in zip(codes[3:], (False, True)):
        _, c = mit_tan(ka, start, "1 2 -2 -1 4")
        _, c = mit_tan(ka, c, "S3 A")
        hp = ka.info(c)["hp"]
        antwort, weiter = mit_tan(ka, c, "S4" if richtig else "S3")
        assert weiter, antwort
        assert ("Heiltrank" in ka.info(weiter)["items"]) == richtig
        assert ka.info(weiter)["hp"] == (hp if richtig else hp - 1)
        assert ("Spinne erwischt" in " ".join(antwort)) == (not richtig)
        assert ka.eingabe(c, "S3", ka.tan_zu(c))[1] is None  # alter Code ist verbraucht
    # Falsche TANs bleiben folgenlos und werden nie gesperrt (alle Personen nutzen denselben Rechner).
    c3 = codes[2]
    for _ in range(60):
        z, nn = ka.eingabe(c3, "1 2 -2 -1 4", "AAAA")
        assert z[0].startswith("Falsche TAN") and nn is None
    z, nn = mit_tan(ka, c3, "1 2 -2 -1 4")
    assert nn, z
    assert ka.tan_zu(nn) != ka.tan_zu(c3), "der nächste Teil verlangt eine andere TAN"
    return True


def schloss():
    codes = neue_codes(3, 3)
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "z.json"), codes)
    for c, wahl, item in ((codes[0], "A", "Drachentöter-Klinge"), (codes[1], "C", "Handschuh der Riesenkraft")):
        z, n = mit_tan(ka, c, "1 2 -2 -1 4")
        for eingabe in ("S3 A", "S4", "S2 A", "S3", wahl):
            z, n = mit_tan(ka, n, eingabe)
            assert n, z
        assert ka.maske(n)["n"] == 6
        codes5 = ka.schlosscodes()
        assert len(set(codes5)) == 32 and all(len(x) == 5 for x in codes5)
        code = codes5[0] if c == codes[0] else codes5[1]
        z, nn = mit_tan(ka, n, "1B K:ZZZZZ")
        assert nn is None and "stimmt nicht" in z[0], z
        z, nn = mit_tan(ka, n, "1B K:" + code.lower())
        assert any("Schloss" in x for x in z) and any(item in x for x in z), z
        if c == codes[0]:
            erster = code
    # zweite Person mit demselben Code
    c3 = codes[2]
    z, n = mit_tan(ka, c3, "1 2 -2 -1 4")
    for eingabe in ("S3 A", "S4", "S2 A", "S3", "A"):
        z, n = mit_tan(ka, n, eingabe)
    z, nn = mit_tan(ka, n, "1B K:" + erster)
    assert nn is None and "schon benutzt" in z[0], z
    f = text_aus_feldern({"art": "station", "n": 6, "runde": 1, "gruppe": "A"}, {"e1": ["B"], "e2": ["C"], "e3": ["A"], "e4": ["B"], "k": ["abcd"]})
    assert f == "1BK:abcd"
    return True


def klassen_und_karten():
    with tempfile.TemporaryDirectory() as ordner:
        wurzeln = neue_codes(32, 99)
        datei = os.path.join(ordner, "spiel.json")
        ka = Kampagne(datei, wurzeln)
        plan = dict(ka._folgecodes)
        assert len(set(plan.values()) | set(wurzeln)) == 32 * 7
        assert Kampagne(datei, wurzeln[::-1])._folgecodes == plan
        for klasse, minuten in enumerate((59, 60, 74, 75, 90), 1):
            wurzel = code = wurzeln[klasse - 1]
            for i, antwort in enumerate((f"1 2 -2 -1 {klasse}", "S3 A", "S4",
                                          "S2 A", "S3", "S2 A", "1B", "2C", "3A", "4B")):
                maske = ka.maske(code)
                tan = ka.tan_zu(code)
                assert 'class="stimmung' not in maskenformular(maske, tan, code)
                if i == 1:
                    for _ in range(12):
                        assert ka.eingabe(code, "", tan)[1] is None
                    assert ka.maske(code) == maske
                with patch("kampagne.time.time", return_value=1000 + (60 * minuten if i == 6 else 0)):
                    zeilen, folge = ka.eingabe(code, antwort, tan)
                if i < 6:
                    assert folge == plan[wurzel, i + 1]
                    code = folge
                    ka = Kampagne(datei, wurzeln)
                    assert ka._folgecodes == plan
                    assert ka.info(code)["klasse"] == KLASSEN[klasse]
                elif i < 9:
                    ka = Kampagne(datei, wurzeln)
                    if ka.info(code)["fertig"]:
                        break
                    assert ka.maske(code)["runde"] == i - 4
                else:
                    assert folge is None
            assert ka.info(code)["fertig"]


def gruppen():
    with tempfile.TemporaryDirectory() as ordner:
        codes = neue_codes(32, 22)
        datei = os.path.join(ordner, "spiel.json")
        ka = Kampagne(datei, codes)
        for i, wurzel in enumerate(codes):
            gruppe = "A" if i < 16 else "B"
            code = wurzel
            eingaben = (("S3 A", "S4", "S2 A", "S3", "S2 A", "1B", "2C", "3A", "4B")
                        if gruppe == "A" else
                        ("S3 A", "S2", "S2 A", "S3", "S4 A", "1A", "2B", "3C", "4A"))
            for nr, antwort in enumerate(("1 2 -2 -1 5", *eingaben)):
                m = ka.maske(code)
                if m["art"] == "fertig":
                    break
                assert m["gruppe"] == gruppe
                assert "Gruppe " + gruppe in maskenformular(m, ka.tan_zu(code), code)
                if nr == 1:
                    assert auswahl(gruppe, 1) == ("1.2", 6, {1, 2, 4} if gruppe == "A" else {2, 3, 5})
                    assert maskenformular(m, "TANX", "CODE").count('class="fackel"') == 6
                    assert ka._lies(1, gruppe, "S6 A") == (6, "A")
                    assert ka._lies(1, gruppe, "S7 A") is None
                if nr == 4:
                    assert auswahl(gruppe, 4)[0] == "4.2"
                    assert "4.2" in maskenformular(m, "TANX", "CODE")
                if nr == 2:
                    quelle, anzahl, richtig = auswahl(gruppe, 2)
                    assert (quelle, anzahl, richtig) == (("2.3 a)", 6, {1, 3, 5, 6}) if gruppe == "A"
                                                       else ("2.3 b)", 4, {1, 3}))
                    assert maskenformular(m, "TANX", "CODE").count('class="fackel"') == anzahl
                if i == 16 and nr == 1:
                    assert auswahl("B", 1)[2] != auswahl("A", 1)[2]
                zeilen, folge = mit_tan(ka, code, antwort)
                if nr < 6:
                    assert folge and not any("Falle!" in x for x in zeilen)
                    code = folge
            assert ka.info(code)["fertig"]


def geschichten(tmp):
    """Die Geschichte entwickelt sich je nach Klasse, Eigenschaften und Entscheidungen verschieden."""
    wurzeln = neue_codes(32, 1)
    from geschichten import SPUR, ARCHIV, AUFLOESUNG, VOELKER, HERKUNFT, HEIMWEG
    from itertools import product
    texte = set()
    for klasse, volk in product(KLASSEN, VOELKER):
        for w1 in "ABC":
            for w3 in "ABC":
                for w5 in "ABC":
                    ka = Kampagne(tmp / ("g%d%d%s%s%s.json" % (klasse, volk, w1, w3, w5)), wurzeln)
                    c = wurzeln[klasse]
                    zeilen = []
                    # Alle Wege freischalten, statt bei zu wenig Charisma in Station 5 zu bleiben.
                    eig = "2 -1 -2 1"
                    with patch("kampagne.random.randint", side_effect=lambda a, b: min(16, b)):
                        for text in (f"{eig} {klasse} {volk}", "S3 " + w1, "S4", "S2 " + w3, "S3", w5, "1B", "2C", "3A", "4B"):
                            z, n = mit_tan(ka, c, text)
                            zeilen += stimmung(z)
                            c = n or c
                            if ka.info(c)["fertig"]:
                                break
                    assert ka.info(c)["fertig"], (klasse, w1, w3, w5)
                    assert HERKUNFT[volk] in zeilen and HEIMWEG[volk] in stimmung(z)
                    assert ka.info(c)["volk"] == VOELKER[volk]
                    gnom = w1 == "B" and w3 == "C"
                    assert (ENDE_GNOM in stimmung(z)) == gnom
                    assert [t for t in stimmung(z) if t in ENDE_EDDA.values()] == ([] if gnom else [ENDE_EDDA[w3]])
                    assert (ENDE_HORT in stimmung(z)) == (w5 == "A")
                    assert (ENDE_PAKT in stimmung(z)) == (w5 == "B")
                    assert [t for t in stimmung(z) if t in PREIS.values()] == [PREIS[KLASSE[klasse]]]
                    assert any("Tschiegnar" in t and "Clenkey" in t for t in zeilen)
                    for teil in (SPUR, ARCHIV, AUFLOESUNG):
                        assert [x for x in zeilen if x in teil.values()] == [teil[KLASSE[klasse]]]
                    texte.add("\n".join(x for x in zeilen if not x.startswith(("Status", "Probe", "Station", "Gegenstand", "Weiter", "Bei der", "Held", "Endkampf", "Mit dem", "Rätsel", "Du verlierst"))))
    assert len(texte) == len(KLASSEN) * len(VOELKER) * 27, len(texte)


def wendungen_und_kampf(tmp):
    from app import arena
    from geschichten import WENDUNG, NACHSPIEL
    for i, wert in enumerate((1, 20)):
        wurzel = neue_codes(1, 41)[0]
        ka = Kampagne(tmp / f"wurf{i}.json", [wurzel])
        _, c = mit_tan(ka, wurzel, "1 -1 -2 2 3" if i == 0 else "1 -1 2 -2 3")
        with patch("kampagne.random.randint", side_effect=[20, 1]):
            z, c = mit_tan(ka, c, "S3 C")
        assert WENDUNG[1, wert] in stimmung(z)
        assert ("Brokks Schutzrune" in ka.info(c)["items"]) == (wert == 20)
        assert ("Siegel von Usingen" in ka.info(c)["items"]) == (wert == 20)
        for schritt in ("S4", "S2 B" if i == 0 else "S2 C", "S3"):
            _, c = mit_tan(ka, c, schritt)
        with patch("kampagne.random.randint", side_effect=[1, 20]):
            z, c = mit_tan(ka, c, "C")
        assert WENDUNG[5, wert] in stimmung(z)
        assert "Tausch-Rune" in " ".join(stimmung(z)[:stimmung(z).index(WENDUNG[5, wert])])
        assert "Clenkey" in " ".join(z) and "Tschiegnar" in " ".join(z)
        assert ("unter Eid" in " ".join(z)) == (wert == 20)
        with patch("kampagne.random.randint", return_value=1):
            for nr, a in enumerate("BCAB", 1):
                z, _ = mit_tan(ka, c, f"{nr}{a}")
                if nr == 3:
                    assert any(("Tausch-Rune" if wert == 1 else "Brokk") in t for t in ka.info(c)["effekte"])
                if ka.info(c)["fertig"]:
                    break
        assert all(NACHSPIEL[n, wert] in stimmung(z) for n in (1, 5))

    for i, (ergebnis, antworten, wurf) in enumerate((
        ("Sieg", "AAAA", 16), ("Unentschieden", "BBBB", 1), ("Niederlage", "AAAA", 1)
    )):
        wurzel = neue_codes(1, 72)[0]
        ka = Kampagne(tmp / f"ausgang{i}.json", [wurzel])
        c = wurzel
        for eingabe in ("1 2 -2 -1 1", "S3 A", "S4", "S2 A", "S3", "A"):
            _, c = mit_tan(ka, c, eingabe)
        if ergebnis == "Niederlage":
            ka._codes[c]["z"].update(hp=1, items=[])
        with patch("kampagne.random.randint", side_effect=lambda a, b: min(wurf, b)):
            for nr, a in enumerate(antworten, 1):
                z, _ = mit_tan(ka, c, f"{nr}{a}")
                if i == 2 and nr <= 2:
                    assert ka.info(c)["hp"] == 1 and not ka.info(c)["fertig"]
                if i == 2 and nr == 3:
                    assert ka.info(c)["hp"] == 0
                if ka.info(c)["fertig"]:
                    break
        assert ka.info(c)["fertig"] and nr == (4 if i == 1 else 3), nr
        assert z[0].startswith(ergebnis), z
        assert any(t in PREIS.values() for t in stimmung(z)) == (ergebnis == "Sieg")
        assert ergebnis in arena(ka.info(c), 4, ende=ergebnis)
        assert ka.maske(c)["art"] == ("fertig" if ka.info(c)["fertig"] else "benutzt")

    # Einmalige Effekte auch bei aufeinanderfolgenden Fehlversuchen.
    stand = dict(items=["heiltrank", "schild", "geistersegen", "seil", "siegel"],
                 hp=12, hp_max=20, eig=[0, 0, 0, 0], effekte=[], schaden=4)
    with patch("kampagne.random.randint", return_value=1):
        for nr, hp in enumerate((12, 12, 14, 5), 1):
            stand["runde"] = nr
            ka._zug(stand, 32, 0, 0, [])
            assert stand["hp"] == hp, stand
    assert stand["verbraucht"] == ["siegel", "geistersegen", "heiltrank"]


def begleitung(tmp):
    from app import FORMULAR, WIRTH_LEHRER, kampfseite
    assert "/wirth.svg" not in FORMULAR and "/wirth.svg" in WIRTH_LEHRER
    codes = neue_codes(3, 73)
    pfad = tmp / "begleitung.json"
    ka = Kampagne(pfad, codes)
    for c, tor, archiv, name in zip(codes, "BBA", "CAC", ("Brockelbock", "", "Edda")):
        for eingabe in ("2 1 -1 -2 4", "S3 " + tor, "S4"):
            _, c = mit_tan(ka, c, eingabe)
        formular = maskenformular(ka.maske(c), "TANX", "CODE")
        assert ("Brockelbock" in formular) == (tor == "B")
        antwort, c = mit_tan(ka, c, "S2 " + archiv)
        assert ("Begleiter: Brockelbock" in " ".join(antwort)) == (name == "Brockelbock")
        ka = Kampagne(pfad, codes)
        antwort, c = mit_tan(ka, c, "S3")
        assert ("Pfeifenrauch" in " ".join(antwort)) == (name == "Brockelbock")
        with patch("kampagne.random.randint", return_value=20):
            antwort, c = mit_tan(ka, c, "C")
        assert all(k in " ".join(antwort) for k in ("Tschiegnar", "Clenkey"))
        if name:
            assert f"Vorteil durch {name}" in " ".join(antwort)
        with patch("kampagne.random.randint", return_value=1):
            for i, a in enumerate("BCAB", 1):
                antwort, _ = mit_tan(ka, c, f"{i}{a}")
                if i == 1:
                    assert ka.info(c)["boss"] == (22 if name else 24), (name, ka.info(c)["boss"], antwort, ka.info(c)["effekte"])
                    assert [e.split()[0] for e in ka.info(c)["effekte"] if e.startswith(("Edda", "Brockelbock"))] == ([name] if name else [])
                if ka.info(c)["fertig"]:
                    break
        epilog = kampfseite(ka.maske(c), ka.info(c), "TANX", c, antwort[:-1])
        assert all(k in epilog for k in ("Tschiegnar", "Clenkey"))
        assert "/wirth.svg" not in epilog
        assert (ENDE_GNOM in epilog) == (name == "Brockelbock")
        assert (ENDE_EDDA["C"] in epilog) == (name == "Edda")


def kampfphasen(tmp):
    from app import arena
    from kampagne import neuer_zustand
    from geschichten import ende, OFFEN

    codes = neue_codes(2, 123)
    datei = tmp / "phasen.json"
    ka = Kampagne(datei, codes[:1], codes[1:])
    for i, wurzel in enumerate(codes):
        c = wurzel
        for schritt in ("2 1 -2 -1 4", "S3 B", "S4", "S2 C", "S3", "A"):
            _, c = mit_tan(ka, c, schritt)
        with patch("kampagne.random.randint", side_effect=lambda a, b: b):
            for nr, antwort in enumerate("AAAA", 1):
                eingabe = f"{nr}{antwort}"
                if nr == 1:
                    eingabe += "K:" + ka.schlosscodes()[i]
                z, _ = mit_tan(ka, c, eingabe)
                ka = Kampagne(datei, codes[:1], codes[1:])
                info = ka.info(c)
                if nr <= 2:
                    assert info["boss"] == 16 and info["hp"] > 0 and not info["fertig"]
                    assert "Panzerung" in arena(info, nr)
                if nr == 3:
                    assert "Entscheidung" in arena(info, nr)
                    assert any("vorgemerkten Schaden" in x for x in z)
                    assert info["boss"] == 0 and info["fertig"]
                    assert "Flügelschlag · 6 abgewehrt" in info["effekte"]
                    break
            assert z[0].startswith("Sieg") and len(info["zuege"]) == 3
    assert ka.zuruecksetzen(codes[1])
    ka = Kampagne(datei, codes[:1], codes[1:])
    assert ka._schloss_benutzt() == {ka.schlosscodes()[0]: codes[0]}

    for klasse in KLASSE:
        for ergebnis in ("Sieg", "Niederlage", "Unentschieden"):
            z = neuer_zustand()
            z.update(klasse=klasse, ergebnis=ergebnis)
            assert ende(z)[2] == (PREIS if ergebnis == "Sieg" else OFFEN)[KLASSE[klasse]]

    z = neuer_zustand()
    ka._start(z, "1 2 -2 -1 3")
    for eingabe in ("S3 A", "S4", "S2 C", "S2"):
        ka._station(z, eingabe)
    assert z["hp"] == z["hp_max"] and "seil" not in z["items"]

    with patch("kampagne.random.randint", return_value=1):
        z.update(runde=4, hp=1, items=["heiltrank"], effekte=[])
        ka._zug(z, 32, 0, 0, [])
        assert z["hp"] == 1 and z["verbraucht"] == ["heiltrank"]
        ka._zug(z, 32, 0, 0, [])
        assert z["hp"] == 0
        z.update(runde=1, hp=20, items=["begleiter"], eig=[1,-1,-2,2], wahl={"5":"A"})
        assert ka._zug(z, 32, 0, 0, []) == 32 - 3 - (1 + z["schaden"] + WUCHT)
    with patch("kampagne.random.randint", side_effect=[12, 4]):
        z.update(runde=2, items=[], eig=[1,-1,2,-2])
        assert ka._zug(z, 32, 0, 1, []) == 32 and z["luecke_offen"]
        z["runde"] = 3
        assert ka._zug(z, 32, 0, 0, []) == 32 - (4 + z["schaden"] + WUCHT + LUECKE)


def helden_und_auswertung(tmp):
    from app import arena, baue_handler, held_html
    from kampagne import neuer_zustand
    from geschichten import VOELKER
    datei = tmp / "auswertung.json"
    codes = neue_codes(32, 54)
    ka = Kampagne(datei, codes)
    c = codes[0]
    m = ka.maske(c)
    formular = maskenformular(m, "TANX", "CODE")
    assert all(name in formular for name in (*KLASSEN.values(), *VOELKER.values()))
    felder = dict(zip("sgicf", (["1"], ["2"], ["-1"], ["-2"], ["6"])))
    assert not text_aus_feldern(m, felder)
    felder["volk"] = ["2"]
    _, c = mit_tan(ka, c, text_aus_feldern(m, felder))
    assert "Zwerg" in held_html(ka.info(c))
    for name in KLASSEN.values():
        assert name in arena(dict(ka.info(c), klasse=name), 4, ende="Sieg")
    for eingabe in ("S3 A", "S4", "S2 A", "S3"):
        _, c = mit_tan(ka, c, eingabe)
    # Eine gesperrte Wahl darf die gleichzeitig eingereichte Antwort nicht festschreiben.
    assert mit_tan(ka, c, "B")[1] is None
    ka = Kampagne(datei, codes)
    _, c = mit_tan(ka, c, "A")
    handler = baue_handler(ka, "test")
    seite = handler._lehrerseite(None)
    assert "/wirth.svg" in seite, "der Magier steht nur im internen Bereich"
    assert "<th>Endkampf</th>" in seite and "Frage " not in seite
    with patch("kampagne.random.randint", return_value=1):
        z = neuer_zustand()
        z.update(runde=1, items=["rune"], effekte=[])
        ka._zug(z, 32, 0, 0, [])
        assert z["hp"] == 15
        ka._zug(z, 32, 0, 0, [])
        assert z["hp"] == 8

def formate():
    """Stimmungstext kursiv, Anweisungen und Rückmeldungen aufrecht; alte Hinweise sind weg."""
    from app import FORMULAR, absatz, maskenformular
    c = neue_codes(2, 13)[0]
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "formate.json"), [c])
    maske = maskenformular(ka.maske(c), ka.tan_zu(c), c)
    for alt in ("Stärke erhöht Leben", "Deine Herkunft prägt", "Beginne mit Zeile 1",
                "Jede Zeile gilt für einen Teil", "Geschicklichkeit erleichtert"):
        assert alt not in FORMULAR and alt not in maske, alt
    assert 'class="stimmung"' in absatz("~Du hebst das Gitter mit einer Hand an.")
    assert "~" not in absatz("~Du hebst das Gitter mit einer Hand an.")
    assert "stimmung" not in absatz("Gib die TAN deiner Karte ein.")
    assert absatz("✔ Rätselfrage 1: richtig", "ok").startswith('<p class="ok">')
    z, n = mit_tan(ka, c, "1 2 -2 -1 4")
    assert n and any(x.startswith("~") for x in z), "der Stimmungstext ist markiert"
    assert not any(x.startswith("~") for x in z if x.startswith(("Held angelegt", "Status")))


def tan_ablauf():
    """Startcode und TAN öffnen jede Station; beide gelten für die ganze Karte."""
    import base64
    import threading
    import urllib.parse
    import urllib.request
    from http.server import ThreadingHTTPServer
    from app import baue_handler, passwort_hash

    codes = neue_codes(4, 77)
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "tan.json"), codes)
    kennwort = "geheim".encode()
    server = ThreadingHTTPServer(("127.0.0.1", 0), baue_handler(ka, passwort_hash(kennwort)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    basis = "http://127.0.0.1:%d/" % server.server_address[1]

    def hole(pfad, kopf=None):
        return urllib.request.urlopen(
            urllib.request.Request(basis + pfad, headers=kopf or {}), timeout=10).read().decode()

    def sende(daten):
        rumpf = urllib.parse.urlencode(daten, doseq=True).encode()
        return urllib.request.urlopen(urllib.request.Request(basis, data=rumpf), timeout=10).read().decode()

    def schluessel(code, tan):
        """Die Fächer des Schlosses, so wie sie das Formular schickt."""
        daten = {"code%d" % i: z for i, z in enumerate(code, 1)}
        daten.update({"tan%d" % i: z for i, z in enumerate(tan, 1)})
        return daten

    try:
        start = hole("")
        assert all('name="code%d"' % i in start for i in (1, 2, 3)), "drei Fächer für den Startcode"
        assert 'name="tan1"' not in start, "zuerst wird nur der Startcode abgefragt"
        assert 'name="code4"' not in start and "/wirth.svg" not in start
        c = codes[0]
        assert "Unbekannter Startcode" in sende(schluessel("ZZZ", ""))
        # Schritt 1: Der Startcode nennt die Karte, die Seite verlangt die TAN zum Start.
        abfrage = sende(schluessel(c, ""))
        assert 'name="tan1"' in abfrage and "Start" in abfrage and "Gruppe " + ka.gruppe(c) in abfrage, abfrage[:400]
        assert 'name="schritt" value="tan"' in abfrage and 'name="code" value="%s"' % c in abfrage
        assert "Dein Held" not in abfrage, "ohne TAN keine Maske"
        tans = ka.tans(c)
        assert len(tans) == 7 and len(set(tans)) == 7 and tans[0] == ka.tan(c, 0)
        # Schritt 1b: Nur die TAN des offenen Teils öffnet ihn.
        def tan_senden(code, tan):
            daten = {"schritt": "tan", "code": code}
            daten.update({"tan%d" % i: z for i, z in enumerate(tan, 1)})
            return sende(daten)
        assert "Falsche TAN" in tan_senden(c, "ZZZ")
        assert "Falsche TAN" in tan_senden(c, tans[1]), "die TAN eines späteren Teils gilt noch nicht"
        assert "Falsche TAN" in tan_senden(c, tans[0][:2]), "ein leeres Fach zählt nicht"
        assert "Falsche TAN" in tan_senden(c, ka.tans(codes[1])[0]), "die TAN einer fremden Karte öffnet nichts"
        maske = tan_senden(c, tans[0])
        assert "Dein Held" in maske and 'name="code" value="%s"' % c in maske
        assert 'name="tan" value="%s"' % tans[0] in maske
        werte = {"schritt": "2", "code": c, "tan": tans[0], "s": "2", "g": "1", "i": "-1", "c": "-2", "f": "6", "volk": "2"}
        ergebnis = sende(werte)
        assert "Held angelegt" in ergebnis and "Das Tor" in ergebnis, ergebnis[:300]
        assert "gilt nicht mehr" in sende(werte), "der verbrauchte Schritt öffnet nichts mehr"
        # Fortschritt: derselbe Startcode, jetzt die TAN der Station 1.
        abfrage = sende(schluessel(c, ""))
        assert "Station 1" in abfrage and "Spalte" in abfrage
        assert "Falsche TAN" in tan_senden(c, tans[0]), "die TAN des Starts gilt nicht noch einmal"
        assert "Das Tor" in tan_senden(c, tans[1])
        assert ka.stand_code(c) != c and ka.karte(c) == c
        kopf = {"Authorization": "Basic " + base64.b64encode(b"lehrer:" + kennwort).decode()}
        lehrer = hole("lehrer", kopf)
        assert 'href="/lehrer/rueckblick"' in lehrer
        film = hole("lehrer/rueckblick", kopf)
        assert "Film starten" in film and "refresh" not in film
        assert "Nächste TAN" not in film and "Startcode" not in film
        try:
            hole("lehrer/rueckblick")
        except urllib.error.HTTPError as fehler:
            assert fehler.code == 401
        else:
            raise AssertionError("Film ohne Anmeldung erreichbar")
        assert tans[1] in lehrer and "/wirth.svg" in lehrer, "die Lehrerseite zeigt die nächste TAN der Karte"
    finally:
        server.shutdown()
        server.server_close()
    return True


def tan_felder():
    """Startcode und TAN kommen aus den Fächern eines Schlosses oder aus dem verborgenen Feld."""
    from app import lockwert, schloss
    assert lockwert({"tan1": ["a"], "tan2": ["b"], "tan3": ["3"]}, "tan") == "AB3"
    assert lockwert({"tan": ["abcd"]}, "tan") == "ABCD"
    assert lockwert({"tan1": ["a"], "tan2": [""], "tan3": ["c"]}, "tan") == "AC"
    assert lockwert({}, "tan") == ""
    assert 'name="tan4"' not in schloss("tan", "Deine TAN") and schloss("tan", "Deine TAN").count("<input") == 3


def tan_zuordnung():
    """Sieben TANs je Karte, je Teil eine: eindeutig, dreistellig und vom Stand abhängig."""
    codes = neue_codes(32, 5)
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "zuordnung.json"), codes)
    assert all(len(set(ka.tans(c))) == 7 for c in codes), "auf einer Karte kommt keine TAN zweimal vor"
    assert all(len(t) == 3 and set(t) <= set(ALPHABET) for c in codes for t in ka.tans(c))
    assert len({tuple(ka.tans(c)) for c in codes}) == len(codes), "jede Karte hat ihre eigenen TANs"
    c = codes[0]
    assert ka.tan_zu(c) == ka.tans(c)[0] and ka.teil_von(c) == "Start" and ka.zeile_von(c) == 0
    _, n = mit_tan(ka, c, "1 2 -2 -1 4")
    assert n and ka.tan_zu(n) == ka.tans(c)[1] and ka.teil_von(n) == "Station 1"
    _, n2 = mit_tan(ka, n, "S3 A")
    assert n2 and ka.tan_zu(n2) == ka.tans(c)[2] and ka.teil_von(n2) == "Station 2"
    assert ka.karte(n2) is None, "nur der Startcode führt zur Karte"
    assert ka.wurzel_von(n2) == c and ka.tan_zu("ZZZ") is None
    assert ka.karte(c) == c and ka.karte("zzz") is None and ka.karte(None) is None


def lehrerzugang():
    import base64
    from types import SimpleNamespace
    from app import baue_handler, passwort_hash, passwort_stimmt
    testwert = "Beispiel:ä".encode()
    wert = passwort_hash(testwert)
    assert wert != passwort_hash(testwert)
    assert not passwort_stimmt(testwert, "")
    assert not passwort_stimmt(testwert, "Klartext")
    assert not passwort_stimmt(b"", wert)
    handler = baue_handler(None, wert)
    def erlaubt(daten):
        token = base64.b64encode(daten).decode()
        return handler._lehrer_erlaubt(SimpleNamespace(headers={"Authorization": "Basic " + token}))
    assert erlaubt(b"lehrer:" + testwert)
    assert not erlaubt(b"lehrer:anderes")
    assert not erlaubt(b"gast:" + testwert)
    assert not erlaubt(b"lehrer:" + wert.encode())


def erfolge_sammeln(tmp):
    """Viele Erfolge, jeder Spieler bekommt andere, und einmal erreichte gehen nicht verloren."""
    from erfolge import SIEGEL, persoenliche, abgeleitet
    from kampagne import neuer_zustand
    codes = neue_codes(32, 5)
    ka = Kampagne(tmp / "erfolge.json", codes)
    mengen = set()
    for klasse in KLASSEN:
        for eig in ("2 1 -1 -2", "-2 -1 1 2", "1 -2 2 -1", "-1 2 -2 1"):
            c = codes[klasse]
            ka = Kampagne(tmp / f"e{klasse}{eig.replace(' ', '')}.json", codes)
            verlauf = []
            for text in (f"{eig} {klasse} 1", "S3 A", "S4", "S2 A", "S3", "A"):
                _, c = mit_tan(ka, c, text)
                verlauf.append(list(ka.info(c)["erfolge"]))
            assert all(k in SIEGEL for k in verlauf[-1])
            for davor, danach in zip(verlauf, verlauf[1:]):
                assert danach[:len(davor)] == davor  # nichts geht verloren
            assert len(verlauf[0]) == 2 and len(verlauf[-1]) >= 8, verlauf[-1]
            mengen.add(tuple(verlauf[-1]))
    assert len(mengen) >= 20, len(mengen)
    z = neuer_zustand()
    z.update(start=True, klasse=1, eig=[1, -2, 2, -1], station=6, hp=20, hp_max=20)
    assert "magister" in persoenliche(z) and "heil" in persoenliche(z)
    for k in KLASSEN:
        for i in range(4):
            e = [0, 0, 0, 0]
            e[i], e[(i + 1) % 4] = 2, -2
            z.update(klasse=k, eig=e)
            assert all(x in SIEGEL for x in abgeleitet(z))


def richtige_fackeln(gruppe):
    """Eingaben für Station 1 bis 4 mit der richtigen Fackelzahl der Gruppe (Wahl A an Station 1 und 3)."""
    return ["S%d%s" % (len(auswahl(gruppe, n)[2]), " A" if n in (1, 3) else "") for n in (1, 2, 3, 4)]


def fackeln_vor_dem_drachen(tmp):
    """Station 5 fragt den jeweils anderen Block aus 2.3 ab: A zählt 2.3 b), B zählt 2.3 a)."""
    from erfolge import abgeleitet
    codes = neue_codes(32, 61)
    ka = Kampagne(tmp / "fackeln5.json", codes)
    for start, gruppe, quelle, anzahl, richtig in ((codes[0], "A", "2.3 b)", 4, 2), (codes[16], "B", "2.3 a)", 6, 4)):
        assert ka.gruppe(start) == gruppe and auswahl(gruppe, 5)[:2] == (quelle, anzahl)
        assert len(auswahl(gruppe, 5)[2]) == richtig
        c = start
        for schritt in ("2 1 -1 -2 3 1", *richtige_fackeln(gruppe)):
            _, c = mit_tan(ka, c, schritt)
        maske = ka.maske(c)
        formular = maskenformular(maske, "TANX", "CODE")
        assert maske["n"] == 5 and "Die Fackeln des Horts" in formular and quelle in formular
        assert formular.count('class="fackel"') == anzahl and "nicht markiert" in formular
        assert ka._lies(5, gruppe, "S%d A" % (anzahl + 1)) is None and ka._lies(5, gruppe, "A") is None
        assert text_aus_feldern(maske, {"a": ["1", "2"], "w": ["A"]}) == "S2 A"
        # Falsche Zahl: Falle, Trefferpunkte, Eintrag in "gefallen"; die Erfolge der Stationen 1 bis 4 bleiben unberührt
        hp = ka.info(c)["hp"]
        falsch = richtig + 1
        z, n = ka.eingabe(c, "S%d A" % falsch, ka.tan_zu(c))
        assert n and any("Falle! Bei %s" % quelle in x and "um 1 daneben" in x for x in z), z
        assert any("verlierst 1 Trefferpunkt" in x for x in z) and ka.info(n)["hp"] == hp - 1
        zustand = ka._codes[n]["z"]
        assert zustand["gefallen"] == {"5": 1}
        assert "hell" in abgeleitet(dict(zustand, station=6)) and "falle4" not in abgeleitet(dict(zustand, station=6))
        assert "Siebelzahn erwartet dich" in z[-2]
    # Richtige Zahl: keine Falle. Nicht erfüllte Voraussetzung (Charisma) ändert nichts.
    start = codes[1]
    c = start
    for schritt in ("2 1 -1 -2 3 1", *richtige_fackeln("A")):
        _, c = mit_tan(ka, c, schritt)
    hp = ka.info(c)["hp"]
    z, n = ka.eingabe(c, "S3 B", ka.tan_zu(c))  # Charisma -2: Verhandeln nicht möglich, Fackelfehler wird nicht verbucht
    assert n is None and "Charisma" in " ".join(z) and ka.info(c)["hp"] == hp
    assert not ka._codes[c]["z"]["gefallen"]
    z, n = ka.eingabe(c, "S2 A", ka.tan_zu(c))
    assert n and any("Die Anzahl der Fackeln stimmt" in x for x in z) and not any("Falle!" in x for x in z), z
    assert ka.info(n)["hp"] == hp


def weitere_erfolge(tmp):
    """Meilensteine, Tempo, Fehler, Kampf, Würfel, Klassensiege und Vergleiche."""
    import erfolge
    from erfolge import SIEGEL, abgeleitet, belohnung, stufe
    from kampagne import neuer_zustand
    assert all(0 <= stufe(k) <= 3 and belohnung(k) for k in SIEGEL) and len(SIEGEL) >= 100
    z = neuer_zustand()
    assert abgeleitet(z) == []
    z.update(start=True, klasse=3, eig=[2, 1, -1, -2], station=3, hp=20, hp_max=24, beginn=1000,
             zeiten={"1": 1000, "2": 1060, "3": 2400})
    f = abgeleitet(z)
    assert {"neu", "schreibstube", "regal", "blitz", "spinnweben"} <= set(f), f
    assert not {"tiefer", "eilig", "sauber"} & set(f)
    z.update(station=7, fertig=True, ergebnis="Sieg: Der Drache ist besiegt.", hp=1, siegrunde=3, runde=4, items=["schwert"],
             zuege=[[0, True], [1, True], [2, True]],
             natur={"1": 20, "5": 20}, zeiten={"1": 1000, "e4": 1000 + EILTEMPO_TEST}, volk=1, wahl={})
    f = abgeleitet(z)
    for k in ("eilig", "sauber", "haaresbreite", "kurz", "sparflamme", "sieg3", "konsequent", "makellos", "zwanzig2", "wartet"):
        assert k in f, (k, f)
    assert "gemaechlich" not in f and "unbesiegt" not in f and "himmel" not in f
    z.update(zeiten={"1": 1000, "e4": 1000 + 5000}, hp=24, natur={"1": 1, "5": 20}, fehlversuche=3, tan_fehler=1, schloss_fehler=1)
    f = abgeleitet(z)
    for k in ("gemaechlich", "unbesiegt", "himmel", "tippfehler", "tan_dreher", "acht"):
        assert k in f, (k, f)
    assert "sauber" not in f and "eilig" not in f
    z.update(ergebnis="Niederlage: Der Drache war stärker.", zuege=[[0, False], [2, False], [0, False], [2, False]])
    assert "gaehnen" in abgeleitet(z) and "sieg3" not in abgeleitet(z)
    # Misserfolge
    z = neuer_zustand()
    z.update(start=True, klasse=2, eig=[1, 2, -1, -2], station=5, hp=8, hp_max=20, items=[], gefallen={"1": 1, "2": 1},
             proben={"1": False, "5": False})
    f = abgeleitet(z)
    for k in ("fall1", "torprobe", "leer", "pflaster"):
        assert k in f, (k, f)
    assert "konsequent" not in f
    z.update(station=7, fertig=True, ergebnis="Niederlage: Der Drache war stärker.", hp=0, wirthschutz=True,
             verbraucht=["heiltrank"], proben={"5": False}, runde=4,
             zuege=[[0, True], [2, True], [0, True], [0, False]])
    f = abgeleitet(z)
    for k in ("gefallen", "pechspiel", "trank_umsonst", "wirth", "verhoben"):
        assert k in f, (k, f)
    assert "pflaster" not in f and "glueck" not in f
    z.update(ergebnis="Sieg: Der Drache ist besiegt.", hp=3, zuege=[[0, False], [2, False], [0, False], [0, True]])
    f = abgeleitet(z)
    assert "glueck" in f and "gefallen" not in f
    # Vergleich mit den anderen und Fehlversuche im echten Ablauf
    codes = neue_codes(32, 7)
    ka = Kampagne(tmp / "vergleich.json", codes)
    a, b = codes[0], codes[1]
    assert mit_tan(ka, a, "Quatsch")[1] is None and mit_tan(ka, a, "Quatsch 2")[1] is None
    assert ka.info(a)["erfolge"] == []
    _, a = mit_tan(ka, a, "2 1 -1 -2 1 1")
    assert "neu" in ka.info(a)["erfolge"]
    eintrag = ka._codes[a]["z"]
    assert eintrag["fehlversuche"] == 2 and eintrag["zeiten"]["1"] >= eintrag["beginn"] - 1
    z = copy.deepcopy(eintrag)
    z.update(station=6, wurzel=codes[0])
    assert ka._vergleich(z) == ["erster_hort"]
    for fremd in (codes[1], codes[2], codes[3], codes[4], codes[5]):
        _, c = mit_tan(ka, fremd, "2 1 -1 -2 1 1")
        ka._codes[c]["z"].update(station=7, fertig=True, ergebnis="Sieg: x")
    z.update(station=7, fertig=True, ergebnis="Sieg: x")
    assert ka._vergleich(z) == ["letzter_ziel"]
    assert ka._vergleich({**z, "wurzel": codes[1]}) == []


def spuren_und_chronik(tmp):
    """Spuren anderer Helden sind reine Erzählung, gespeichert, ohne Namen und ohne Wirkung auf das Spiel."""
    import spuren
    codes = neue_codes(32, 1)
    quelle = Path(spuren.__file__).read_text(encoding="utf-8")
    assert '"bonus"' not in quelle and '["gefallen"]' not in quelle and '"fehlversuche"' not in quelle

    def spiele(ka, c, text_liste, wuerfel=lambda a, b: min(16, b)):
        with patch("kampagne.random.randint", side_effect=wuerfel):
            for text in text_liste:
                z, n = mit_tan(ka, c, text)
                c = n or c
        return c

    def kette(eig, klasse, volk, w1, w3, w5, ende=None):
        weg = [f"{eig} {klasse} {volk}", "S3 " + w1, "S4", "S2 " + w3, "S3", w5]
        return weg + (ende or [])

    # Schwacher Krieger (Zwerg) mit Ring, ohne Gegenstände: fällt im Endkampf.
    SCHWACH = ["-2 1 -1 2 3 2", "S0 A", "S0", "S0 B", "S0", "A", "1A", "2A", "3A", "4A"]

    def spur(ka, c):
        return ka.maske(c)["story"]["spur"]

    # Allein im Dungeon: nur die Legende, passend zur Klasse.
    ka = Kampagne(tmp / "sp-allein.json", codes)
    c = spiele(ka, codes[1], ["2 -1 -2 1 3 2"])
    assert [a for a, _ in spur(ka, c)] == ["legende"] and "Krieger der Drachenwacht" in spur(ka, c)[0][1]

    # Ein gefallener Held erscheint als Geist und rät aus seiner Erfahrung. Er bleibt ohne Namen.
    ka = Kampagne(tmp / "sp-geist.json", codes)
    a = spiele(ka, codes[0], SCHWACH, lambda a, b: 1)
    assert ka.info(a)["fertig"] and ka.info(a)["hp"] == 0 and "Niederlage" in ka._codes[a]["z"]["ergebnis"]
    b = spiele(ka, codes[1], ["-2 1 -1 2 7 3"])
    art = spur(ka, b)
    assert [x for x, _ in art] == ["legende", "geist"], art
    assert "Ein Zwerg-Krieger steht dort" in art[1][1] and "Brokk lässt sich bitten" in art[1][1]
    assert "Waldläufer" in art[0][1]
    b = spiele(ka, b, ["S3 A", "S4"])
    assert "Ring der Gier" in spur(ka, b)[1][1]  # Station 3: der Rat des Geistes zu Edda
    ka2 = Kampagne(tmp / "sp-geist.json", codes)  # Neustart: derselbe Spielstand, dieselben Spuren
    assert spur(ka2, b) == spur(ka, b)
    assert ka.info(b)["hp"] == ka2.info(b)["hp"]

    # Die Chronik hält die Geschichte fest. Namen setzt erst der Ausdruck ein.
    chronik = ka.chronik(codes[0])
    assert [x["n"] for x in chronik["abschnitte"]] == [0, 1, 2, 3, 4, 5, 6] and all(x["zeilen"] for x in chronik["abschnitte"])
    assert chronik["klasse"] == "Krieger" and chronik["volk"] == "Zwerg" and chronik["erfolge"]
    c2 = ka.chronik(codes[1], {codes[0]: "Anna"})
    gesamt = " ".join(t for x in c2["abschnitte"] for t in x["spuren"])
    assert "Anna" in gesamt and "Zwerg-Krieger" not in gesamt
    assert "Anna" not in " ".join(t for _, t in spur(ka, b))  # auf dem Bildschirm bleibt es anonym

    # Lebende Helden: Begegnung mit Rat und ein Überbleibsel einer zweiten Karte.
    ka = Kampagne(tmp / "sp-lebend.json", codes)
    spiele(ka, codes[2], kette("2 -1 -2 1", 4, 1, "A", "A", "B"))
    spiele(ka, codes[3], kette("1 2 -1 -2", 2, 3, "B", "C", "A"))
    b = spiele(ka, codes[4], ["-2 1 -1 2 5 1"])
    art = spur(ka, b)
    assert [x for x, _ in art] == ["legende", "begegnung", "spur"], art
    assert any(t in art[1][1] for t in ("Brokk lässt sich bitten", "Brokk hört nicht auf Worte"))
    assert "-" in art[2][1] or "ein" in art[2][1].lower()

    # Mit SPUREN=0 und mit Spuren spielt sich dasselbe: Werte und Rückmeldungen sind gleich.
    ergebnisse = []
    for an in ("0", "1"):
        with patch.dict(os.environ, {"SPUREN": an}):
            ka = Kampagne(tmp / ("sp-wert%s.json" % an), codes)
            spiele(ka, codes[0], SCHWACH, lambda a, b: 1)
            c = codes[5]
            verlauf = []
            with patch("kampagne.random.randint", side_effect=lambda a, b: min(16, b)):
                for text in kette("-2 1 -1 2", 7, 3, "C", "A", "B", ["1B", "2C", "3A", "4B"]):
                    z, n = mit_tan(ka, c, text)
                    verlauf.append(z)
                    c = n or c
            ergebnisse.append((verlauf, ka.info(c)["hp"], ka.info(c)["items"]))
            if an == "0":
                assert all(not x.get("spuren") for _, _, x in [(0, 0, e["z"]) for e in ka._codes.values()])
    assert ergebnisse[0] == ergebnisse[1]


EILTEMPO_TEST = 600


def http_ablauf(ordner):
    """Der echte Ablauf über HTTP: anmelden, absenden, abmelden, mit derselben TAN weiter bis zum Ende."""
    import re, threading, urllib.parse, urllib.request
    from http.server import ThreadingHTTPServer
    from app import baue_handler
    ka = Kampagne(ordner / "http.json", [], ["TST"], "t-geheim")
    server = ThreadingHTTPServer(("127.0.0.1", 0), baue_handler(ka, ""))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = "http://127.0.0.1:%d/" % server.server_port

    def post(d):
        return urllib.request.urlopen(url, urllib.parse.urlencode(d, doseq=True).encode(), timeout=10).read().decode()

    def versteckt(h):
        return {m[0]: m[1] for m in re.findall(r'<input type="hidden" name="(\w+)" value="([^"]*)"', h)}

    def anmelden():
        """Startcode eingeben, dann die TAN, die die Seite verlangt (Spalte der Karte)."""
        h = post({"code%d" % i: c for i, c in enumerate("TST", 1)})
        if 'name="tan1"' not in h:
            return h
        zeile = ka.zeile_von(ka.stand_code("TST"))
        daten = {"schritt": "tan", "code": "TST"}
        daten.update({"tan%d" % i: c for i, c in enumerate(ka.tans("TST")[zeile], 1)})
        return post(daten)

    try:
        for schritt in range(1, 25):
            h = anmelden()
            f = versteckt(h)
            if "schritt" not in f:
                assert "Deine Prüfung ist beendet" in h, "nach dem Endkampf erscheint die Abschlussseite"
                break
            if re.search(r"<h2>[^<]*Dein Held</h2>", h[:h.index("</h2>") + 5]):
                f.update({"s": "2", "g": "1", "i": "-1", "c": "-2", "f": "3", "volk": "1"})
            else:
                for tag in re.findall(r'<input[^>]*type="radio"[^>]*>', h):
                    n = re.search(r'name="(\w+)"', tag).group(1)
                    if n != "q" and n not in f:
                        f[n] = "A" if n == "w" else re.search(r'value="([^"]*)"', tag).group(1)
                f["a"] = ["1", "2", "3"]
            antwort = post(f)
            assert "gilt nicht mehr" not in antwort, "Schritt %d: Eingabe abgelehnt" % schritt
            if "Teil abgeschlossen" in antwort:
                assert 'href="/abmelden"' in antwort
        else:
            raise AssertionError("Ablauf endet nicht")
    finally:
        server.shutdown()
        server.server_close()


def alphabet():
    """Startcodes, TANs und Schlosscodes enthalten keine verwechselbaren Zeichen; die Walzen drehen dieselben."""
    from app import SEITE
    assert not set("O0I1S5B8Z2") & set(ALPHABET) - set("SBZ"), ALPHABET
    assert not set("05182") & set(ALPHABET) and "O" not in ALPHABET and "I" not in ALPHABET
    assert "const zeichen='%s'" % ALPHABET in SEITE and "__ZEICHEN__" not in SEITE
    ka = Kampagne(os.path.join(tempfile.mkdtemp(), "alpha.json"), neue_codes(32, 3))
    for w in neue_codes(32, 3):
        assert set(w + "".join(ka.tans(w))) <= set(ALPHABET)
    assert all(set(c) <= set(ALPHABET) for c in ka.schlosscodes())


def uebergabe():
    """Nach einem Teil ist klar: abmelden, die nächste Person nimmt ihre eigene Karte."""
    assert 'href="/abmelden"' in UEBERGABE and "nächste" in UEBERGABE.lower() and "eigenen Karte" in UEBERGABE
    assert "Abgemeldet" in ABGEMELDET and "Startcode und TAN" in ABGEMELDET


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as ordner:
        helden_und_auswertung(Path(ordner))
        kampfphasen(Path(ordner))
        begleitung(Path(ordner))
        wendungen_und_kampf(Path(ordner))
        geschichten(Path(ordner))
        weitere_erfolge(Path(ordner))
        spuren_und_chronik(Path(ordner))
        fackeln_vor_dem_drachen(Path(ordner))
        http_ablauf(Path(ordner))
    lehrerzugang()
    formate()
    assert tan_ablauf()
    tan_felder()
    tan_zuordnung()
    assert lauf()
    assert schloss()
    uebergabe()
    alphabet()
    klassen_und_karten()
    gruppen()
    codes = neue_codes(32, 1)
    assert len(set(codes)) == 32
    print("ok")
