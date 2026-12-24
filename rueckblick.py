"""Klassenchronik. Nur Summen und feste Spieltexte gelangen in den Film."""
from base64 import b64encode
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache
from html import escape
from pathlib import Path

from erfolge import SIEGEL, STUFEN, sammlung, stufe
from geschichten import VOELKER
from kampagne import EIGENSCHAFTEN, HANDLUNGEN, KLASSEN, ORTE

STATIC = Path(__file__).with_name("static")
SEKUNDEN = 10
RATEN = 4
MEHRZAHL = {"Mensch": "Menschen", "Zwerg": "Zwerge", "Elf": "Elfen",
            "Dieb": "Diebe", "Barbar": "Barbaren", "Barde": "Barden", "Paladin": "Paladine"}
AUSGANG = ("Sieg", "Unentschieden", "Niederlage")
PREISE = {
    "kurz": "In Runde drei lag Siebelzahn schon am Boden. Für Runde vier hatte er sich extra die Krallen gefeilt.",
    "acht": "Jeder Zug gelang. Der Drache fiel. Ich habe zweimal nachgerechnet.",
    "kraft": "Jemand hat Siebelzahn im Armdrücken besiegt. Der Tisch ist noch in Behandlung.",
    "kleingedrucktes": "Siebelzahn unterschrieb, ohne den letzten Absatz zu lesen. Seitdem trägt er beim Verhandeln eine Brille.",
    "buehne": "Ein Barde sang so schön, dass das Echo die zweite Stimme übernahm.",
    "makellos": "Im Endkampf gelang jeder einzelne Zug. Sogar ich habe den Stift aus der Hand gelegt.",
    "trank": "Der Heiltrank brachte euch zurück auf die Beine. Die Flasche nehme ich gern wieder.",
    "spinnweben": "Ihr habt so lange gegrübelt, dass sich eine Spinne am Ellbogen eingerichtet hat.",
}


@dataclass
class Klasse:
    varianten: Counter = field(default_factory=Counter)
    fertig: Counter = field(default_factory=Counter)
    berufe: Counter = field(default_factory=Counter)
    wahl: dict = field(default_factory=lambda: {i: Counter() for i in (1, 3, 5)})
    ereignisse: Counter = field(default_factory=Counter)
    orte: Counter = field(default_factory=Counter)
    zuege: Counter = field(default_factory=Counter)
    ausgang: Counter = field(default_factory=Counter)
    siegel: Counter = field(default_factory=Counter)
    voelker: Counter = field(default_factory=Counter)
    staerken: Counter = field(default_factory=Counter)
    gelungen: Counter = field(default_factory=Counter)

    @property
    def highlights(self):
        return [k for k in PREISE if self.siegel[k]][:3]


def zusammenfassen(ka, stand=None):
    if stand is None:
        stand = ka.uebersicht()
    karten = {w: z for w, _, z in stand if z["start"] and w not in ka.testcodes}
    klasse = Klasse()
    for w, z in karten.items():
        variante = ka.gruppe(w)
        klasse.varianten[variante] += 1
        klasse.berufe[KLASSEN[z["klasse"]]] += 1
        klasse.voelker[VOELKER[z["volk"]]] += 1
        klasse.staerken[EIGENSCHAFTEN[z["eig"].index(2)]] += 1
        if z["fertig"]:
            klasse.fertig[variante] += 1
            klasse.ausgang[z["ergebnis"].split(":")[0]] += 1
        for i, zaehler in klasse.wahl.items():
            wahl = z.get("wahl", {}).get(str(i))
            if wahl:
                zaehler[wahl] += 1
        for ort, eintraege in z.get("spuren", {}).items():
            for e in eintraege:
                if e["art"] not in ("spur", "begegnung", "geist"):
                    continue
                if e.get("von") in karten and e["von"] != w:
                    klasse.ereignisse[e["art"]] += 1
                    if e["art"] == "begegnung":
                        klasse.orte[ort] += 1
        for i, ok in z.get("zuege", []):
            klasse.zuege[HANDLUNGEN[i]] += 1
            if ok:
                klasse.gelungen[HANDLUNGEN[i]] += 1
        klasse.siegel.update(set(sammlung(z)))
    return klasse


def beschriftung(zahl, titel):
    if zahl == 1:
        return {"gestartete Karten": "gestartete Karte", "Heldenklassen": "Heldenklasse",
                "höfliche Bitten": "höfliche Bitte", "Bitten um Beistand": "Bitte um Beistand",
                "Verhandlungen": "Verhandlung", "Siege": "Sieg", "Niederlagen": "Niederlage",
                "verschiedene Erfolge": "Erfolgsart", "Abschlüsse": "Abschluss",
                "Warnungen aus dem Jenseits": "Warnung aus dem Jenseits",
                "Angriffe": "Angriff", "Listen": "List", "Menschen": "Mensch", "Völker": "Volk", "Spuren": "Spur", "Begegnungen": "Begegnung", "Runden": "Runde",
                "Geisterwarnungen": "Geisterwarnung"}.get(titel, titel)
    return titel


def anzahl(zahl, titel):
    return f"{zahl} {beschriftung(zahl, titel)}"


def zahlen(paare):
    return '<div class="werte">' + "".join(
        f'<div><strong>{zahl}</strong>{escape(beschriftung(zahl, titel))}</div>' for zahl, titel in paare) + '</div>'


def resultat(k):
    return [(k.ausgang[a], t) for a, t in zip(AUSGANG, ("Siege", "Unentschieden", "Niederlagen"))]


def dauer(motiv):
    return SEKUNDEN + (RATEN if motiv.startswith("?") else 0)


def verteilung(zaehler, namen):
    return [(zaehler[name], name) for name in namen]


def aufloesung(motiv, werte):
    if motiv == "?finale":
        siege = anzahl(werte[0][0], "Siege")
        if werte[1][0]:
            return siege + "! „Zählt ein Remis als halber Sieg?“, fragt der Drache."
        return siege + " gegen Siebelzahn!"
    if motiv == "?voelker":
        menschen = anzahl(werte[0][0], "Menschen")
        if not werte[1][0]:
            return menschen + "! Die Zwergenreihe bleibt leer."
        return menschen + " in der Mitte!"

    maximum = max(v for v, _ in werte)
    erste = [name for v, name in werte if v == maximum]
    if motiv == "?werte" and len(erste) == 2:
        return f"{erste[0]} und {erste[1]} teilen sich Platz eins!"
    if len(erste) > 1:
        return f"Gleichstand an der Spitze! Je {maximum}."
    name = erste[0]
    if name in EIGENSCHAFTEN:
        return f"{maximum} × {name} auf +2"
    if name == "Magier" and maximum > 1 and maximum * 2 > sum(v for v, _ in werte):
        return f"{maximum} Magier! Mehr als alle anderen zusammen."
    return f"{maximum} {name if maximum == 1 else MEHRZAHL.get(name, name)}"


def uebersicht(k):
    n, fertig = sum(k.varianten.values()), sum(k.fertig.values())
    if not n:
        return '<div class="kasten">Informatik Q1 – Noch keine reguläre Karte gestartet.</div>'
    gruppen = " &nbsp; / &nbsp; ".join(
        f'Variante {g} &nbsp; {k.fertig[g]} von {k.varianten[g]} fertig' for g in ("A", "B"))
    preise = " &nbsp; ✦ &nbsp; ".join(f'{k.siegel[key]} × {SIEGEL[key][0]}' for key in k.highlights)
    laufzeit = sum(dauer(szene[1]) for szene in szenen(k))
    return f"""<section class="chronik">
    <img src="/wirth.svg" alt="" width="112">
    <small>INFORMATIK Q1 &nbsp; / &nbsp; KLAUSUR</small>
    <h2>Die Chronik der Klasse</h2>
    <a target="_blank" rel="noopener noreferrer" href="/lehrer/rueckblick">▶ Rückblick öffnen</a>
    <p>Beameransicht ohne Codes und Einzelverläufe. Laufzeit {laufzeit // 60}:{laufzeit % 60:02d} min.</p>
    {zahlen([(n,'gestartet'), (fertig,'fertig'), (n-fertig,'offen'), (sum(k.siegel.values()),'Siegel')])}
    <p>{gruppen}</p>
    <p>Endkampf &nbsp; {' &nbsp; / &nbsp; '.join(anzahl(v,t) for v,t in resultat(k))}</p>
    <p>{anzahl(k.ereignisse['spur'], 'Spuren')} &nbsp; / &nbsp; {anzahl(k.ereignisse['begegnung'], 'Begegnungen')}
     &nbsp; / &nbsp; {anzahl(k.ereignisse['geist'], 'Geisterwarnungen')}</p>
    {f'<p class="preis">{preise}</p>' if preise else ''}
    <small>Eine gestartete Karte zählt einmal. Testkarten und feste Legenden bleiben außen vor.</small>
    </section>"""


def szenen(k):
    n = sum(k.varianten.values())
    if not n:
        return
    yield (0, "wirth", "Informatik Q1 / Die Klassenchronik", "Wer hat den Drachen geweckt?",
           "„Ich hatte um eine ruhige Klausur gebeten. Jetzt liegt eine Rechnung für ein verbogenes Tor auf meinem Tisch.“",
           [(n, "gestartete Karten"), (len(k.berufe), "Heldenklassen"), (len(k.voelker), "Völker")])
    yield (0, "?klassen", "Mitraten / Die Helden", "Welche Klasse führt?",
           "Wie viele von euch haben zum Zauberstab gegriffen? Gebt euren Tipp ab!",
           verteilung(k.berufe, KLASSEN.values()))
    tor, archiv, hort = (k.wahl[i] for i in (1, 3, 5))
    if tor:
        yield (1, "", "Brokks Tor", "Bitte oder Brechstange?",
               "„Anklopfen hätte gereicht“, brummt Brokk. Er zieht einen verbogenen Riegel aus der Tasche. „Wer war das?“",
               [(tor["A"], "höfliche Bitten"), (tor["B"], "Mal aufgestemmt"), (tor["C"], "Rätsel")])
    yield (1, "?werte", "Mitraten / Die Talente", "Wohin ging die +2?",
           "Brokk tippt auf Stärke. Wirth setzt auf Intelligenz. Welche Eigenschaft habt ihr am häufigsten auf +2 gesetzt?",
           verteilung(k.staerken, EIGENSCHAFTEN))
    if k.ereignisse["spur"] or k.ereignisse["begegnung"]:
        e = k.ereignisse
        yield (2, "", "Im Fackelschein", anzahl(e["begegnung"], "Begegnungen") if e["begegnung"] else "Ihr wart nie allein",
               f'{anzahl(e["spur"], "Spuren")} von anderen aus eurer Klasse. Und dann kommt euch im Fackelschein jemand entgegen. Zeit für einen Tipp!'
               if e["begegnung"] else "Andere aus der Klasse waren schon hier. Ihr Nachhall blieb in den Gängen.",
               [(k.orte["1"], "am Tor"), (k.orte["3"], "im Archiv"), (k.orte["5"], "im Hort")]
               if e["begegnung"] else [(e["spur"], "Spuren")])
    yield (2, "?voelker", "Mitraten / Die Völker", "Wie viele Menschen?",
           "„Elfen nach hinten, Zwerge nach vorn!“ Wirth stellt euch fürs Gruppenfoto auf. Wer steht in der Mitte?",
           verteilung(k.voelker, VOELKER.values()))
    if archiv:
        yield (3, "", "Eddas Archiv", "Wem gehört der Ring?",
               "Eddas Finger glitten durch das Gold. Ob ihr den Ring ihrer Tochter bringen könntet? Im Archiv wurde es still.",
               [(archiv["A"], "Versprechen"), (archiv["B"], "Mal angesteckt"), (archiv["C"], "Bitten um Beistand")])
    if k.ereignisse["geist"]:
        yield (4, "feuer", "Der Nachhall", "Hinter euch wird es kalt",
               "„Ich bin am Drachen gescheitert.“ Selbst nach einer Niederlage konnten eure Geister die nächste Gruppe warnen.",
               [(k.ereignisse["geist"], "Warnungen aus dem Jenseits")])
    if hort:
        yield (5, "klaue", "Siebelzahns Hort", "Gold sucht Ordnung",
               "Ein Drache auf einem Berg unsortierter Münzen. Endlich ein Problem für die Informatik.",
               [(hort["A"], "Mal sortiert"), (hort["B"], "Verhandlungen"), (hort["C"], "Mal Armdrücken")])
    if k.zuege:
        yield (6, "stoss", "Der Endkampf", anzahl(sum(k.zuege.values()), "Runden"),
               "Siebelzahn holt Luft. Ihr habt einen Augenblick Zeit. Zuschlagen, in Deckung gehen oder ihn überlisten?",
               [(k.zuege[h], label) for h, label in zip(HANDLUNGEN, ("Angriffe", "Mal Deckung", "Listen"))])
    if k.zuege["Angriff"] and k.zuege["List"]:
        yield (6, "schweif", "Siebelzahns Kampfprotokoll", "Klinge oder Köpfchen?",
               "„Den Trick kannte ich schon“, behauptet der Drache. Wirth schlägt das Protokoll auf.",
               [(f'{k.gelungen["Angriff"]}/{k.zuege["Angriff"]}', "Angriffe trafen"),
                (f'{k.gelungen["List"]}/{k.zuege["List"]}', "Listen gelangen")])
    if k.ausgang:
        yield (6, "?finale", "Mitraten / Der letzte Schlag", "Wie oft fiel der Drache?",
               f'Wirth zählt die Kampfberichte. Es sind {sum(k.ausgang.values())}. Wie viele davon enden mit einem Sieg für euch?',
               resultat(k))
    for key in k.highlights:
        yield (6, "@" + key, "Ehrentafel / " + STUFEN[stufe(key)], SIEGEL[key][0],
               PREISE[key], [(k.siegel[key], "Mal errungen")])
    yield (0, "wirth", "Zurück im Tageslicht", "Und die Rechnung?",
           "„Siebelzahn hat unterschrieben. Im Kleingedruckten steht, dass er das Tor bezahlt. Gute Arbeit, Q1!“"
           if k.siegel["kleingedrucktes"] else "„Ich schicke die Rechnung an Siebelzahn. Ihr habt euch die Siegel verdient!“",
           [(sum(k.siegel.values()), "Siegel"), (len(k.siegel), "verschiedene Erfolge"),
            (sum(k.fertig.values()), "Abschlüsse")])


@lru_cache(maxsize=10)
def bild(name):
    typ = "jpeg" if name.endswith(".jpg") else "svg+xml"
    return f'data:image/{typ};base64,' + b64encode((STATIC / name).read_bytes()).decode()


def ratetafel(werte):
    gesamt = sum(v for v, _ in werte)
    maximum = max(v for v, _ in werte)
    zeilen = []
    for zahl, name in werte:
        label = MEHRZAHL.get(name, name)
        zeilen.append(f'<div class="balken {"spitze" if zahl == maximum else ""}" '
                      f'style="--anteil:{zahl / gesamt:.2%}"><span>{escape(label)}</span>'
                      f'<b>{zahl}</b></div>')
    return '<div class="tafel">' + "".join(zeilen) + '</div>'


def film(k):
    teile = []
    for ort, motiv, kapitel, titel, text, werte in szenen(k):
        _, x, y = ORTE[ort]
        grafik = ""
        quiz = motiv.startswith("?")
        if quiz:
            grafik = ratetafel(werte)
        elif motiv.startswith("@"):
            grafik = f'<svg class="medaille" viewBox="0 0 24 24"><path d="{SIEGEL[motiv[1:]][2]}"/></svg>'
        elif motiv:
            grafik = f'<img class="{motiv}" alt="" src="{bild(motiv + ".svg")}">'
        if quiz:
            antwort = (f'<div class="antwort"><button class="aufdecken">Jetzt auflösen</button>'
                       f'<strong>{escape(aufloesung(motiv, werte))}</strong></div>')
        else:
            antwort = zahlen(werte)
        teile.append(f"""<article class="{"quiz" if quiz else ""}" data-dauer="{dauer(motiv)*1000}" style="--x:{x*100}%;--y:{y*100}%" {'hidden' if teile else ''}>
        <div class="kunst" aria-hidden="{str(not quiz).lower()}">{grafik}</div>
        <div class="erzaehlung"><small>{escape(kapitel)}</small><h1>{escape(titel)}</h1>
        <p>{escape(text)}</p>{antwort}</div></article>""")
    if not teile:
        return '<!doctype html><meta charset="utf-8"><p>Noch keine reguläre Karte gestartet.</p>'.encode()
    vorlage = (STATIC / "chronik.html").read_text(encoding="utf-8")
    vorlage = vorlage.replace("__RATEN__", str(RATEN * 1000))
    return vorlage.replace("__KARTE__", bild("karte.jpg")).replace("__SZENEN__", "".join(teile)).encode()
