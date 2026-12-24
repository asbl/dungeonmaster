"""Erzählte Erfolge. Die Schlüssel bleiben intern, die Titel passen auf den Heldenbogen."""

# Titel, Auslöser in der Geschichte und Gravur im 24er-Raster.
SIEGEL = {
    "gruss": ("Ein gutes Wort", "Brokk hat dir freiwillig sein Siegel anvertraut.",
              "M3 15V6L12 3L21 6V16L12 20L3 15M3 6L12 12L21 6M8 16L12 14L16 16M12 12V14"),
    "tor": ("Aus den Angeln", "Dein Weg durchs Tor hat die Schmiede auf den Plan gerufen.",
            "M3 20V10A9 9 0 0 1 21 10V20M7 20V10A5 5 0 0 1 17 10V20M12 5L10 11L14 12L11 19M3 11H7M17 11H21"),
    "raetsel": ("Stein zum Grübeln", "Dein Rätsel hat den steinernen Wächter überlistet.",
                "M4 17L2 9L7 3H17L22 9L20 17L15 21H8ZM9 8C9 4 17 5 15 10L12 13V14M12 17V17.5"),
    "brokk": ("Tausend Jahre", "Mit einem einzigen Wort hast du Brokk aus seinem Dienst befreit.",
              "M4 3H20M4 21H20M6 3C6 10 18 14 18 21M18 3C18 10 6 14 6 21M9 7H15M8 19L12 16L16 19"),
    "schatten": ("Einer zu viel", "Dein Schatten hat das Rätsel vor dir gelöst und ist davongelaufen.",
                  "M8 3A4 4 0 1 0 8 11A4 4 0 1 0 8 3M2 19Q3 10 10 13L13 19M14 4Q21 5 18 12Q23 14 22 21L16 19L16 15L13 11"),
    "schwelle": ("Harte Landung", "Brokk kannte die Antwort. Durchs Tor bist du trotzdem gekommen.",
                 "M3 20H21M5 16L9 12L5 8M12 16L16 12L12 8M18 3L20 6M6 3L4 5"),
    "brief": ("Frische Tinte", "Du hast den Brief deiner verschollenen Meisterin gefunden.",
              "M2 8L12 2L22 8V20H2ZM2 8L12 15L22 8M2 20L9 13M22 20L15 13"),
    "kerben": ("Drei Kerben", "Du hast das geheime Zeichen der Gilde erkannt.",
               "M3 18L9 3L6 18ZM9 20L15 5L12 20ZM15 21L21 6L18 21Z"),
    "akte": ("Der zweite Eintrag", "Du hast im Wachbuch die Spur zum Befehl für deinen Vater entdeckt.",
             "M12 6Q7 2 2 4V18Q7 16 12 20Q17 16 22 18V4Q17 2 12 6V20M5 8L9 9M15 9L19 8M15 13L19 12"),
    "pass": ("Spur im Schnee", "Du hast die Stellungen der Pechwerfer auf der Karte entdeckt.",
             "M1 19L10 4L15 12L18 8L23 19ZM6 11L9 12L11 10L14 12M11 19L15 12"),
    "stimme": ("Zweite Stimme", "Unter dem vertrauten Refrain hast du eine andere Melodie gefunden.",
               "M8 17V6L20 3V14M8 9L20 6M8 17A3 2.5 0 1 1 2 17A3 2.5 0 1 1 8 17M20 14A3 2.5 0 1 1 14 14A3 2.5 0 1 1 20 14"),
    "glocke": ("Zwischen zwei Tönen", "Im Läutebuch hast du den Schlüssel zum Bann der zwölf Ritter gefunden.",
               "M4 17Q7 14 7 9A5 5 0 0 1 17 9Q17 14 20 17ZM10 20Q12 23 14 20M12 2V4M3 6L2 10M21 6L22 10"),
    "hirsch": ("Blüte im Winter", "Am Geweih hast du mitten im Winter blühenden Ginster entdeckt.",
               "M2 4L4 10L10 13L12 21L14 13L20 10L22 4M6 3L7 11M18 3L17 11M10 6L10 13H14V6M4 16L9 18M20 16L15 18"),
    "eid": ("Eddas Vertrauen", "Du hast versprochen, den Ring seiner Erbin zu bringen.",
            "M12 2L21 5L19 16L12 22L5 16L3 5ZM8 11L11 14L17 8"),
    "ring": ("Der Preis der Macht", "Du trägst den Ring der Gier. Er zehrt an deinen Lebensjahren.",
             "M6 8L4 5L8 2H16L20 5L17 8L12 11ZM5 5H19M7 9A7 7 0 1 0 17 9M9 11A4 4 0 1 0 15 11"),
    "gnom": ("Freund wider Willen", "Brockelbock mag niemanden. Für dich hat er den Hammer geschultert.",
             "M4 4H20V10H4ZM10 10H14V21H10ZM6 4V10M18 4V10M12 2V4"),
    "edda": ("Geistergeleit", "Edda hat ihr Buch zurückgelassen und begleitet dich.",
             "M4 21V10C4 0 20 0 20 10V21L16 18L12 21L8 18ZM9 9V11M15 9V11M10 15Q12 16 14 15"),
    "winde": ("Sand im Getriebe", "Du hast die Winde blockiert und die Fallen im Gang stillgelegt.",
              "M10 2H14L15 5L18 4L21 7L19 10L22 11V14L19 15L20 18L17 21L14 19L13 22H10L9 19L6 20L3 17L5 14L2 13V10L5 9L4 6L7 3L10 5ZM16 12A4 4 0 1 1 8 12A4 4 0 1 1 16 12"),
    "sims": ("Kein Fehltritt", "Du hast den Sprung auf den schmalen Sims gewagt.",
             "M2 19H15V22M11 14Q13 5 22 4Q20 14 11 14L6 17M12 13L19 7M15 11V7"),
    "kriechen": ("Eine Handbreit", "Du bist unter den letzten Stolperdrähten hindurchgekrochen.",
                  "M2 4H22M2 8H22M5 4V8M19 4V8M3 19L8 14L14 16L18 20M9 15L7 20H3M20 13A2 2 0 1 1 16 13A2 2 0 1 1 20 13"),
    "seil": ("Gut verknotet", "Du hast ein Seil erbeutet, das sogar Siebelzahn halten kann.",
             "M12 12C-1 0 -2 23 12 12S25 24 12 12M3 4Q12 5 12 12T21 20M3 7L7 4M17 20L21 17"),
    "luecke": ("Unter den Schuppen", "Zwischen all den Siegelringen hast du eine Lücke im Panzer entdeckt.",
               "M2 12Q12 -1 22 12Q12 25 2 12ZM16 12A4 4 0 1 1 8 12A4 4 0 1 1 16 12M12 9V15"),
    "pakt": ("Sternenpakt", "Du hast Siebelzahn versprochen, dich für den offenen Himmel einzusetzen.",
             "M12 1L14 9L22 12L14 14L12 22L10 14L2 12L10 9ZM18 3V7M16 5H20M4 17V21M2 19H6"),
    "rekord": ("Dreihundert Jahre", "Siebelzahns Klaue hat die Platte berührt. Tschiegnar und Clenkey sind Zeugen.",
               "M6 3H18Q18 14 12 15Q6 14 6 3ZM6 5H2Q2 11 8 11M18 5H22Q22 11 16 11M12 15V20M7 21H17"),
    "rune": ("Drachenblick", "Seit der Berührung mit der Tausch-Rune siehst du durch Siebelzahns Augen.",
             "M3 8H20L15 3M21 16H4L9 21M5 5L2 8L5 11M19 13L22 16L19 19"),
    "kraft": ("Eine Fingerbreite", "Du hast das Armdrücken gewonnen. Der alte Rekord hält noch.",
              "M4 13V7Q5 4 8 6V4Q10 1 12 4Q15 2 16 5Q20 3 20 7V14L17 21H7ZM8 6V10M12 4V9M16 5V10M4 11H13L11 15H8"),
    "mut": ("Auf Augenhöhe", "Du hast den Drachen zum Armdrücken gefordert und die Hand heil zurückbekommen.",
            "M3 18L6 6L12 13L18 6L21 18ZM4 21H20M12 9V3M9 6H15"),
    "brunnen": ("Der durstige Drache", "Du hast herausgefunden, wohin das Wasser vom Schlossplatz fließt.",
                "M12 2C10 6 5 11 5 15A7 7 0 0 0 19 15C19 11 14 6 12 2ZM8 15Q8 18 11 19"),
    "sippe": ("Zwei Hämmer", "Am Treppenfuß hast du ein neues Zeichen deiner Sippe entdeckt.",
              "M3 6L8 2L12 6L7 11ZM21 6L16 2L12 6L17 11ZM9 9L19 21M15 9L5 21"),
    "eiche": ("Hundert Winter", "Du hast den Wind in der Krone der alten Eiche wieder gespürt.",
              "M12 21V10M12 16L6 10M12 13L17 8M8 17C0 18 1 10 5 9Q3 5 9 5Q12 -1 16 5Q22 5 19 10C25 14 20 19 16 17M8 22L12 20L16 22"),
    "sieg": ("Tschiegnars Glück", "Siebelzahn hat sich geschlagen gegeben. Diesmal lag Tschiegnar richtig.",
             "M3 5L19 2L22 18L6 21ZM8 9L8 9.5M13 12L13 12.5M17 15L17 15.5M16 7L16 7.5M9 17L9 17.5"),
    "remis": ("Ebenbürtig", "Nach vier Runden steht ihr beide noch.",
              "M12 2V21M5 5H19M8 21H16M5 5L1 14H9ZM19 5L15 14H23ZM1 14Q5 19 9 14M15 14Q19 19 23 14"),
    "rueckkehr": ("Noch eine Rechnung", "Siebelzahn behält den Hort. Du kennst jetzt den Rückweg.",
                  "M6 8H15A6 6 0 0 1 15 20H10M10 3L5 8L10 13M3 18L6 21"),
    "trank": ("Letzter Schluck", "Der Heiltrank hat dich im Kampf wieder auf die Beine gebracht.",
              "M9 3H15V9Q25 16 16 21H8Q-1 16 9 9ZM7 3H17M6 14H18M12 11V17"),
    "makellos": ("Wie am Schnürchen", "Jede Handlung im Endkampf ist dir gelungen.",
                  "M12 2L15 8L22 9L17 14L18 21L12 18L6 21L7 14L2 9L9 8ZM9 12L11 14L15 10"),
}


# Persönliche Erfolge: Heldenbogen, Klasse, Fackeln, Rätsel, Ausrüstung, Würfel und Entscheidungen.
SIEGEL.update({
    "fels": ("Fels in der Brandung", "Stärke +2: Wo du stehst, kommt so schnell keiner vorbei.",
             "M2 20L9 7L13 13L16 9L22 20ZM2 22H22M7 15L9 17"),
    "katze": ("Samtpfoten", "Geschicklichkeit +2: Nicht einmal Brokk hört dich kommen.",
              "M12 12C8 12 6 16 7 19Q12 21 17 19C18 16 16 12 12 12ZM5 10A1.6 2 0 1 0 5.01 10M9 6A1.6 2.2 0 1 0 9.01 6M15 6A1.6 2.2 0 1 0 15.01 6M19 10A1.6 2 0 1 0 19.01 10"),
    "kopf": ("Heller Kopf", "Intelligenz +2: Du siehst die Lösung, bevor die Frage fertig ist.",
             "M9 18H15M10 21H14M12 2A6 6 0 0 0 8 12Q9 14 9 16H15Q15 14 16 12A6 6 0 0 0 12 2ZM12 6V10"),
    "zunge": ("Silberzunge", "Charisma +2: Selbst Steine hören dir gern zu.",
              "M3 4H21V16H12L7 21V16H3ZM12 6L13.2 9H16L13.8 10.8L14.6 14L12 12L9.4 14L10.2 10.8L8 9H10.8Z"),
    "zittern": ("Zittrige Hände", "Stärke −2: Die Fackel hast du lieber zweimal festgehalten.",
                "M3 9V15M6 7V17M18 7V17M21 9V15M6 12H18M11 8L13 12L11 16"),
    "banane": ("Zwei linke Füße", "Geschicklichkeit −2: Du hast jede lose Fliese gefunden.",
               "M3 16Q12 22 21 16Q16 10 12 3Q8 10 3 16ZM12 3V9M6 18L4 21M18 18L20 21"),
    "nebel": ("Nebel im Kopf", "Intelligenz −2: Manches hast du erst im zweiten Anlauf begriffen.",
              "M6 18A4 4 0 0 1 6 10Q7 4 13 5Q18 5 18 10A4 4 0 0 1 18 18ZM8 21H16"),
    "stille": ("Peinliche Stille", "Charisma −2: Du hast genau das Falsche gesagt, und alle haben es gehört.",
               "M3 4H21V16H12L7 21V16H3ZM8 10H8.1M12 10H12.1M16 10H16.1"),
    "magister": ("Schüler überholt Meister", "Als Magier mit scharfem Verstand hat dich selbst Wirth belehrt.",
                 "M4 19L12 3L20 19ZM2 19H22M12 9L12.8 11H15L13.3 12.3L14 14.5L12 13.2L10 14.5L10.7 12.3L9 11H11.2Z"),
    "dolch": ("Schatten ohne Spur", "Als Dieb mit flinken Fingern hast du dich unsichtbar gemacht.",
              "M12 2L15 14H9ZM6 14H18M12 14V21M10 21H14"),
    "bollwerk": ("Lebendes Bollwerk", "Als Krieger mit eisernem Arm hat dich nichts aus der Ruhe gebracht.",
                 "M12 2L21 5V12Q21 19 12 22Q3 19 3 12V5ZM12 6V18M7 11H17"),
    "sturmbock": ("Sturmbock", "Als Barbar mit rohen Kräften hast du Türen als Vorschlag verstanden.",
                  "M5 11Q5 5 12 5Q19 5 19 11V15H5ZM5 11Q2 8 2 4M19 11Q22 8 22 4M8 15V19M16 15V19M10 10H14"),
    "buehne": ("Ruf der Bühne", "Als Barde mit Schmelz hat selbst das Echo mitgesungen.",
               "M10 14A5 5 0 1 0 6 18L12 12M12 12L20 4M18 3L21 6M7 15L9 17"),
    "tinte": ("Tintenfleck", "Als Magier ohne Gedächtnis für Formeln hast du vieles mit Tinte erledigt.",
              "M7 9H17L19 20H5ZM9 9V6H15V9M14 4L19 2M10 14H14"),
    "klirren": ("Klirrende Stiefel", "Als Dieb mit lauten Schritten hast du jedem früh Bescheid gegeben.",
                "M6 4H12V12L20 15V20H5ZM3 8L1 7M3 11L1 12"),
    "pappe": ("Schild aus Pappe", "Als Krieger ohne Muskeln hast du es mit Überzeugung getragen.",
              "M12 2V22M12 2L21 5V12Q21 19 12 22Q3 19 3 12V5ZM5 7L9 9L5 11M19 14L15 16L19 18"),
    "riese": ("Sanfter Riese", "Als Barbar mit weichen Armen hast du erst gefragt und dann gehauen.",
              "M12 12V22M7 22H17M12 9A3 3 0 1 1 12.01 9M12 4V6M12 12L9 14M12 15L15 13"),
    "misston": ("Der falsche Ton", "Als Barde ohne Wirkung hast du es trotzdem versucht.",
                "M9 17V5L19 3V15M9 17A3 2.5 0 1 1 3 17A3 2.5 0 1 1 9 17M19 15A3 2.5 0 1 1 13 15A3 2.5 0 1 1 19 15M3 3L22 22"),
    "licht": ("Licht im Dunkel", "Als Paladin mit starkem Arm hat dein Schwur selbst Stein erweicht.",
              "M12 6V20M6 11H18M12 3A3 3 0 1 0 12.01 3"),
    "heiligenschein": ("Geborgter Heiligenschein", "Als Paladin ohne Kraft hast du den Schwur lauter gesprochen, als du konntest.",
                       "M5 10A5 2 -15 1 0 15 6M9 22V14M6 17H12"),
    "falke": ("Auge des Falken", "Als Waldläufer mit sicherem Tritt hast du jede Spur gelesen.",
              "M5 3Q15 12 5 21M5 3V21M5 12H21M17 9L21 12L17 15"),
    "verirrt": ("Verirrt im Keller", "Als Waldläufer ohne Gespür hast du den Kompass zweimal gedreht.",
                "M12 3A9 9 0 1 0 12.01 3M12 7L10 14L14 17M12 12V12.5"),
    "funke": ("Erster Funke", "Die erste Fackel hat gebrannt, wie sie sollte.",
              "M12 2C14 7 19 10 19 15A7 7 0 0 1 5 15C5 11 9 9 12 2ZM12 12C13 14 14 15 14 17A2 2 0 0 1 10 17C10 15 11 14 12 12Z"),
    "hell": ("Hell erleuchtet", "An allen vier Stationen hat die Zahl der Fackeln gestimmt.",
             "M12 7A5 5 0 1 0 12.01 7M12 1V3M12 21V23M1 12H3M21 12H23M4 4L5.5 5.5M18.5 18.5L20 20M4 20L5.5 18.5M18.5 5.5L20 4"),
    "lehrgeld": ("Lehrgeld", "Drei Fackeln zu viel oder zu wenig. Brokk hat nachgezählt.",
                 "M12 3A9 9 0 1 0 12.01 3M8 8L16 16M16 8L8 16"),
    "weise": ("Kluger Kopf", "Du hast im Endkampf mindestens zweimal eine List gewagt, und jede gelang.",
              "M3 5Q8 3 12 6Q16 3 21 5V19Q16 17 12 20Q8 17 3 19ZM12 6V20M17 8L17.5 9.5L19 10L17.5 10.5L17 12L16.5 10.5L15 10L16.5 9.5Z"),
    "geraten": ("Kopf durch die Wand", "Im Endkampf hast du in jeder Runde angegriffen.",
                "M4 4H20V20H4ZM8 8H8.1M16 8H16.1M12 12H12.1M8 16H8.1M16 16H16.1"),
    "heil": ("Unversehrt", "Du bist ohne einen Kratzer bis zum Endkampf gekommen.",
             "M12 21C3 14 2 8 6 5Q10 3 12 7Q14 3 18 5C22 8 21 14 12 21Z"),
    "zaeh": ("Zäher als Leder", "Du hast mit nur drei Trefferpunkten gesiegt.",
             "M12 21C3 14 2 8 6 5Q10 3 12 7Q14 3 18 5C22 8 21 14 12 21ZM12 7L10 11L13 13L11 17"),
    "ruest": ("Volle Rüstkammer", "Schwert, Heiltrank, Schild und Seil: Du hast an allen Stationen etwas mitgenommen.",
              "M4 3L16 15M20 3L8 15M5 17L8 14M19 17L16 14M12 17V22M8 22H16"),
    "notfall": ("Für den Notfall", "Du hast den Heiltrank bis zum Schluss aufgehoben.",
                "M9 3H15V8L19 20H5L9 8ZM8 13H16M10 17H14"),
    "zweite": ("Zweite Chance", "Das Siegel von Usingen hat einen verfehlten Angriff wiederholt.",
               "M4 12A8 8 0 0 1 18 6M18 2V7H13M20 12A8 8 0 0 1 6 18M6 22V17H11"),
    "schutz": ("Eddas Schutz", "Der Segen hat den ersten Treffer des Drachen abgefangen.",
               "M12 3L20 7V13Q20 19 12 22Q4 19 4 13V7ZM9 10Q12 8 15 10M9 14Q12 12 15 14"),
    "schluessel": ("Schatzkammerschlüssel", "Dein Schlösserwurf hat die Tür zum Hort geöffnet.",
                   "M8 10A4 4 0 1 0 8 2A4 4 0 0 0 8 10M10.5 8L21 18M17 15L19 13M20 18L22 16"),
    "gluecksklee": ("Hufeisenglück", "Beide Würfelproben haben geklappt.",
                    "M5 21V10A7 7 0 0 1 19 10V21H15V10A3 3 0 0 0 9 10V21ZM5 15H9M15 15H19"),
    "pech": ("Pechvogel", "Beide Würfelproben sind danebengegangen.",
             "M6 14A4 4 0 0 1 6 6Q7 2 12 3Q17 3 18 8A3.5 3.5 0 0 1 18 14ZM12 14L10 18H14L12 22"),
    "manieren": ("Gute Manieren", "Dreimal hast du freundlich gefragt, und dreimal hat es gewirkt.",
                 "M6 17V6H18V17M3 17H21M6 13H18"),
    "wand": ("Mit dem Kopf durch die Wand", "Aufstemmen, Ring und Verhandeln: Du hast den harten Weg gewählt.",
             "M3 5H21V19H3ZM3 12H21M9 5V12M15 12V19M12 4L11 9L14 13L12 20"),
    "ratsel3": ("Rätselhaft bis zum Schluss", "Dreimal hast du lieber gerätselt, als zu fragen.",
                "M8 9Q8 5 12 5Q16 5 16 8Q16 11 12 12V14M12 18V18.5M3 3L5 5M21 3L19 5"),
    "alles": ("Alles ausprobiert", "Du hast einmal gebeten, einmal gerätselt und einmal gefordert.",
              "M12 22V12M12 12L5 4M12 12V3M12 12L19 4M3 4L7 3L6 7M21 4L17 3L18 7"),
})


# Meilensteine, Tempo, Fehlerquote, Kampf, Würfel, Klassensiege und Vergleiche mit den anderen.
SIEGEL.update({
    "neu": ("Willkommen im Dungeon", "Der Dungeon hat dich registriert. Er ist noch unentschlossen, ob er sich freut.",
            "M5 21V3H17V21M3 21H21M14 12H14.1M5 3L10 5V19L5 21"),
    "schreibstube": ("Hinter dem Tor", "Brokk bleibt zurück. Vor dir liegt die Schreibstube mit ihren Federn und Tintenflecken.",
                     "M3 21V6H12V21M1 21H23M16 9L21 12L16 15M5 13H5.1"),
    "regal": ("Zwischen den Regalen", "Staub, Tinte und ein Gespenst: Das Archiv hat dich eingelassen.",
              "M3 3H21V21H3ZM3 9H21M3 15H21M7 3V9M12 3V9M16 9V15M8 15V21M17 15V21"),
    "tiefer": ("Weit weg vom Ausgang", "Du hast die Fallenkammer erreicht. Der Weg zurück ist inzwischen eine Legende.",
               "M2 4H8V9H13V14H18V19H22M5 22H21"),
    "vorhort": ("Es riecht nach Rauch", "Du stehst vor dem Hort. Das Gold funkelt. Irgendetwas atmet.",
                "M3 21H21M4 21Q12 7 20 21M12 2L13 4.5L15.5 5.5L13 6.5L12 9L11 6.5L8.5 5.5L11 4.5Z"),
    "wartet": ("Der Drache wartet", "Siebelzahn hat dich gehört. Nein, gerochen.",
               "M2 12Q12 2 22 12Q12 22 2 12ZM12 7Q9.5 12 12 17Q14.5 12 12 7"),
    "eilig": ("Im Eiltempo", "Der Dungeon war noch nicht warm, da warst du schon durch.",
              "M12 6A8 8 0 1 0 12.01 6M12 10V15L15 17M9 2H15M12 2V6M19 7L21 5"),
    "gemaechlich": ("Gut Ding will Weile", "Du hast dir Zeit genommen. Der Dungeon hat gewartet und dabei Moos angesetzt.",
                    "M3 20H19Q22 20 22 17L21 14M21 14L22 10M21 14L18 11M13 20A6 6 0 1 1 13 8A6 6 0 0 1 19 14M12 17A3 3 0 1 1 15 14"),
    "blitz": ("Vorgearbeitet", "Die nächste Antwort lag schon bereit, bevor der Dungeon fragen konnte.",
              "M13 2L5 14H11L10 22L19 9H13Z"),
    "spinnweben": ("Spinnweben am Ellbogen", "An einer Station hast du so lange gegrübelt, dass eine Spinne bei dir eingezogen ist.",
                   "M12 2V22M2 12H22M5 5L19 19M19 5L5 19M12 6L18 12L12 18L6 12Z"),
    "erster_hort": ("Zuerst am Hort", "Niemand war vor dir hier. Siebelzahn hat noch nicht einmal aufgeräumt.",
                    "M6 22V3M6 4H20L16 8.5L20 13H6"),
    "erster_ziel": ("Zuerst im Ziel", "Niemand war schneller. Wirth hat die Sanduhr noch gar nicht richtig gedreht.",
                    "M3 18L2 7L8 12L12 4L16 12L22 7L21 18ZM3 21H21"),
    "letzter_ziel": ("Die letzte Fackel", "Alle anderen sind schon draußen. Du hast das Licht brennen lassen und zu Ende gebracht, was du angefangen hast.",
                     "M12 2C13.5 5 15 6 15 8A3 3 0 0 1 9 8C9 6 11 5 12 2ZM8 12H16V21H8ZM6 21H18"),
    "sauber": ("Saubere Handschrift", "Kein Tippfehler, keine falsche TAN. Wirth ist beeindruckt und ein bisschen misstrauisch.",
               "M20 4Q10 4 6 14L4 21L11 18Q19 14 20 4ZM8 18L14 10M4 21L7 18"),
    "tippfehler": ("Wie bitte?", "Der Dungeon hat dreimal nachgefragt, was du meinst. Du hast es ihm geduldig erklärt.",
                   "M3 7H21V17H3ZM6 10H6.1M10 10H10.1M14 10H14.1M18 10H18.1M7 14H17"),
    "tan_dreher": ("Zahlendreher", "Die TAN sah der anderen zum Verwechseln ähnlich. Mehr als einmal. Der Dungeon lacht nicht. Fast nicht.",
                   "M12 3A9 9 0 1 0 12.01 3M12 12L16 8M12 5V6M12 18V19M5 12H6M18 12H19"),
    "unbesiegt": ("Nicht einmal gestreift", "Du hast Siebelzahn besiegt, ohne einen Trefferpunkt zu verlieren. Er nimmt das persönlich.",
                  "M12 2L21 5V12Q21 19 12 22Q3 19 3 12V5ZM12 7L13.5 10.5L17 11L14.5 13.5L15 17L12 15.5L9 17L9.5 13.5L7 11L10.5 10.5Z"),
    "haaresbreite": ("Haaresbreite", "Du hast mit genau einem Trefferpunkt gesiegt. Mehr hast du nicht gebraucht.",
                     "M2 17H22M12 4A2 2 0 1 0 12.01 4M12 7V13M8 9H16M10 21L12 13L14 21"),
    "kurz": ("Kurzer Prozess", "Schon in der dritten Runde war Siebelzahn erledigt.",
             "M4 20L8 16M7 13L11 17M9 15L21 3V8L12 17"),
    "sparflamme": ("Auf Sparflamme", "Mit höchstens einem Gegenstand in den Endkampf und trotzdem durchgehalten.",
                   "M12 10C13 13 15 14 15 17A3 3 0 0 1 9 17C9 14 11 13 12 10ZM6 22H18"),
    "falle4": ("Stammgast", "Alle vier Fallen haben dich persönlich begrüßt. Ihr seid jetzt fast befreundet.",
               "M3 16Q12 22 21 16M3 16L6 10L9 16L12 10L15 16L18 10L21 16"),
    "ringsieg": ("Teurer Sieg", "Der Ring der Gier hat dich Lebenskraft gekostet. Siebelzahn hat er mehr gekostet.",
                 "M12 21A6 6 0 1 0 12 9A6 6 0 0 0 12 21M9 6L12 2L15 6L12 9Z"),
    "schneide": ("Auf Messers Schneide", "Mit einem einzigen Trefferpunkt hast du die Fallen überstanden. Der Dungeon hat den Atem angehalten.",
                 "M12 3V21M6 21H18M4 8L12 6L20 10M4 8L2 14H8ZM20 10L16 16H22Z"),
    "acht": ("Meisterstück", "Jede Handlung gelang, und Siebelzahn liegt am Boden. Wirth prüft sicherheitshalber noch einmal nach.",
             "M12 12C9 7 3 7 3 12S9 17 12 12S15 7 21 12S15 17 12 12Z"),
    "gaehnen": ("Der Drache gähnt", "Keine einzige Handlung im Endkampf gelang. Siebelzahn hat höflich weggeschaut.",
                "M12 3A9 9 0 1 0 12.01 3M8 9H8.1M16 9H16.1M12 13A3 3.5 0 1 0 12.01 13"),
    "stumm": ("Hinter der Säule", "Du hast dich im Endkampf in jeder Runde gedeckt. Der Drache ist ein wenig beleidigt.",
              "M2 12Q7 7 12 9Q17 7 22 12Q17 17 12 17Q7 17 2 12ZM2 12Q12 14 22 12"),
    "himmel": ("Himmel und Hölle", "Eine Eins und eine Zwanzig im selben Dungeon. Der Würfel kennt keine Mitte.",
               "M12 2L21 7V17L12 22L3 17V7ZM12 2L8 14H16ZM3 7L8 14M21 7L16 14M3 17L8 14M21 17L16 14M8 14L12 22M16 14L12 22"),
    "zwanzig2": ("Zweimal die Zwanzig", "Zwei natürliche Zwanzigen. Tschiegnar hat sofort Wetten angenommen.",
                 "M7 4L8.5 8L12.5 8.5L9.5 11.5L10.2 15.5L7 13.5L3.8 15.5L4.5 11.5L1.5 8.5L5.5 8ZM17 9L18.5 13L22.5 13.5L19.5 16.5L20.2 20.5L17 18.5L13.8 20.5L14.5 16.5L11.5 13.5L15.5 13Z"),
    "schlangen": ("Schlangenaugen", "Zweimal die Eins. Selbst Tschiegnar wollte nicht mehr wetten.",
                  "M3 3H21V21H3ZM8 8H8.1M16 16H16.1"),
    "sieg1": ("Letzte Fußnote", "Siebelzahn fiel durch Formel, Zitat und Fußnote. Wirth nickt anerkennend.",
              "M4 4H19V20H6A2 2 0 0 1 4 18ZM8 8H15M8 12H13M17 2L18 4L20 5L18 6L17 8L16 6L14 5L16 4Z"),
    "sieg2": ("Langfinger", "Nach dem Kampf fehlt Siebelzahn genau ein Goldstück. Er weiß nicht, welches.",
              "M8 9L7 4L12 6L17 4L16 9M8 9Q3 14 6 20H18Q21 14 16 9ZM12 12V17M10 14H14"),
    "sieg3": ("Mauer aus Stahl", "Siebelzahn ist an dir abgeprallt. Beim vierten Mal hat er aufgehört zu zählen.",
              "M4 14A8 8 0 0 1 20 14V19H4ZM12 6V19M4 14H20M8 17H8.1M16 17H16.1"),
    "sieg4": ("Schlachtruf", "Dein Gebrüll hallt noch durch den Hort. Das Gold vibriert immer noch.",
              "M4 21L16 7M12 4Q20 1 22 8Q17 8 14 10M8 17L10 19"),
    "sieg5": ("Zugabe!", "Der Drache applaudiert mit den Flügeln und verlangt noch ein Lied.",
              "M3 3H21M3 3Q8 10 8 21H3ZM21 3Q16 10 16 21H21ZM10 21H14"),
    "sieg6": ("Sonnenaufgang", "Mit dem ersten Licht fiel Siebelzahn. Du hast dem Dungeon einen Morgen geschenkt.",
              "M2 18H22M6 18A6 6 0 0 1 18 18M12 5V8M4 10L6 12M20 10L18 12M3 21H21"),
    "sieg7": ("Fährtenleser", "Du hast Siebelzahns Spur lange gelesen, bevor er dich hörte.",
              "M12 2L6 10H9L5 16H10V22H14V16H19L15 10H18Z"),
    "kleingedrucktes": ("Kleingedrucktes", "Siebelzahn hat den Vertrag unterschrieben, ohne den letzten Absatz zu lesen.",
                        "M7 3H18V18A3 3 0 0 0 21 21H8A3 3 0 0 1 5 18V8H7ZM10 8H15M10 12H15M10 16H13"),
    "schwer": ("Schwerer als gedacht", "Das Rostige Schwert wiegt mehr, als deine Arme erwartet haben. Du hast es trotzdem getragen.",
               "M4 8H20Q20 12 14 12V15H17V18H7V15H10V12Q4 12 4 8ZM2 8H6M5 18V21H19V18"),
})


# Auch Misserfolge werden belohnt.
SIEGEL.update({
    "fall1": ("Willkommen in der Falle", "Die erste Falle hat zugeschnappt. Sie hat sich sehr gefreut.",
              "M3 8H21M3 8L8 12H16L21 8M8 12L6 21M16 12L18 21"),
    "torprobe": ("Stein bleibt Stein", "Der Wächter am Tor hat dein Rätsel mit einem steinernen Lächeln abgewiesen.",
                 "M4 20L6 9L12 4L18 9L20 20ZM8 13H11M13 16H16"),
    "verhoben": ("Verhoben", "Siebelzahn hat sich auf das Armdrücken gefreut. Er ist nicht einmal warm geworden.",
                 "M2 10V14M5 8V16M5 12H19M19 8V16M22 10V14M8 20H16"),
    "leer": ("Leere Taschen", "Du hast in allen Fallen nichts mitgenommen. Wenigstens ist es leicht zu tragen.",
             "M7 9Q12 5 17 9L21 20H3ZM8 9L7 4H17L16 9M10 13L14 17M14 13L10 17"),
    "pflaster": ("Mehr Pflaster als Rüstung", "Vor dem Drachen bist du schon halb verarztet. Edda hat Verbandszeug angeboten.",
                 "M5 15L15 5Q18 2 20 4Q22 6 19 9L9 19Q6 22 4 20Q2 18 5 15ZM9 11L13 15"),
    "konsequent": ("Alles im Repertoire", "Angriff, Deckung und List: Im Endkampf hast du alles gezeigt.",
                   "M3 12H17M13 8L17 12L13 16M20 9L23 15M23 9L20 15"),
    "wirth": ("Vom Meister gerettet", "Wirths Schutzstab hat dich bei einem einzigen Trefferpunkt gehalten.",
              "M12 3V21M8 3H16M4 10Q12 20 20 10"),
    "gefallen": ("Tapfer gefallen", "Siebelzahn hat diesmal gewonnen. Das ist keine Schande, nur der Anfang einer Geschichte.",
                 "M6 21V9A6 6 0 0 1 18 9V21ZM12 8V15M9 11H15M3 21H21"),
    "pechspiel": ("Fast alles gelungen", "Drei oder vier Handlungen im Endkampf gelangen, und trotzdem verloren. Der Würfel war gegen dich.",
                  "M4 4H20V20H4ZM7 9L9 11L13 7M7 15L9 17L13 13M16 10H18M16 16H18"),
    "glueck": ("Glück im Unglück", "Kaum eine Handlung im Endkampf gelang, und Siebelzahn liegt trotzdem am Boden.",
               "M12 8A3 3 0 1 0 12.01 8M8 12A3 3 0 1 0 8.01 12M16 12A3 3 0 1 0 16.01 12M12 16A3 3 0 1 0 12.01 16M12 18V23"),
    "trank_umsonst": ("Trank mit Nachgeschmack", "Der Heiltrank hat dich aufgerichtet, aber nicht gerettet.",
                      "M9 3H15V9L20 20H4L9 9ZM8 14H16M12 11L11 15L13 17"),
})

# Seltenheit wie im Dungeon-Handbuch: gewöhnlich, selten, episch, legendär.
SELTEN = {"schatten", "brokk", "rekord", "rune", "mut", "kraft", "makellos", "zaeh", "alles", "gemaechlich",
          "sauber", "kurz", "ringsieg", "gaehnen", "kleingedrucktes", "himmel", "schneide", "falle4", "gluecksklee", "pech",
          "konsequent", "wirth", "glueck", "pechspiel", "leer"}
EPISCH = {"eilig", "erster_hort", "letzter_ziel", "haaresbreite", "schlangen", "luecke", "schutz"}
LEGENDAER = {"erster_ziel", "unbesiegt", "acht", "zwanzig2"}
STUFEN = ("gewöhnlich", "selten", "episch", "legendär")
BELOHNUNG = {
    0: ("eine Holzkiste, leer, aber stolz", "ein anerkennendes Nicken von Brokk", "ein Stück Kreide", "drei Kupfermünzen, leicht angekaut",
        "ein Keks, nicht von Wirth", "ein Händedruck von einem Gespenst"),
    1: ("eine Silberkiste mit Staub", "ein Wanderstab mit Wackelkontakt", "ein Lob in Wirths Handschrift (unleserlich)",
        "eine Karte mit einem Kreuz an der falschen Stelle"),
    2: ("eine Goldkiste, die sich nicht öffnen lässt", "eine Urkunde, die niemand lesen wird", "Siebelzahns Respekt (schwer verderblich)"),
    3: ("eine Kiste, die dich selbst bewundert", "ein Ehrenplatz an Tschiegnars Wand der Ruhmreichen", "ein Lied, das Clenkey für dich schreibt"),
}


def stufe(key):
    """0 gewöhnlich, 1 selten, 2 episch, 3 legendär."""
    return 3 if key in LEGENDAER else 2 if key in EPISCH else 1 if key in SELTEN else 0


def belohnung(key):
    """Scherzhafte Belohnung, für jeden Erfolg fest gewählt."""
    texte = BELOHNUNG[stufe(key)]
    return texte[sum(map(ord, key)) % len(texte)]


EILTEMPO = 40 * 60      # Gesamtdauer in Sekunden bis zum Sieg oder Ende
BEDACHT = 70 * 60
VORGEARBEITET = 90      # Sekunden zwischen zwei Stationen
SPINNWEBEN = 15 * 60


def abgeleitet(z):
    """Erfolge aus dem Spielstand ableiten, auch nach einem Neustart ohne Doppelvergabe."""
    wahl, natur, proben = (z.get(k, {}) for k in ("wahl", "natur", "proben"))
    fund = persoenliche(z) + weitere(z)
    if "1" in wahl:
        tor = {"A": "gruss", "B": "tor", "C": "raetsel" if proben.get("1") else "schwelle"}
        fund.append({1: "schatten", 20: "brokk"}.get(natur.get("1"), tor[wahl["1"]]))
    if z["station"] >= 3:
        fund.append(("brief", "kerben", "akte", "pass", "stimme", "glocke", "hirsch")[z["klasse"] - 1])
    if "3" in wahl:
        fund.append({"A": "eid", "B": "ring", "C": "gnom" if "gnom" in z["items"] else "edda"}[wahl["3"]])
    if z["station"] >= 5:
        fund.append("winde" if "4" in z.get("gefallen", {}) else {2: "sims", -2: "kriechen"}.get(z["eig"][1], "seil"))
    if "5" in wahl:
        hort = {"A": "luecke", "B": "pakt", "C": "kraft" if proben.get("5") else "mut"}
        fund.append({1: "rune", 20: "rekord"}.get(natur.get("5"), hort[wahl["5"]]))
    if "heiltrank" in z.get("verbraucht", []):
        fund.append("trank")
    if z["fertig"]:
        fund.append({1: "brunnen", 2: "sippe", 3: "eiche"}[z["volk"]])
        fund.append({"S": "sieg", "U": "remis", "N": "rueckkehr"}[z["ergebnis"][0]])
        zuege = z.get("zuege", [])
        if len(zuege) >= 3 and all(ok for _, ok in zuege):
            fund.append("makellos")
    return fund


SCHLUESSEL = {1: 2, 2: 1, 3: 0, 4: 0, 5: 3, 6: 0, 7: 1}  # Hauptwert der Klasse: Int, Ges, Stä, Stä, Cha, Stä, Ges
STARK = ("fels", "katze", "kopf", "zunge")
SCHWACH = ("zittern", "banane", "nebel", "stille")
PASST = {1: "magister", 2: "dolch", 3: "bollwerk", 4: "sturmbock", 5: "buehne", 6: "licht", 7: "falke"}
PASST_NICHT = {1: "tinte", 2: "klirren", 3: "pappe", 4: "riese", 5: "misston", 6: "heiligenschein", 7: "verirrt"}


def persoenliche(z):
    """Erfolge, die Heldenbogen, Fackeln, Rätsel, Ausrüstung, Würfel und Entscheidungen betreffen."""
    fund = []
    if not z["start"]:
        return fund
    eig, klasse = z["eig"], z["klasse"]
    wert = eig[SCHLUESSEL[klasse]]
    fund.append(PASST[klasse] if wert == 2 else STARK[eig.index(2)])
    fund.append(PASST_NICHT[klasse] if wert == -2 else SCHWACH[eig.index(-2)])
    gefallen = {k: v for k, v in z.get("gefallen", {}).items() if k in "1234"}
    if z["station"] >= 2 and "1" not in gefallen:
        fund.append("funke")
    if z["station"] >= 5 and not gefallen:
        fund.append("hell")
    if sum(gefallen.values()) >= 3:
        fund.append("lehrgeld")
    zuege = z.get("zuege", [])
    listen = [ok for stil, ok in zuege if stil == 2]
    if z["fertig"] and len(listen) >= 2 and all(listen):
        fund.append("weise")
    if z["fertig"] and len(zuege) >= 3 and all(stil == 0 for stil, _ in zuege):
        fund.append("geraten")
    if z["station"] >= 6 and z["hp"] == z["hp_max"] and not z["fertig"] and z.get("runde", 0) == 0:
        fund.append("heil")
    items, verbraucht, wahl, proben = z["items"], z.get("verbraucht", []), z.get("wahl", {}), z.get("proben", {})
    if z["station"] >= 5 and all(i in items for i in ("schwert", "heiltrank", "schild", "seil")):
        fund.append("ruest")
    if z["fertig"] and "heiltrank" in items and "heiltrank" not in verbraucht:
        fund.append("notfall")
    if "siegel" in verbraucht:
        fund.append("zweite")
    if "geistersegen" in verbraucht:
        fund.append("schutz")
    if "schloss" in z.get("quellen", []):
        fund.append("schluessel")
    if z["fertig"] and z["ergebnis"].startswith("Sieg") and z["hp"] <= 3:
        fund.append("zaeh")
    if "1" in proben and "5" in proben:
        fund.append("gluecksklee" if proben["1"] and proben["5"] else "pech" if not (proben["1"] or proben["5"]) else None)
    if all(k in wahl for k in "135"):
        wahlen = [wahl[k] for k in "135"]
        if len(set(wahlen)) == 3:
            fund.append("alles")
        elif len(set(wahlen)) == 1:
            fund.append({"A": "manieren", "B": "wand", "C": "ratsel3"}[wahlen[0]])
    return [k for k in fund if k]


def weitere(z):
    """Meilensteine, Tempo, Fehlerquote, Kampf, Würfel und Klassensiege."""
    fund = []
    if not z["start"]:
        return fund
    station, items, gefallen = z["station"], z["items"], {k: v for k, v in z.get("gefallen", {}).items() if k in "1234"}
    zuege = z.get("zuege", [])
    gelungen = sum(1 for _, ok in zuege if ok)
    fund.append("neu")
    fund += [k for ab, k in ((2, "schreibstube"), (3, "regal"), (4, "tiefer"), (5, "vorhort"), (6, "wartet")) if station >= ab]
    zeiten = z.get("zeiten", {})
    schritte = [zeiten[b] - zeiten[a] for a, b in zip("12345", "23456") if a in zeiten and b in zeiten]
    if any(dauer <= VORGEARBEITET for dauer in schritte):
        fund.append("blitz")
    if any(dauer >= SPINNWEBEN for dauer in schritte):
        fund.append("spinnweben")
    kampfzeiten = [t for k, t in zeiten.items() if k.startswith("e")]
    if z["fertig"] and kampfzeiten and "beginn" in z:
        gesamt = max(kampfzeiten) - z["beginn"]
        if gesamt <= EILTEMPO:
            fund.append("eilig")
        elif gesamt >= BEDACHT:
            fund.append("gemaechlich")
    if z["fertig"] and not z.get("fehlversuche", 0) and not z.get("tan_fehler", 0):
        fund.append("sauber")
    if z.get("fehlversuche", 0) >= 3:
        fund.append("tippfehler")
    if z.get("tan_fehler", 0) + z.get("schloss_fehler", 0) >= 2:
        fund.append("tan_dreher")
    if station >= 5 and len(gefallen) >= 4:
        fund.append("falle4")
    if station >= 5 and z["hp"] == 1 and not z.get("runde"):
        fund.append("schneide")
    if z["fertig"] and len(zuege) >= 3 and all(stil == 1 for stil, _ in zuege):
        fund.append("stumm")
    natur = list(z.get("natur", {}).values())
    if 1 in natur and 20 in natur:
        fund.append("himmel")
    if natur.count(20) >= 2:
        fund.append("zwanzig2")
    if natur.count(1) >= 2:
        fund.append("schlangen")
    if z["eig"][3] == 2 and z.get("wahl", {}).get("5") == "B":
        fund.append("kleingedrucktes")
    if z["eig"][0] == -2 and "schwert" in items:
        fund.append("schwer")
    proben = z.get("proben", {})
    if gefallen:
        fund.append("fall1")
    if proben.get("1") is False:
        fund.append("torprobe")
    if proben.get("5") is False:
        fund.append("verhoben")
    if station >= 5 and not items:
        fund.append("leer")
    if station >= 5 and not z["fertig"] and not z.get("runde") and z["hp"] * 2 <= z["hp_max"]:
        fund.append("pflaster")
    if z["fertig"] and {stil for stil, _ in zuege} == {0, 1, 2}:
        fund.append("konsequent")
    if z.get("wirthschutz"):
        fund.append("wirth")
    if z["fertig"]:
        sieg = z["ergebnis"].startswith("Sieg")
        richtig = gelungen
        if z["ergebnis"].startswith("Niederlage"):
            fund.append("gefallen")
            if richtig >= 3:
                fund.append("pechspiel")
            if "heiltrank" in z.get("verbraucht", []):
                fund.append("trank_umsonst")
        if sieg and richtig <= 1:
            fund.append("glueck")
        if len(items) <= 1:
            fund.append("sparflamme")
        if sieg:
            fund.append("sieg%d" % z["klasse"])
            if z["hp"] == z["hp_max"]:
                fund.append("unbesiegt")
            if z["hp"] == 1:
                fund.append("haaresbreite")
            if z.get("siegrunde") == 3:
                fund.append("kurz")
            if "ring" in items:
                fund.append("ringsieg")
        if zuege and not gelungen:
            fund.append("gaehnen")
        if sieg and len(zuege) >= 3 and gelungen == len(zuege):
            fund.append("acht")
    return fund


def sammlung(z, vergleich=()):
    """Gespeicherte Erfolge zuerst, danach alles, was der Spielstand jetzt hergibt. Einmal erreicht, bleibt erreicht."""
    fund = list(z.get("trophaeen", []))
    fund += [k for k in (*abgeleitet(z), *vergleich) if k not in fund]
    return fund
