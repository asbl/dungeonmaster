"""Erzähltexte für Wirths Prüfung. Entscheidungen und Würfe wertet kampagne.py aus."""

# Kennzeichen für Stimmungstext. Die Anzeige setzt solche Absätze kursiv und
# trennt sie so von Anweisungen und Rückmeldungen.
STIMMUNG = "~"


def erz(satz):
    """Ein Satz Stimmungstext."""
    return STIMMUNG + satz


def stimmung(zeilen):
    """Mehrere Sätze Stimmungstext."""
    return [STIMMUNG + z for z in zeilen]

BASIS = {"w": "Der Golem Brokk", "g": "Das Gespenst Edda", "b": "Der Drache Siebelzahn",
         "a": ("Feueratem", "Klauenhieb", "Schwanzpeitsche", "Todesstoß")}

KLASSE = {1: "m", 2: "d", 3: "k", 4: "b", 5: "s", 6: "p", 7: "w"}

# Der Grund für den Abstieg bestimmt später die Wahl des Schatzes.
START_KLASSE = {
    "p": "Du bist Paladin. Als die Glocke deiner Kapelle zum letzten Mal schlug, erstarrten die zwölf Ritter vor dem Altar zu Stein. Der Klöppel dieser Glocke liegt heute in Siebelzahns Hort.",
    "w": "Du bist Waldläufer. Jeden Herbst folgst du den weißen Hirschen über den Pass. Diesmal enden alle Fährten an der Kellertür des Usinger Schlosses.",
    "m": "Du bist Magier. Seit deine Meisterin verschwand, suchst du in ihrem Zauberbuch nach einer Spur. Die letzte Seite fehlt. Wirth behauptet, er habe diese Seite im Hort des Drachen gesehen.",
    "d": "Du bist Dieb. Die Gilde verlangt einen Beweis deines Könnens. Bring ihr die schwarze Münze aus Siebelzahns Hort, und du gehörst zu ihrem inneren Kreis.",
    "k": "Du bist Krieger. Dein Vater verließ die Drachenwacht mitten in der Schlacht. Auf seinem Schild siehst du noch, wo man das Zeichen der Wacht entfernt hat. Das Recht auf das Zeichen musst du dir selbst verdienen.",
    "b": "Du bist Barbar. Vor drei Wintern verstummte das Horn deines Clans am Nordpass. Über dem brennenden Dorf sahst du die Schwingen eines Drachen. Jetzt hast du seine Spur gefunden.",
    "s": "Du bist Barde. Vom Lied über den Fall der alten Burg fehlt dir nur die letzte Strophe. Siebelzahn war damals dabei. Er allein kennt sie noch.",
}
START_STARK = (
    "Du hebst das eiserne Fallgitter am Kellereingang mit einer Hand an.",
    "Du steigst die ausgetretenen Stufen hinab, ohne dass dein Schritt im Gewölbe widerhallt.",
    "In den Kerben an der Kellerwand erkennst du die Wegzeichen der alten Wache.",
    "Einer der Wächter am Eingang nimmt dich ins Vertrauen. „Der Drache hält jedes Wort. Wähle deine eigenen mit Bedacht.“",
)
START_SCHWACH = (
    "Schon auf der Treppe zieht das Gewicht deiner Ausrüstung an den Schultern.",
    "Dein Stiefel streift einen losen Stein. Du hörst ihn lange fallen.",
    "Du drehst die Karte zweimal, bis du darauf die Treppe findest.",
    "Für Wirth hast du dir eine förmliche Begrüßung zurechtgelegt. Jetzt fällt dir kein Wort davon ein.",
)


VOELKER = {1: "Mensch", 2: "Zwerg", 3: "Elf"}
HERKUNFT = {
    1: "Als Kind hast du auf dem Usinger Schlossplatz gespielt. Der Brunnen dort ist trocken, seit unter der Stadt ein Drache haust.",
    2: "In deiner Sippe trägt jeder Steinmetz sein eigenes Zeichen. Am Fuß der Treppe findest du das deiner Großmutter.",
    3: "Du erinnerst dich an die Eiche, die hier stand, lange bevor die Menschen das Schloss bauten. Eine ihrer Wurzeln ragt noch immer durch die Kellerdecke.",
}
HEIMWEG = {
    1: "Durch einen Spalt hörst du Kinder auf dem Schlossplatz. Jetzt weißt du, wo das Wasser des Brunnens geblieben ist.",
    2: "Auf dem Rückweg entdeckst du neben dem Zeichen deiner Großmutter einen zweiten, frisch geschlagenen Hammer. Jemand aus deiner Sippe ist noch hier unten.",
    3: "Als du im Vorbeigehen die alte Wurzel berührst, spürst du zum ersten Mal seit hundert Wintern wieder den Wind in ihrer Krone.",
}


EINGANG = ("Du stehst am Kellereingang des Usinger Schlosses. Unten an der Treppe wartet Magier Wirth, der dich prüfen wird. "
           "Hinter ihm beginnt der Dungeon des Drachen Siebelzahn.")
WIRTH_TORE = ("Im Fackelschein blitzen die blauen Ränder von Wirths Brille auf. „Wer Siebelzahn bezwingt, darf eine Gabe aus dem Hort wählen. "
              "Zuerst brauchst du den Schlüssel zum Tor. Er liegt in einer dieser fünfzehn Truhen.“ "
              "Als sich hinter den Truhen der steinerne Torwächter Brokk regt, drehst du dich nach Wirth um. Der Magier ist verschwunden.")


def start(z):
    eig = z["eig"]
    return [EINGANG, START_KLASSE[KLASSE[z["klasse"]]], HERKUNFT[z.get("volk", 1)], START_STARK[eig.index(2)],
            START_SCHWACH[eig.index(-2)], WIRTH_TORE]


# Die drei Begegnungen vor der jeweiligen Wahl.
E1_KLASSE = {
    "p": "Brokk betrachtet dein Ordenszeichen. „Du suchst die zwölf Ritter. Ihre Schatten sind hier vorbeigezogen.“",
    "w": "Zwischen Brokks Füßen findest du ein Büschel weißes Winterhaar.",
    "m": "Brokk mustert deinen Stab. „Die letzte Magierin, die hier stand, hat mir dieses Tor anvertraut.“",
    "d": "Brokks Blick wandert von deinen Händen zum Dolch an deinem Gürtel. Auf seiner Brust glänzt ein silbernes Siegel.",
    "k": "Brokk berührt die blanke Stelle auf deinem Schild. „Ich kannte den ersten Träger.“",
    "b": "In Brokks Schulter steckt eine Pfeilspitze. Du erkennst die Arbeit der Schmiede vom Nordpass.",
    "s": "Du summst leise das Lied von der alten Burg. Brokk neigt den Kopf. „Diese Melodie habe ich zuletzt gehört, als die Burg noch stand.“",
}


def gnom_im_archiv(z):
    return z["wahl"].get("1") == "B"


def einleitung(n, z):
    k = KLASSE[z["klasse"]]
    if n == 1:
        return ("Der Schlüssel öffnet das äußere Schloss. Innen hält ein eiserner Riegel das Tor zu. Als Brokk vortritt, glühen Runen um seine Füße. "
                "„Der Riegel gehorcht mir. Warum soll ich dich durchlassen?“ " + E1_KLASSE[k])
    if n == 3:
        suche = ("Du findest weder Wirths Namen noch deinen eigenen." if k == "m"
                 else "Dein Name steht neben Eddas. Von Wirth fehlt jede Spur.")
        bitte = (suche + " „Die Karte kennt noch keine Magier“, erklärt Edda. „Kannst du das ändern?“ "
                 "Sie greift nach dem Ring. Ihre Finger gleiten durch das Gold. "
                 "„Meine Tochter lebt am Markt in Usingen. Sie ist meine Erbin. Bringst du ihr den Ring? Wer ihn ohne Erbrecht trägt, bezahlt seine Kraft mit Lebensjahren.“")
        if gnom_im_archiv(z):
            return (bitte + " Neben ihr sucht Brockelbock Balkenknick nach dem Bauplan des Tors. "
                    "Der Gnom misst zwei Meter zwölf und raucht unablässig Pfeife. „Die Angeln sind aus Eichenstahl“, "
                    "knurrt er. Dann donnert seine Faust auf den Tisch. „Wer hat sie verbogen?“")
        return bitte
    if "gnom" in z["items"]:
        return ("„Du bist kleiner geworden, Brockelbock.“ Siebelzahn beugt sich zu ihm herab. "
                "Der Gnom nimmt langsam die Pfeife aus dem Mund. „Wiederhol das.“ Seine Finger schließen sich um den Hammerstiel.")
    ring = {"A": "„In deiner Tasche trägst du Gold, das dir nicht gehört.“ Du erzählst ihm von deinem Versprechen.",
            "B": "„Den Ring kenne ich.“ Sein Auge verengt sich. „Wie viel hat er dir schon genommen?“",
            "C": "Edda tritt ins Licht. Der Drache senkt für einen Augenblick den Kopf. „Hüterin des Archivs.“"}.get(z["wahl"].get("3"), "")
    return ("Siebelzahn öffnet ein bernsteinfarbenes Auge. " + ring).strip()


# Station 1 – Das Tor
NACH1_A = {
    "p": "Du legst dein Schwert auf den Boden und sprichst den alten Pilgergruß.",
    "w": "Du zeigst Brokk das weiße Haar. „Ich suche meine Herde. Darf ich ihrer Spur folgen?“",
    "m": "Du löschst das Licht an deiner Stabspitze und bittest um Einlass. Brokk erkennt den Gruß deiner Meisterin.",
    "d": "Du legst deinen Dietrich offen auf die Handfläche und bittest um Durchlass. „Den kannst du behalten“, sagt Brokk.",
    "k": "Du grüßt Brokk mit der Faust am Herzen. Der Golem erwidert den Gruß der Drachenwacht.",
    "b": "Du lässt die Axt am Gürtel und bittest nach der Sitte deines Clans um freies Geleit. Brokk antwortet in deiner Sprache.",
    "s": "Du singst die alte Bitte um Gastrecht. Brokk fällt mit tiefer Stimme in die letzte Zeile ein.",
}
NACH1_B = {
    "p": "Du schiebst den Knauf deines Schwerts unter den Riegel und drückst die Klinge nach unten.",
    "w": "Du schlingst einen Lederriemen um den Riegel und ziehst mit beiden Händen.",
    "m": "Du setzt den Stab am Tor an. Mit jedem Wort deines Kraftzaubers biegt sich das Holz ein Stück weiter.",
    "d": "Du schiebst dein Brecheisen in den Spalt unter dem Tor und wirfst dich mit deinem ganzen Gewicht darauf.",
    "k": "Du setzt den Schild gegen das Tor und stemmst dich mit der Schulter dagegen. Das Metall knirscht.",
    "b": "Du packst die Eisenringe. Die Sehnen an deinen Armen treten hervor, als du die Torflügel auseinanderziehst.",
    "s": "Du schlägst die tiefste Saite deiner Laute an. Als die Beschläge mitschwingen, wirfst du dich gegen das Tor.",
}
NACH1_C_OK = {
    "p": "Du fragst Brokk, wie ein Ritter gleichzeitig knien und Wache halten kann. Er betrachtet ratlos seine Knie.",
    "w": "Du zeichnest eine Fährte in den Staub. Brokk erkennt das Tier, aber nicht, in welche Richtung es lief.",
    "m": "Du zeichnest ein Rätsel aus verschlungenen Runen in den Staub. Brokk verfolgt die Linien, bis er wieder am Anfang ankommt.",
    "d": "Du beschreibst einen Diebstahl in einem versiegelten Raum. Brokk verlangt dreimal, dass du ihm den Grundriss zeigst.",
    "k": "Du zeichnest mit einem Stock eine aussichtslose Schlacht in den Sand. Brokk findet den einzigen Weg aus der Umzingelung nicht.",
    "b": "Du stellst ein Rätsel aus deiner Heimat. Brokk kennt alle Tiere des Waldes, aber keines, das auf dem Eis des Nordpasses jagt.",
    "s": "Du singst ein Rätsel, dessen Lösung in den Pausen zwischen den Tönen liegt. Brokk hört nur auf die Worte.",
}
NACH1_C_FAIL = {
    "p": "„Ein Schwur“, antwortet Brokk noch vor dem letzten Vers deines Rätsels.",
    "w": "Brokk zählt die Abdrücke. „Nur ein Fuchs. Auf dem Rückweg trat er in seine eigene Spur.“",
    "m": "„Die Mondrune“, antwortet Brokk. „Deine Meisterin hat mir dasselbe Rätsel gestellt.“",
    "d": "Brokk löst dein Rätsel und fängt die Hand ab, mit der du nach seinem Siegel greifst.",
    "k": "Brokk setzt einen Kiesel hinter deine Schlachtreihe. Mit einem einzigen Zug hat er dein Rätsel gelöst.",
    "b": "„Ein Schneewolf“, sagt Brokk. „Ich habe selbst einmal am Nordpass Wache gehalten.“",
    "s": "Noch vor der letzten Strophe singt Brokk die Antwort.",
}


def nach1(z):
    k = KLASSE[z["klasse"]]
    w = z["wahl"]["1"]
    natur = z.get("natur", {}).get("1")
    if w == "A":
        zeilen = [NACH1_A[k], "Brokk legt dir sein Siegel in die Hand, hebt den Riegel und zieht das Tor auf."]
    elif w == "B":
        zeilen = [NACH1_B[k], "Die Angeln verbiegen sich. Der Riegel springt aus seiner Halterung und du schlüpfst hindurch. Hinter dir schlägt Brokk die Glocke der Torschmiede."]
    elif natur:
        zeilen = [WENDUNG[1, natur]]
    elif z.get("proben", {}).get("1"):
        zeilen = [NACH1_C_OK[k], "Schließlich gibt Brokk auf. Er überreicht dir sein Siegel und öffnet das Tor."]
        if z["eig"][2] == 2:
            zeilen.append("Mit dem Finger ritzt er dein Rätsel in den Stein. Darunter lässt er Platz für die Lösung.")
    else:
        zeilen = [NACH1_C_FAIL[k], "„Den Durchlass hast du dir mit dem Schlüssel verdient. Das Siegel bleibt hier.“ Brokk schiebt dich durchs Tor. Du stürzt auf das Pflaster."]
    if "schwert" in z["items"]:
        zeilen.append("Aus der Halterung am Tor nimmst du ein rostiges Schwert.")
    else:
        zeilen.append("Der herabgefallene Stein hat das Schwert in der Wandhalterung eingeklemmt.")
    zeilen.append("In der Schreibstube liegen sechs Runensteine auf Wirths Schreibtisch. Dahinter glitzert ein Heiltrank.")
    return zeilen


# Jede Spur führt von der Schreibstube über Eddas Archiv bis in die Halle.
SPUR = {
    "p": "Im Läutebuch steht neben dem letzten Glockenschlag ein einziger Satz. „Die Wache endet mit dem zweiten Ton.“",
    "w": "Unter der Schreibbank liegt ein abgeworfenes Geweih. Zwischen den Enden hängt blühender Ginster. Draußen liegt Schnee.",
    "m": "Auf Wirths Tisch liegt ein Brief deiner Meisterin. Die Tinte glänzt noch feucht. „Die Pforte lässt sich nur von der anderen Seite schließen.“",
    "d": "Am Türrahmen ertastest du drei Kerben. Deine Gilde markiert so den Eingang zu einem Fluchtweg.",
    "k": "Im Wachbuch findest du den Namen deines Vaters. „Fahnenflucht.“ Neben dem Eintrag steht in blasser Tinte „Siehe Befehl im Archiv“.",
    "b": "Eine Karte zeigt dein Dorf am Nordpass. Rote Pfeile führen aus dem Wald zu den Häusern. Sie tragen das Zeichen der Pechwerfer.",
    "s": "Auf einem Notenblatt erkennst du den Refrain deines Liedes. Unter der Melodie verläuft eine zweite Stimme, die du noch nie gehört hast.",
}
ARCHIV = {
    "p": "Auf einem alten Wandbild erkennst du die zwölf Ritter. Ihre Schatten halten in einem Gewölbe ein Tor gegen eine schwarze Flut.",
    "w": "Edda klappt eine Seekarte auf. Darunter liegt der Plan eines Tunnels durch den Berg. An seinem Ende hat jemand eine Sonne eingezeichnet.",
    "m": "Edda zeigt dir eine versiegelte Pforte hinter dem Regal. Auf dein Klopfen antwortet jemand von drüben. Dreimal kurz, zweimal lang. Euer Zeichen.",
    "d": "Drei Kerben im Plan führen zu einem Seitengang. Der Eingang ist frisch zugemauert. Der Gang endet hinter der letzten Falle.",
    "k": "In der Falte des Plans findest du den versiegelten Befehl und steckst ihn nach dem Lesen ein. „Verlass deinen Posten. Bring die Verwundeten zum Fluss.“ Die Unterschrift ist verwischt.",
    "b": "Im Bericht über den Brand liest du von brennenden Pechkugeln. Jemand hat mit Kohle einen Drachen vor die fliehenden Menschen gezeichnet.",
    "s": "Edda zeigt dir eine Liste der Kinder, die in der Brandnacht entkamen. Ihre Namen passen Silbe für Silbe zur zweiten Stimme.",
}
AUFLOESUNG = {
    "p": "„Ihre Schatten hielten das Wasser zurück, bis der Damm stand“, sagt Wirth. „Jetzt warte ich auf jemanden, der sie heimläutet.“",
    "w": "Ein warmer Luftzug streift dein Gesicht. Hinter Siebelzahn hörst du Hufe. „Eine Lawine hat den Pass verschüttet“, sagt er. „Ich habe ihnen den Weg ins Wintertal gezeigt.“",
    "m": "Wirth tritt aus dem Schatten einer Säule. Du klopfst ihm das Zeichen vor. Er nickt. „Sie hält die Pforte von drüben verschlossen. Die letzte Seite beschreibt, wie du den Zauber auf einen Gegenstand überträgst.“",
    "d": "Hinter der letzten Falle entdeckst du drei Kerben im Mauerwerk. Hier endet der zugemauerte Gang. In einer Nische liegt eine leere Münzkapsel. „Deine Gilde bringt mir jedes Jahr eine davon“, raunt Siebelzahn.",
    "k": "Du zeigst Tschiegnar den Befehl für deinen Vater. Er erkennt sein Siegel. „Ich habe deinen Vater geschickt. Er hat zwölf Menschen gerettet. Morgen lasse ich den Eintrag streichen.“",
    "b": "Siebelzahn zeigt dir die Brandnarben unter seinem Flügel. „Ich hielt die Pechkugeln ab. Dein Horn habe ich aus der Glut geborgen.“ Du hast drei Winter lang den Retter deines Dorfes gejagt.",
    "s": "Als du die Namen singst, stimmt Clenkey mit ein. „Meine Großmutter sang mir diese Zeile vor. Sie war eines der Kinder.“",
}


# Station 2 – Die Schreibstube
NACH2_KLASSE = {
    "p": "Du setzt die Runen ein. Mit jedem Stein klingt ein höherer Glockenton durch das Gewölbe.",
    "w": "Du fügst die Steine der Stärke nach in die Fassungen. Im Luftzug hinter dem Gitter riechst du frisches Gras.",
    "m": "Du streichst Kreidestaub über die Runen. Eine nach der anderen flammt auf, als du die Steine in die richtige Reihenfolge legst.",
    "d": "Mit dem Ohr am Gitter schiebst du die Steine in ihre Fassungen. Beim sechsten Klicken löst sich der Riegel.",
    "k": "Du setzt die Steine der Stärke nach in die Kerben. Tief in der Wand läuft eine Kette über ein Zahnrad.",
    "b": "Du ordnest die Steine wie die Markierungen auf dem Pass, vom kleinsten Zeichen bis zum größten. Die letzte Rune glüht rot.",
    "s": "Jeder Stein klingt beim Anschlagen anders. Als die sechs Töne eine aufsteigende Tonleiter bilden, löst sich der Riegel.",
}
NACH2_RUECK = {
    "A": "Das Siegel wird warm, als du dich über Wirths Schreibtisch beugst. Im Wachs seiner Briefe erkennst du Brokks Zeichen.",
    "B": "Im Gang hallen schwere Schritte. „Wo sind die Pläne für das Tor?“ Eine Tür schlägt zu. Pfeifenrauch zieht unter ihr hervor.",
    "C": "Hinter dir hörst du Brokk leise die Worte deines Rätsels wiederholen.",
}


def nach2(z):
    w = z["wahl"]["1"]
    natur = z.get("natur", {}).get("1")
    if natur == 20:
        rueck = "Durch den Lichtschacht fällt Mondschein. Du hörst Brokks schwere Schritte oben auf dem Wehrgang."
    elif natur == 1:
        rueck = "Auf der Wand gegenüber siehst du deinen Schatten. Er legt den Finger an die Lippen. Deine Hände ruhen auf dem Tisch."
    elif w == "C" and not z.get("proben", {}).get("1"):
        rueck = "Hinter dir fällt das Tor ins Schloss. Der Aufprall hallt bis in die Schreibstube."
    else:
        rueck = NACH2_RUECK[w]
    zeilen = [rueck]
    if "heiltrank" in z["items"]:
        if z["eig"][2] == 2:
            zeilen.append("Ein Blick auf die schwächste Rune genügt dir, um das Muster zu erkennen.")
        elif z["eig"][2] == -2:
            zeilen.append("Zweimal musst du die verblassten Zahlen im Licht der Fackel nachziehen.")
        zeilen += [NACH2_KLASSE[KLASSE[z["klasse"]]], "Das Gitter hebt sich. Du nimmst den Heiltrank an dich."]
    else:
        zeilen.append("Ein Luftzug verrät dir einen schmalen Gang hinter der Wandverkleidung. Du zwängst dich hindurch. Der Heiltrank bleibt hinter dem Gitter.")
    zeilen.append(SPUR[KLASSE[z["klasse"]]])
    zeilen.append("Im Archiv schlägt das Gespenst Edda ein Buch auf. Auf der linken Seite liegt ein goldener Ring, rechts siehst du eine Karte des Dungeons. Als Edda zur Tür gleitet, wandert ihr Name mit.")
    return zeilen


# Station 3 – Das Archiv
NACH3_A = {
    "p": "Du legst die Hand auf das Ordenszeichen und schwörst, Eddas Tochter zu finden.",
    "w": "Du prägst dir den Weg zum Haus der Tochter ein und versprichst Edda, ihr den Ring zu bringen.",
    "m": "Du erkennst die Schutzzeichen auf der Innenseite des Rings. Du wickelst ihn in ein Tuch und gibst Edda dein Wort.",
    "d": "Der Ring ist ein Vermögen wert. Du widerstehst der Versuchung. „Deine Tochter bekommt ihn. Ich schwöre es.“",
    "k": "Du legst die Hand aufs Herz und schwörst bei der Drachenwacht, den Ring zurückzubringen.",
    "b": "Du schwörst bei der Ehre deines Clans, den Ring zu überbringen. Edda legt die Hand auf die Stelle, an der ihr Herz einst schlug.",
    "s": "Du fragst nach dem Namen ihrer Tochter und fügst ihn in deinen Reisegesang ein. „So kann ich ihn nie vergessen.“",
}
NACH3_B = {
    "p": "Du ziehst den Ring über den Finger. Das Ordenszeichen auf deiner Brust wird kalt.",
    "w": "Du steckst den Ring an. Selbst das Rascheln der Mäuse hinter der Wand verstummt.",
    "m": "Als du den Ring ansteckst, glüht eine Rune auf. Du übersetzt sie einen Augenblick zu spät. „Gier.“",
    "d": "Du schiebst dir den Ring auf den Finger. Für einen Augenblick hörst du jede einzelne Münze im Hort des Drachen klirren.",
    "k": "Du steckst den Ring an. Das Zeichen der Drachenwacht auf dem Bauplan verblasst vor deinen Augen.",
    "b": "Du streifst den Ring über. Du spürst die Kraft eines ganzen Rudels und den Hunger eines jeden einzelnen Wolfs.",
    "s": "Du steckst den Ring an und summst einen Ton. Der Ring antwortet einen Halbton tiefer.",
}
NACH3_C = {
    "p": "Du lässt den Ring liegen. „Kennst du den Weg der zwölf Ritter?“ Edda nickt und geht dir voraus.",
    "w": "Du lässt den Ring im Buch. Edda folgt dir, um dir die Stelle zu zeigen, an der die Hirsche verschwanden.",
    "m": "Du zeichnest einen Kreis um den Ring im Buch. Das Gold ist vor fremden Händen sicher. Edda willigt ein, dich zu begleiten.",
    "d": "Du lässt den Ring liegen und fragst Edda nach dem Weg an den Fallen vorbei. „Ich zeige ihn dir“, sagt sie.",
    "k": "Du bittest Edda um Beistand. „Ich habe schon einmal an der Seite deiner Familie gekämpft“, sagt sie und tritt neben dich.",
    "b": "Du lässt den Ring im Buch. Als du vom verlorenen Horn erzählst, bittet Edda dich, mitkommen zu dürfen. „Ich kenne seinen Klang.“",
    "s": "Du spielst die ersten Takte des alten Liedes. Edda singt die zweite Stimme. Als du aufbrichst, folgt sie dir.",
}


def nach3(z):
    k = KLASSE[z["klasse"]]
    w = z["wahl"]["3"]
    zeilen = ["Edda weist auf einen Holzschild am Regal. Du löst ihn vom Haken." if "schild" in z["items"]
              else "Der Holzschild liegt unter dem umgestürzten Regal begraben."]
    if "gnom" in z["items"]:
        zeilen.append("Du lässt den Ring im Buch. „Ich habe die Angeln verbogen. Ich helfe dir nachher, sie zu richten.“ Brockelbock mustert dich lange. "
                      "„Ich mag niemanden. Den Drachen am allerwenigsten. Und allein richte ich das Tor ganz sicher nicht.“ Er schultert den Hammer.")
    else:
        zeilen.append({"A": NACH3_A, "B": NACH3_B, "C": NACH3_C}[w][k])
        if gnom_im_archiv(z):
            zeilen.append("Brockelbock klemmt sich die Pläne unter den Arm und stapft fluchend zum Tor zurück.")
    if w == "A":
        zeilen.append("Du verwahrst den Ring in deiner Tasche. Edda segnet dich. Ihr Schutz gilt dem ersten Treffer des Drachen.")
        if z["eig"][3] == 2:
            zeilen.append("„Wenn sie dich fragt, woher du kommst, sag ihr, dass die Rosen im Burghof wieder blühen.“")
        elif z["eig"][3] == -2:
            zeilen.append("Du suchst nach Worten, um ihr zu danken. Edda nickt. Sie hat dich verstanden.")
    elif w == "B":
        zeilen.append("Das Gold zieht sich eng um deinen Finger. Unter deinem Daumen gibt die Tischkante nach. Schon diese kleine Kraftprobe raubt dir den Atem.")
    zeilen.append(ARCHIV[k])
    zeilen.append("Als du den Bauplan ergänzt, fließt blaue Tinte über die Karte. "
                  + ("Im Archiv erscheint dein eigener Name. " if k == "m" else "")
                  + "Vor der Schatzkammer steht „Wirth“. Zwischen euch liegt ein Gang voller Stolperdrähte.")
    return zeilen


# Station 4 – Die Fallenkammer
NACH4_WAHL = {
    "A": "Du tastest nach dem Ring in deiner Tasche. Eddas Segen schützt dich erst, wenn du dem Drachen gegenüberstehst.",
    "B": "Der Ring zerrt dich zu einer Goldmünze auf den Fliesen. Quer darüber verläuft ein hauchdünner Draht.",
    "C": "Edda gleitet durch die Wand. Von der anderen Seite zeigt sie dir, hinter welchen Schlitzen die Armbrüste gespannt sind.",
}
NACH4_KLASSE = {
    "p": "Du fängst mit dem Rand deines Schilds eine herabschnellende Klinge ab.",
    "w": "Zwischen den Drähten erkennst du die schmalen Tritte eines Kalbs. Du setzt die Füße genau in seine Spur.",
    "m": "Du lässt einen Funken am ersten Draht entlanglaufen. Wo er sich teilt, liegen zwei Auslöser dicht beieinander.",
    "d": "Die Kratzspuren um die Bodenplatten verraten dir, welche sich unter deinem Gewicht senken würden.",
    "k": "Hinter dem Schild deines Vaters rückst du von einer Mauernische zur nächsten vor.",
    "b": "Du schiebst die Schneide deiner Axt unter eine lose Platte und verkeilst sie mit einem Stück Holz.",
    "s": "Du zupfst vorsichtig an einem lockeren Draht. Sein tiefer Ton verrät dir, wie weit er durch den Gang gespannt ist.",
}


def nach4(z):
    hinweis = NACH4_WAHL[z["wahl"].get("3", "A")]
    if "gnom" in z["items"]:
        hinweis = ("Brockelbock bläst Pfeifenrauch dicht über die Fliesen. Im Rauch zeichnen sich die Drähte ab. "
                   "„Drei“, murmelt er. Dann hält er dich am Kragen fest. „Vier.“")
    zeilen = [hinweis, NACH4_KLASSE[KLASSE[z["klasse"]]]]
    if "4" in z.get("gefallen", {}):
        zeilen.append("Du folgst dem gerissenen Seil bis zur Winde und blockierst das Zahnrad. Die Fallen im Gang verstummen.")
    elif z["eig"][1] == 2:
        zeilen.append("Im Sprung über den letzten Draht fängst du dich auf dem schmalen Mauersims ab.")
    elif z["eig"][1] == -2:
        zeilen.append("Der Weg über den Sims ist dir zu schmal. Du kriechst unter den letzten Drähten hindurch.")
    if "seil" in z["items"]:
        zeilen.append("Du löst das Zugseil von der Winde. Es ist stark genug, um einen Drachen zu fesseln.")
    if z["hp"] * 2 <= z["hp_max"]:
        zeilen.append("Am Ende des Gangs lehnst du dich an die kühle Wand, bis der Schwindel nachlässt.")
    if z.get("natur", {}).get("1") == 1:
        zeilen.append("Im Feuerschein wirft der Drache vor dir zwei Schatten. Einer hat deine Gestalt. Er winkt dich zu sich.")
    if z.get("volk", 1) == 1:
        zeilen.append("Eine Leitung mit dem Wappen der Stadt mündet in einen steinernen Trog. Siebelzahns Trinknapf.")
    zeilen.append("Vor der Schatzkammer blitzt im Schatten einer Säule Wirths blaue Brille auf. Zu seinen Füßen ruht Siebelzahn auf einem Berg aus Gold. Tschiegnar schiebt zwei Silberstücke über einen Steintisch. „Auf den Neuankömmling.“ Clenkey seufzt. „Du wettest schon wieder gegen Siebelzahn?“ Der alte Krieger grinst. „Irgendwann muss ich recht behalten.“ Clenkey zeigt auf die Tischplatte. "
                  "„Seit dreihundert Jahren hat niemand die Klaue des Drachen auf diese Platte gedrückt.“")
    return zeilen


# Station 5 – Siebelzahn
NACH5_WAHL = {
    "A": "Zwischen den Münzen liegen Hunderte von Siegelringen. Du bietest an, sie nach den Wappen der alten Häuser zu ordnen. "
         "„Nach der Prüfung“, sagt Siebelzahn und schiebt die Ringe beiseite. Dabei entdeckst du eine Lücke unter seiner Flügelschuppe.",
    "B": "„Seit Wirth den Schacht versiegelt hat, sehe ich die Sterne nur noch im Traum“, sagt Siebelzahn. "
         "Du versprichst, Wirth um die Öffnung des Schachts zu bitten. Dafür schwört Siebelzahn, die Wucht seiner Schläge zu mindern.",
    "C": "Du forderst Siebelzahn zum Armdrücken heraus. Tschiegnar prüft die Stellung eurer Arme. "
         "„Erst wenn die Klaue den Stein berührt, fällt der Rekord.“ Clenkey deutet auf zwei Pfeile. "
         "„Hier wurden einst Verträge geschlossen. Durch die Tausch-Rune musste jeder die Welt mit den Augen seines Gegenübers sehen. Fass sie bloß nicht an.“",
}
NACH5_KLASSE = {
    "p": "Du schließt das Visier. Im Dunkeln hörst du zwölf Stimmen deinen Eid sprechen.",
    "w": "Du spannst den Bogen. Der Luftzug von Siebelzahns Flügeln zerrt an den Federn deines Pfeils.",
    "m": "Über deiner Stabspitze sammeln sich die ersten Funken des Sternenfeuers.",
    "d": "Du merkst dir, wo der Schatten von Siebelzahns Flügel auf den Boden fällt.",
    "k": "Du ziehst den Riemen am Schild deines Vaters fest und gehst in Deckung.",
    "b": "Du suchst einen erhöhten Absprungpunkt. Von der zerbrochenen Säule aus könntest du seinen Rücken erreichen.",
    "s": "Du schlägst den ersten Akkord des alten Liedes an. Siebelzahn erkennt ihn. Für einen Atemzug weicht er zurück.",
}


def nach5(z):
    w = z["wahl"].get("5", "A")
    zeilen = [AUFLOESUNG[KLASSE[z["klasse"]]], NACH5_WAHL[w]]
    if w == "C":
        if "gnom" in z["items"]:
            zeilen.append("Brockelbock rammt einen Keil in die Fuge vor deinen Stiefeln. Jetzt hast du Halt.")
        elif "begleiter" in z["items"]:
            zeilen.append("„Er hat sich am linken Flügel verletzt“, flüstert Edda. „Zwing ihn, sein Gewicht dorthin zu verlagern.“")
        elif "ring" in z["items"]:
            zeilen.append("Der Ring zieht deine Hand zum Gold auf dem Boden. Du kämpfst gegen ihn und den Drachen zugleich.")
        elif "siegel" in z["items"]:
            zeilen.append("Brokks Siegel wird heiß. Für einen Augenblick spürst du die Kraft des steinernen Wächters in deinem Arm.")
        natur = z.get("natur", {}).get("5")
        if natur:
            zeilen.append(WENDUNG[5, natur])
        elif z.get("proben", {}).get("5"):
            zeilen.append("Eine Fingerbreite über dem Stein gibt Siebelzahn auf. Seine Klaue zittert. „Der Sieg gehört dir. Der Rekord bleibt mir.“")
        else:
            zeilen.append("Siebelzahn drückt deine Hand auf den Stein. Du hast verloren. Der Schmerz zieht bis in die Schulter.")
    elif w == "B" and z["eig"][3] == 2:
        zeilen.append("Du fragst, welches Sternbild er am meisten vermisst. „Den Schwan“, sagt er leise.")
    zeilen.append(NACH5_KLASSE[KLASSE[z["klasse"]]])
    zeilen.append("Wirth nimmt den Schlüssel zur Fallensteuerung zurück und hebt seinen Stab. „Zwei Angriffe lang schützt mein Stab euer Leben. Nutze die Zeit, um seinen Panzer zu brechen. Steht ihr nach dem vierten Angriff beide noch, bleibt die Kammer zu.“ Siebelzahn entfaltet die Flügel.")
    return zeilen


# In der Halle fällt die Entscheidung über die Gabe. Auf dem Rückweg zählen die Versprechen.
ENDE_ERGEBNIS = {
    ("S", "p"): "Licht bricht aus deinem Ordenszeichen. Siebelzahn schirmt die Augen mit dem Flügel ab und senkt den Kopf.",
    ("U", "p"): "Dein Schild glüht. Siebelzahn lässt die Klaue darauf ruhen, bis Wirth euch trennt.",
    ("N", "p"): "Siebelzahns Pranke drückt dich auf ein Knie. Du gibst das Zeichen zum Abbruch.",
    ("S", "w"): "Dein Pfeil heftet die Spitze des Flügels an die Holztür. Siebelzahn gibt sich geschlagen.",
    ("U", "w"): "Dein Köcher ist leer. Siebelzahn holt tief Luft, doch seiner Kehle entweicht nur ein Rauchkringel.",
    ("N", "w"): "Die Sehne reißt. Du wirfst dich hinter einen Pfeiler und hebst die Hand zum Zeichen der Aufgabe.",
    ("S", "m"): "Dein Sternenfeuer durchbricht den Flammenstrahl. Als der letzte Funke auf seinen Schuppen erlischt, senkt Siebelzahn den Kopf.",
    ("S", "d"): "Du tauchst in den Schatten des Flügels. Ein Stich in die Lücke zwischen zwei Schuppen genügt. Siebelzahn zieht die Klaue zurück und gibt auf.",
    ("S", "k"): "Dein Schildstoß trifft Siebelzahn unter dem Kinn. Der Drache taumelt und beugt vor dir das Knie.",
    ("S", "b"): "Von der Säule springst du auf Siebelzahns Rücken. Du packst seine Hörner und zwingst seinen Kopf zu Boden. Er ergibt sich.",
    ("S", "s"): "Dein Schlussakkord hallt von den Gewölben wider. Die Flammen in Siebelzahns Rachen erlöschen. Er verneigt sich.",
    ("U", "m"): "Der letzte Funke deines Stabs verglimmt im selben Augenblick wie die Glut im Rachen des Drachen.",
    ("U", "d"): "Deine Klinge ruht an seiner Kehle, seine Kralle an deiner Brust. Auf Wirths Zeichen tretet ihr gleichzeitig zurück.",
    ("U", "k"): "Siebelzahns Klaue ruht schwer auf deinem Schild. Du kannst sie nicht mehr fortstoßen. Er bringt keinen weiteren Schlag zustande.",
    ("U", "b"): "Du hältst Siebelzahn an den Hörnern. Als Wirth den Stab senkt, lasst ihr euch beide erschöpft auf die Stufen sinken.",
    ("U", "s"): "Deine Stimme bricht. Aus Siebelzahns Rachen dringt nur noch ein heiseres Rasseln. In der Stille hörst du Wirths Stab auf den Stein schlagen.",
    ("N", "m"): "Dein Schutzkreis bricht. Noch bevor die Flammen dich erreichen, stellt Wirth sich schützend vor dich.",
    ("N", "d"): "Der Flügel hebt sich. Im grellen Feuerschein liegt dein Versteck offen. Eine Klaue versperrt dir den Weg zur Kammer.",
    ("N", "k"): "Siebelzahn drückt dich gegen die Wand. Du klopfst dreimal auf deinen Schild. Sofort lässt er dich los.",
    ("N", "b"): "Ein Flügelschlag fegt dich von der Säule. Du versuchst aufzustehen, doch deine Beine geben nach.",
    ("N", "s"): "Siebelzahns Brüllen übertönt dein Lied. Eine Saite nach der anderen reißt. Du senkst die Laute.",
}
ENDE_WIRTH = {
    "S": "Wirth öffnet die Schatzkammer. „Wähle deine Gabe.“",
    "U": "„Unentschieden“, sagt Wirth. Der Schlüssel bleibt an seinem Gürtel.",
    "N": "Wirth hilft dir auf die Beine. „Die Kammer bleibt heute verschlossen.“",
}
PREIS = {
    "p": "Du wählst den Klöppel. Als du ihn gegen deinen Schild schlägst, hallt ein Glockenton durch den Berg. Zwölf Schatten ziehen an dir vorbei, auf dem Weg zurück zur Kapelle.",
    "w": "Du bittest um den Schlüssel zum Wintertal. Als sich das Tor hebt, stupst dich ein weißes Kalb mit feuchter Nase an.",
    "m": "Du nimmst die fehlende Seite. Mit dem Spruch darauf kannst du den Wächterzauber an deinen Stab binden.",
    "d": "Du wählst die schwarze Münze. In ihrem Rand findest du die winzige Kerbe, an der die Gilde ihre eigenen Stücke erkennt. Dein Platz im inneren Kreis ist dir sicher.",
    "k": "Du reichst Wirth den Schild deines Vaters. Er schlägt das Zeichen der Drachenwacht in die blanke Stelle. Diesmal steht dein Name darunter.",
    "b": "Siebelzahn legt dir das Horn in die Hände. Du bläst den Ruf, mit dem dein Clan seine Verbündeten begrüßt. Der Drache antwortet.",
    "s": "Du bittest Siebelzahn um die letzte Strophe. Er singt von denen, die das Tor hielten, bis das letzte Kind der Burg in Sicherheit war. Du lernst jedes Wort.",
}
OFFEN = {
    "p": "Der Klöppel bleibt im Hort. Du wirst den Rittern vor deiner nächsten Reise frische Blumen bringen.",
    "w": "Du hörst das Schnauben der Hirsche hinter dem Tor. Jetzt weißt du wenigstens, dass die Herde lebt.",
    "m": "Du schließt dein Buch. Ohne die letzte Seite kannst du den Zauber noch nicht übertragen.",
    "d": "Ohne die schwarze Münze bleibt dir der innere Kreis der Gilde verschlossen.",
    "k": "Du streichst über die blanke Stelle auf dem Schild. Beim nächsten Mal willst du das Zeichen verdienen.",
    "b": "Hinter der Tür hörst du den Wind durch ein Horn streichen. Den Klang deines Clans erkennst du sofort.",
    "s": "Siebelzahn summt die Melodie der letzten Strophe. Die Worte behält er für sich.",
}
ENDE_EDDA = {
    "A": "Am Markt in Usingen übergibst du Eddas Tochter den Ring. Sie fährt mit dem Daumen über die Gravur. „Den hat Mutter immer getragen.“",
    "B": "Im Archiv versuchst du, den Ring abzustreifen. Er sitzt fest. „Du wolltest ihn behalten“, sagt Edda. „Er dich auch.“",
    "C": "Im Archiv bleibt Edda bei ihrem Buch zurück. Als du dich noch einmal umwendest, hält sie die Hand über den Ring.",
}
ENDE_GOLEM = {
    "A": "Am Tor grüßt Brokk dich mit der Faust am Herzen. Du erwiderst den Gruß.",
    "B": "Am Tor prüft Brockelbock die neuen Angeln. Brokk schiebt beide Flügel mit einem Finger auf.",
    "C": "Am Tor bittet Brokk dich um die Lösung. Du flüsterst sie ihm ins Ohr. Er nickt langsam.",
}
ENDE_GNOM = ("Am Tor hältst du Wort. Du führst den Blasebalg, während Brockelbock die Angeln richtet. "
             "Als der Torflügel lautlos schwingt, zündet er seine Pfeife an und deutet mit dem Stiel auf den Türklopfer. „Wenn du noch mal hier durchwillst, klopf an.“")
ENDE_HORT = "Beim Sortieren der Siegelringe liest du jedes Wappen vor. Siebelzahn nennt dir die Namen dazu. Wirth schreibt sie auf."
ENDE_PAKT = "Du trägst Wirth Siebelzahns Bitte vor. Er löst das Siegel über dem Schacht. Zum ersten Mal seit Jahren fällt Sternenlicht auf den Hort."


def ende(z):
    k = KLASSE[z["klasse"]]
    erg = z.get("ergebnis", "")
    r = "S" if erg.startswith("Sieg") else ("N" if erg.startswith("Niederlage") else "U")
    natur = z.get("natur", {})
    zeilen = [ENDE_ERGEBNIS[r, k], ENDE_WIRTH[r]]
    zeilen.append(PREIS[k] if r == "S" else OFFEN[k])
    if z["wahl"].get("5") == "A":
        zeilen.append(ENDE_HORT)
    elif z["wahl"].get("5") == "B":
        zeilen.append(ENDE_PAKT)
        if z["eig"][3] == 2:
            zeilen.append("Mit der Spitze seiner Klaue zeichnet Siebelzahn den Schwan am Himmel nach.")
    elif "5" in natur:
        zeilen.append(NACHSPIEL[5, natur["5"]])

    if k == "m":
        zeilen.append("Im Archiv sprichst du den Zauber. Als dein Stab zu leuchten beginnt, tritt deine Meisterin durch die Pforte." if r == "S"
                      else "An der Pforte klopfst du das Zeichen für „Ich komme wieder“.")
    ring = z["wahl"].get("3")
    if "gnom" in z["items"]:
        zeilen.append(ENDE_GNOM)
    elif ring in ("B", "C"):
        zeilen.append(ENDE_EDDA[ring])
    tor = z["wahl"].get("1")
    if "1" in natur:
        zeilen.append(NACHSPIEL[1, natur["1"]])
    elif tor == "C" and not z.get("proben", {}).get("1"):
        zeilen.append("Brokk öffnet das Tor. „Beim nächsten Mal stellst du mir ein Rätsel, das ich noch nicht kenne.“")
    elif tor in ENDE_GOLEM and "gnom" not in z["items"]:
        zeilen.append(ENDE_GOLEM[tor])
    zeilen.append(HEIMWEG[z.get("volk", 1)])
    if ring == "A":
        zeilen.append(ENDE_EDDA[ring])
        if z["eig"][3] == 2:
            zeilen.append("Als du von den blühenden Rosen erzählst, schließt sie die Hand um den Ring. „Die haben wir zusammen gepflanzt.“")
    return zeilen


PATZER = {
    1: "Ein Stein löst sich vom Torbogen und trifft dich an der Schulter.",
    2: "Eine Spinne erwischt dich am Arm. Das Gitter bleibt geschlossen.",
    3: "Als du dich über den Bauplan beugst, kippt hinter dir ein Regal um. Eine Ecke trifft dich am Rücken.",
    4: "Die rote Nadel schlägt zu spät aus. Ein Pfeil streift deinen Arm und durchtrennt das Zugseil an der Wand.",
    5: "Ein Goldhaufen gibt unter deinem Fuß nach. Eine Münzlawine rutscht über deinen Knöchel.",
}


def patzer(n, z):
    if n == 4 and z["eig"][1] == 2:
        return "Du duckst dich. Ein Pfeil zischt über dich hinweg und kappt das Zugseil der Winde."
    return PATZER[n]


WENDUNG = {
    (1, 20): ("„Ich trage keine Waffe und halte doch jeden auf, der den Schlüssel nicht hat. Was bin ich?“ Als Brokk schweigt, zeigst du auf das Schlüsselloch. „Das Schloss.“ "
              "Die Runen an seinen Füßen zerspringen. „Tausend Jahre musste ich wachen, bis jemand einen Wächter benennen konnte, der meinen Platz einnimmt.“ "
              "Er schenkt dir sein Siegel, hebt den Riegel und steigt die Stufen zum Wehrgang hinauf."),
    (1, 1): ("„Was folgt mir bei Licht auf Schritt und Tritt?“, fragst du. Dein Schatten reißt sich von deinen Füßen los. "
             "„Ich“, flüstert er und stößt dich gegen den Torpfosten. Brokk öffnet das Tor. "
             "„Dein Schatten hat die Lösung verraten. Ich behalte das Siegel. Hol ihn zurück, ehe die Sonne aufgeht.“"),
    (5, 20): ("Mit einem Schlag trifft Siebelzahns Klaue auf den Stein. Ein Riss läuft quer durch die Platte, knapp an der Rune vorbei. "
              "„Nach dreihundert Jahren“, flüstert der Drache und reibt sich den Arm. "
              "Die Kampfrichter Tschiegnar und Clenkey bestätigen unter Eid, dass der Rekord gefallen ist."),
    (5, 1): ("Siebelzahn schlägt deine Hand auf die Tausch-Rune. Du siehst dich selbst durch seine Augen. "
             "In deiner Brust brennt ein Feuer, das die ganze Halle verschlingen könnte. Aus deinem Mund schreit der Drache deinen Namen. "
             "Du sitzt wieder am Tisch. Wenn du blinzelst, siehst du noch immer durch seine Augen."),
}
NACHSPIEL = {
    (1, 20): "Brokk hebt ein letztes Mal den Riegel und tritt neben dir ins Freie. Hinter euch fällt das Schloss zu. Es hält jetzt Wache.",
    (1, 1): "Am Tor fällt der erste Sonnenstrahl auf deinen Schatten. Du packst ihn im letzten Augenblick am Handgelenk. Er haftet wieder an deinen Fersen. Sein Kopf bleibt zur Burg gewandt.",
    (5, 20): "Clenkey meißelt deinen Namen in die gerissene Platte. Tschiegnar setzt das Siegel der Wache darunter. Siebelzahn legt seine Klaue neben deinen Namen.",
    (5, 1): "Beim Abschied schließt du die Augen. Durch Siebelzahns Augen siehst du dich selbst die Halle verlassen.",
}


# Endkampf: Pro Angriff kündigt Siebelzahn seinen Zug an, und die Figur wählt eine von drei Handlungen.
# A ist immer ein Angriff, B eine Deckung und C eine List, deren Probe auf einer Eigenschaft beruht
# (0 Stärke, 1 Geschicklichkeit, 2 Intelligenz, 3 Charisma). Je Handlung: Name, Tat, Gelingen, Misslingen.
ZUEGE = (
    {"ankuendigung": "Siebelzahn reißt das Maul auf. Zwischen den Zähnen wächst ein orangeroter Glutkern, und die Luft knistert vor Hitze.",
     "liste": 2,
     "optionen": (
         ("Durch die Flammen vorstürmen",
          "Du senkst den Kopf und rennst durch den Feuerschein auf sein Maul zu.",
          "Deine Klinge fährt in seine Lippe, noch bevor die Glut sich löst.",
          "Du bist zu langsam. Der Feuerstrahl streift dich, ehe du zustoßen kannst."),
         ("Hinter die Säule springen",
          "Du wirfst dich hinter den Marmorpfeiler.",
          "Das Feuer fegt links und rechts an dir vorbei. Der Pfeiler glüht, du bleibst fast unversehrt.",
          ""),
         ("Den Feuerstrahl umlenken",
          "Du hältst deine Waffe wie einen Spiegel schräg in den Strahl.",
          "Die Flammen prallen ab und schlagen dem Drachen ins eigene Gesicht.",
          "Das Metall wird glühend heiß, und der Strahl streift dich trotzdem."))},
    {"ankuendigung": "Der Drache stampft vor. Seine rechte Klaue, groß wie ein Pflug, hebt sich über dir.",
     "liste": 1,
     "optionen": (
         ("Der Klaue entgegenstoßen",
          "Du stemmst dich gegen den Hieb und stößt in die Gelenkfalte der Pranke.",
          "Die Klaue zuckt zurück, Schuppen splittern.",
          "Du stößt ins Leere, und die Klaue streift dich."),
         ("Den Hieb abfangen",
          "Du reißt Waffe und Arm hoch.",
          "Die Klaue gleitet am Metall ab, und die Wucht verpufft im Boden.",
          ""),
         ("Unter der Klaue durchrollen",
          "Du rollst dich unter der Pranke hindurch.",
          "Du springst an seiner Flanke auf und stößt zu, bevor er sich dreht.",
          "Im Aufstehen erwischt dich die Klaue an der Schulter."))},
    {"ankuendigung": "Siebelzahn wirbelt herum. Der gezackte Schwanz fegt über den Boden und reißt Fliesen mit sich.",
     "liste": 3,
     "optionen": (
         ("Auf den Schwanz springen",
          "Du springst auf den peitschenden Schwanz und läufst an ihm entlang.",
          "Du stößt zu und springst ab, bevor er dich abschüttelt.",
          "Der Schwanz schleudert dich zur Seite, noch bevor du zustoßen kannst."),
         ("Hinter der Säule verkeilen",
          "Du presst dich in die Nische hinter der Säule.",
          "Der Schwanz schlägt Splitter aus dem Stein und trifft dich nur noch gebremst.",
          ""),
         ("Siebelzahn ansprechen",
          "Du rufst Siebelzahn beim Namen und erinnerst ihn an die alten Versprechen von Usingen.",
          "Der Schwanz stockt mitten im Schlag. Du nutzt den Augenblick für einen Hieb.",
          "Siebelzahn lacht nur, und der Schwanz fegt weiter."))},
    {"ankuendigung": "Der Drache sammelt seine letzte Kraft. Unter seinem Flügel klaffen die Schuppen, als er zum Todesstoß ausholt.",
     "liste": 2,
     "optionen": (
         ("Alles auf einen Hieb setzen",
          "Du legst alles in einen einzigen Hieb gegen die Brust.",
          "Der Hieb sitzt.",
          "Der Hieb prallt an den Schuppen ab."),
         ("Wirths Schutzstab anrufen",
          "Du rufst nach Wirth. Sein Stab flammt auf.",
          "Ein blasser Schild fängt den Stoß ab.",
          ""),
         ("Die Schwachstelle suchen",
          "Du folgst der Narbe unter dem Flügel.",
          "Du findest die einzige ungepanzerte Stelle und stößt zu.",
          "Du verlierst die Narbe aus den Augen, und der Stoß trifft dich."))},
)
