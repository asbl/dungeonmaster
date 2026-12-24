"""Spuren anderer Helden im Dungeon (nur Erzählung, nur Standardbibliothek).

Wer an einer Station ankommt, findet dort Nachhall von Figuren, die weiter sind:

- Legende: fester Text über Helden aus früheren Zeiten, immer vorhanden.
- Überbleibsel: Spur einer anderen Karte, die diese Station schon hinter sich hat.
- Begegnung: eine andere Karte, die weiter ist, gibt im Vorbeigehen einen Rat.
- Geist: eine Karte, deren Held im Endkampf gefallen ist, warnt aus dem Jenseits.

Die Spuren ändern weder Spielwerte noch Bewertung. Sie lesen nur Klasse, Volk und die
erzählerischen Entscheidungen der anderen Karte, nie die Antworten der Klausur. Sie
nennen keinen Namen; die Karte (`von`) bleibt im Spielstand gespeichert, damit die
Chronik später mit echten Namen gedruckt werden kann (`text(eintrag, name=...)`).

Die Auswahl ist deterministisch (Startcode und Station) und verbraucht keinen Zufall des
Spiels. Einmal gezogen, liegt sie im Spielstand (`z["spuren"][station]`).
"""
import os
import random

from geschichten import KLASSE, VOELKER

NAMEN = {"m": "Magier", "d": "Dieb", "k": "Krieger", "b": "Barbar", "s": "Barde", "p": "Paladin", "w": "Waldläufer"}
ENTSCHEIDUNGSSTATIONEN = (1, 3, 5)


def aktiv():
    """Mit SPUREN=0 in der Umgebung bleibt das Spiel ohne Spuren."""
    return os.environ.get("SPUREN", "1") != "0"


# Legenden von Helden aus früheren Zeiten. Station 1, 3 und 5 passend zur Klasse, sonst für alle.
LEGENDE = {
    (1, "p"): "Man erzählt, die zwölf Ritter der Kapelle hätten vor diesem Tor ein Gelübde geschworen, ehe sie zu Stein erstarrten.",
    (1, "w"): "Die Alten sagen, ein Waldläufer sei vor vielen Wintern den weißen Hirschen bis zu dieser Tür gefolgt und nie zurückgekehrt.",
    (1, "m"): "Man erzählt, Wirths erste Schülerin habe dieses Tor mit einem einzigen Wort geöffnet. Brokk will das Wort bis heute nicht verraten.",
    (1, "d"): "In der Gilde heißt es, Fingel der Flinke habe Brokks Siegel einst im Schlaf gestohlen. Seitdem schläft der Golem nicht mehr.",
    (1, "k"): "Man erzählt, ein Krieger der Drachenwacht habe dieses Tor eine ganze Nacht gehalten, damit die anderen fliehen konnten. Brokk grüßt noch heute seinen Schild.",
    (1, "b"): "Am Nordpass singt man von einem Barbaren, der Brokks Riegel allein aus der Wand riss. Das Lied hat vierzig Strophen, und keine ist wahr.",
    (1, "s"): "Barden erzählen, Brokk habe einmal zu einer Laute geweint. Welche Melodie es war, weiß niemand mehr.",
    (2, None): "Man erzählt, Wirths erster Schüler habe die Runensteine in einer Nacht dreimal sortiert, jedes Mal anders. Der Riegel fiel erst beim vierten Mal.",
    (3, "p"): "Im Archiv heißt es, die zwölf Ritter hätten Edda einen Eid geschworen. Er steht im Buch, doch eine Zeile ist ausgekratzt.",
    (3, "w"): "Man sagt, ein Waldläufer habe Edda eine Seekarte gebracht und nie nach seinem Lohn gefragt.",
    (3, "m"): "Edda flüstert manchmal von einer Magierin, die hier las, bis die Kerze niederbrannte. Dann sei sie durch die Wand gegangen.",
    (3, "d"): "Man erzählt, ein Dieb habe einmal Eddas Ring stehlen wollen. Seine Finger griffen durch das Gold ins Leere, und Edda lacht heute noch darüber.",
    (3, "k"): "Man sagt, ein Krieger der Drachenwacht habe hier einen Befehl gelesen und still das Schwert gesenkt.",
    (3, "b"): "Edda erzählt von einem Barbaren, der den Ring zurückgab, obwohl niemand ihn gesehen hätte. Sein Clan nannte ihn danach den Ehrlichen.",
    (3, "s"): "Man erzählt, ein Barde habe Edda das Lied vom Ring vorgesungen. Seitdem summt sie es, wenn sie sich unbeobachtet glaubt.",
    (4, None): "Man erzählt, vor langer Zeit sei ein Held durch diese Kammer gegangen, ohne eine einzige Platte zu berühren. Die Platten erinnern sich noch an seinen Schritt.",
    (5, "p"): "Siebelzahn erzählt gern von einem Paladin, der ihn um Verzeihung bat, ehe er das Schwert hob. Es liegt noch im Hort, ungeschwungen.",
    (5, "w"): "Man sagt, ein Waldläufer habe Siebelzahn den Weg ins Wintertal abgehandelt und dafür keinen einzigen Pfeil verbraucht.",
    (5, "m"): "Im Hort liegt ein Zauberbuch ohne letzte Seite. Man erzählt, die Magierin, die es schrieb, habe sie dem Drachen zum Aufbewahren gegeben.",
    (5, "d"): "Im Hort steht Münzkapsel an Münzkapsel. Man erzählt, jede gehöre einem Dieb, der ohne Münze zurückkam und es nie bereute.",
    (5, "k"): "Man erzählt, Tschiegnar und Clenkey hätten einen Krieger einmal zum Sieger erklärt, obwohl sein Gegner der Drache war. Am nächsten Tag trat er der Wache bei.",
    (5, "b"): "Siebelzahn sagt, ein Barbar habe ihm einst die Klaue gedrückt, und das Gold sei zersprungen. Er hält diesen Händedruck für den Rekord.",
    (5, "s"): "Siebelzahn summt manchmal die letzte Strophe eines Liedes, die kein Barde mehr kennt. Man erzählt, er habe sie von einem gehört, der sie nie zu Ende sang.",
    (6, None): "Man erzählt, auch Wirth habe sich dem Drachen einst gestellt. Seitdem glaubt er nur noch an Antworten, die jemand begründen kann.",
}

# Überbleibsel: was die Spur einer anderen Karte an dieser Station hinterlassen hat.
# Schlüssel: (Station, Tat). Tat ist die Entscheidung, bei Station 2 und 4 die Klasse, beim Endkampf der Ausgang.
SPUR = {
    (1, "A"): "Das Tor steht einen Spalt offen. Im Staub vor Brokks Füßen ist der Abdruck einer Verbeugung zu erkennen. {Wer} hat höflich um Durchlass gebeten.",
    (1, "B"): "Die Angeln des Tors sind verbogen, der Riegel hängt schief. {Wer} hat sich mit bloßer Kraft hindurchgedrängt, und Brokk ist darüber noch nicht hinweg.",
    (1, "C+"): "Neben dem Tor ist ein Rätsel in den Stein geritzt, darunter steht die Lösung in fremder Schrift. {Wer} hat Brokk überlistet.",
    (1, "C-"): "Auf dem Pflaster vor dem Tor sind Kratzer, als sei jemand hart gelandet. {Wer} ist an Brokks Rätsel gescheitert.",
    (1, "20"): "Das Schloss am Tor hat sich von selbst zugezogen, als halte es Wache. Brokk nickt in eure Richtung. {Wer} hat ihn mit einem makellosen Rätsel beeindruckt.",
    (1, "1"): "Auf dem Pflaster klebt ein Schatten, der zu keinem Körper gehört. {Wer} hat ihn am Tor verloren und muss ihn vor Sonnenaufgang zurückholen.",
    (2, "m"): "Auf Wirths Tisch glimmt Kreidestaub in sechs Häufchen. {Wer} hat die Runen mit Zauberkreide geordnet.",
    (2, "d"): "Am Gitter sind frische Kratzer, wo ein Dietrich das Schloss geprüft hat. {Wer} hat die Runensteine nach Gehör eingesetzt.",
    (2, "k"): "Im Holz des Tisches klaffen Kerben, wo schwere Hände die Steine in ihre Fassungen gepresst haben. {Wer} war hier.",
    (2, "b"): "Am Gitter ist ein roter Handabdruck. {Wer} hat die Runensteine eingesetzt, bis der Riegel nachgab.",
    (2, "s"): "Im Gewölbe hängt noch ein Ton, sechs Anschläge, einer davon schief. {Wer} hat die Steine zum Klingen gebracht.",
    (2, "p"): "Die Luft ist erfüllt vom Nachhall einer Glocke. {Wer} hat die Runen mit einem Gebet eingesetzt.",
    (2, "w"): "Am Gitter hängen Tannennadeln. {Wer} hat die Steine nach dem Luftzug im Gang gesetzt.",
    (3, "A"): "Im Buch zeigt ein Lesezeichen auf die Seite mit dem Ring, die Stelle selbst ist leer. {Wer} hat Edda versprochen, den Ring ihrer Tochter zu bringen.",
    (3, "B"): "Auf der Buchseite ist ein Abdruck im Staub, in dessen Mitte der Ring fehlt. Edda schaut zur Seite. {Wer} hat den Ring angesteckt.",
    (3, "C"): "Der Ring liegt unberührt im Buch. {Wer} hat Edda um Beistand gebeten, und Edda ist mitgegangen.",
    (4, "m"): "Auf dem Boden der Kammer glimmt ein halb verwischtes Schutzzeichen. {Wer} hat die Fallen mit einem Zauber vermessen.",
    (4, "d"): "Die dritte Bodenplatte ist behutsam ausgehebelt, ein Dietrich steckt noch in der Fuge. {Wer} ist an den Fallen vorbeigeschlichen.",
    (4, "k"): "Im Staub liegt der Abdruck eines Schildes, daneben eine zersprungene Bodenplatte. {Wer} ist einfach durch die Kammer marschiert.",
    (4, "b"): "In der Wand klafft ein Spalt, so breit wie eine Schulter. {Wer} hat sich durch die Kammer gerammt.",
    (4, "s"): "Auf den sicheren Bodenplatten stehen Notenzeichen in Kreide. {Wer} ist im Takt eines Liedes durch die Kammer gegangen.",
    (4, "p"): "Auf dem Boden liegt ein Kreis aus Salz, in dem keine Falle ausgelöst wurde. {Wer} ist betend an den Platten vorbeigegangen.",
    (4, "w"): "Zwischen den Platten liegen Fährten im Staub, jeder Schritt gesetzt. {Wer} hat die Kammer wie einen Wildpfad gelesen.",
    (5, "A"): "Die Siegelringe liegen in kleinen Reihen auf dem Gold. {Wer} hat Siebelzahn beim Sortieren geholfen.",
    (5, "B"): "Unter einer Rolle steht Siebelzahns Siegel. {Wer} hat mit dem Drachen verhandelt und einen Vertrag geschlossen.",
    (5, "C+"): "In der goldenen Tischplatte sind zwei Handabdrücke. {Wer} hat Siebelzahn zum Armdrücken herausgefordert, und der Drache musste nachgeben.",
    (5, "C-"): "Die Tischplatte trägt den Abdruck einer Klaue. {Wer} hat Siebelzahn zum Armdrücken herausgefordert und verloren.",
    (5, "20"): "In der gerissenen Platte ist ein Name frisch eingemeißelt, den du im Staub nicht lesen kannst. {Wer} hat Siebelzahns Rekord im Armdrücken gebrochen.",
    (5, "1"): "Auf dem Tisch liegt eine zerbrochene Tausch-Rune. {Wer} hat beim Armdrücken kurz durch Siebelzahns Augen gesehen.",
    (6, "sieg"): "In Siebelzahns Panzerung klafft eine frische Scharte, in der noch Glut liegt. {Wer} hat den Drachen besiegt.",
    (6, "remis"): "In der Asche liegen zwei Abdrücke nebeneinander, einer vom Drachen und einer von {wer}. Der Kampf endete unentschieden.",
}

# Was eine Figur im Vorbeigehen rät, die die Entscheidung der Station schon getroffen hat.
RAT = {
    (1, "A"): "Brokk lässt sich bitten. Wer höflich fragt, bekommt sein Siegel.",
    (1, "B"): "Brokk hört nicht auf Worte, aber die Angeln halten nicht viel aus. Wer Kraft hat, kommt auch ohne sie hindurch.",
    (1, "C+"): "Brokk liebt Rätsel. Gib ihm eines, das er nicht sofort löst, und er schenkt dir Siegel und Schutzrune.",
    (1, "C-"): "Stell Brokk kein Rätsel, wenn du dir nicht sicher bist. Wer verliert, wird ohne Siegel aufs Pflaster geschoben.",
    (3, "A"): "Edda bittet dich um den Ring für ihre Tochter. Wer ihn nach Usingen bringen will, steht unter ihrem Segen.",
    (3, "B"): "Der Ring der Gier macht stark, doch er nimmt, was du ihm gibst. Ich habe es bereut.",
    (3, "C"): "Lass den Ring im Buch und bitte Edda um Beistand. Sie geht mit, und ihr Zorn trifft den Drachen.",
    (5, "A"): "Siebelzahn sortiert sein Gold gern. Wer ihm dabei hilft, bekommt den ersten Schlag.",
    (5, "B"): "Siebelzahn hält jedes Wort. Wer mit ihm verhandelt, dem trifft er nicht mehr so hart.",
    (5, "C+"): "Siebelzahns Arm ist stark, aber dein Wille kann stärker sein. Der Drache beginnt den Kampf geschwächt.",
    (5, "C-"): "Fordere Siebelzahn nicht heraus, wenn du nicht sicher bist. Wer verliert, geht verwundet in den Kampf.",
}
RAT_ENDKAMPF = "Siebelzahn schlägt zu, sobald du zögerst. Antworte, ehe seine Glut dich erreicht."

BEGEGNUNG = (
    "{Wer} kommt dir entgegen und bleibt kurz stehen. „%s“",
    "Im Fackelschein steht {wer} und grüßt dich knapp. „%s“",
)
GEIST = ("Hinter dir wird es kalt. {Wer} steht dort, durchscheinend, die Kleider von Siebelzahns Flammen versengt. "
         "Die Stimme kommt wie aus weiter Ferne. „Ich bin am Drachen gescheitert. %s“")


def basis(a, n):
    """Entscheidung der Karte a an Station n (A, B, C+ oder C-), sonst None."""
    w = a.get("wahl", {}).get(str(n))
    if n in (1, 5) and w == "C":
        return "C+" if a.get("proben", {}).get(str(n)) else "C-"
    return w if n in ENTSCHEIDUNGSSTATIONEN else None


def spurtat(a, n):
    """Schlüssel der Spur der Karte a an Station n."""
    if n in (2, 4):
        return KLASSE[a["klasse"]]
    if n in (1, 5):
        natur = a.get("natur", {}).get(str(n))
        if natur in (1, 20):
            return str(natur)
    if n == 6:
        return "sieg" if a.get("boss", [32])[0] <= 0 else "remis"
    return basis(a, n)


def ist_tot(a):
    """Der Held dieser Karte ist im Endkampf gestorben."""
    return a["start"] and a["hp"] <= 0


def _eintrag(art, n, vorlage, von="", a=None, tat=None):
    return {"art": art, "n": n, "tat": tat, "von": von,
            "klasse": a["klasse"] if a else 0, "volk": a["volk"] if a else 0, "vorlage": vorlage}


def figur(eintrag, name=None):
    """Wie die Figur im Text heißt: später der echte Name, jetzt Volk und Klasse."""
    if name:
        return name
    if not eintrag["klasse"]:
        return ""
    return "ein %s-%s" % (VOELKER[eintrag["volk"]], NAMEN[KLASSE[eintrag["klasse"]]])


def text(eintrag, name=None):
    wer = figur(eintrag, name)
    return eintrag["vorlage"].format(wer=wer, Wer=wer[:1].upper() + wer[1:])


def texte(z, n):
    """Spuren der Station n als (Art, Text), wie sie im Spielstand liegen."""
    return [(e["art"], text(e)) for e in z.get("spuren", {}).get(str(n), [])]


def ziehe(uebersicht, z, n):
    """Wählt die Spuren für Karte z an Station n aus dem Stand der anderen Karten."""
    zufall = random.Random("%s:%d" % (z["wurzel"], n))
    k = KLASSE[z["klasse"]]
    legende = LEGENDE.get((n, k)) or LEGENDE.get((n, None))
    liste = [_eintrag("legende", n, legende)] if legende else []
    vorn = [(w, a) for w, _, a in uebersicht if w != z["wurzel"] and a["start"] and a["station"] > n]
    zufall.shuffle(vorn)
    geister = [x for x in vorn if ist_tot(x[1])]
    rest = list(vorn)  # gemischte Reihenfolge, daraus kommt auch das Überbleibsel
    erste = None
    if geister:
        erste = geister[0]
        a = erste[1]
        naechste = next((m for m in ENTSCHEIDUNGSSTATIONEN if m >= n), None)
        rat = RAT.get((naechste, basis(a, naechste))) if naechste else RAT_ENDKAMPF
        if rat:
            liste.append(_eintrag("geist", n, GEIST % rat, erste[0], a))
        else:
            erste = None
    else:
        for x in vorn:
            rat = RAT.get((n, basis(x[1], n)))
            if rat:
                erste = x
                liste.append(_eintrag("begegnung", n, zufall.choice(BEGEGNUNG) % rat, x[0], x[1]))
                break
    # Höchstens ein Überbleibsel einer anderen Karte dazu.
    for x in rest:
        if x is erste or ist_tot(x[1]):
            continue
        tat = spurtat(x[1], n)
        vorlage = SPUR.get((n, tat))
        if vorlage:
            liste.append(_eintrag("spur", n, vorlage, x[0], x[1], tat))
            break
    return liste
