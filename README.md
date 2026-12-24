# Dungeonmaster zur Klausur

Kleiner Webdienst ohne Abhängigkeiten (nur Python-Standardbibliothek) für die D&D-Klausur.
Der Startcode nennt die Karte (Walzen mit drei Zeichen). Danach fragt der Dienst die TAN zu dem
Teil ab, der für diese Karte dran ist; mit ihr erscheint die Eingabemaske mit den Werten. Nach dem Absenden zeigt die
Rückmeldung die Folgen; danach erscheint das Kästchen „Teil abgeschlossen“: Man meldet sich ab, und wer als Nächstes
dran ist (gern jemand anderes aus der Gruppe), gibt Startcode und die verlangte TAN der eigenen Karte ein.
Codes zum Weitertragen gibt es nicht.

Der Startcode ist die Kennung der Karte (drei Zeichen). Jede Karte hat sieben TANs (je drei
Zeichen), eine je Teil: Start, Station 1 bis 5, Endkampf. Eine TAN gilt nur für ihren Teil;
im Endkampf gilt die TAN der Spalte „Kampf“ für alle vier Angriffe. Die Lehrerseite zeigt zu
jeder Karte die TAN, die als nächste verlangt wird. Es gibt keine Sperre nach falschen
Eingaben (alle nutzen denselben Rechner). Nach dem Endkampf fragt der Dienst nichts mehr ab.

Zwischen Station 5 und Endkampf schickt das Heft die Person zur Lehrkraft. Nach einem geglückten
Schlosswurf (W20 + Geschicklichkeit, Dieb +2, mindestens 12) zieht sie aus der Ausrüstungstruhe einen Zettel
mit einem von 32 Schlosscodes (fünf Zeichen, aus `TAN_GEHEIM` abgeleitet, gedruckt auf Seite 5 der
Lehrer-Hilfen). Jeder Code gilt nur einmal (Datei `zustand-schloss.json` neben dem Spielstand). Er wird im
Endkampf im Feld „Schlosscode“ eingegeben und gibt je nach Wahl an Station 5 einen Gegenstand:
Drachentöter-Klinge (A), Vertragsrolle (B) oder Handschuh der Riesenkraft (C).

Beides leitet der Dienst mit HMAC-SHA256 aus dem Servergeheimnis ab: den Startcode aus
`CODE_SEED`, die sieben TANs aus `tan:<Startcode>:<Teil>:<Versuch>` (der Versuchszähler vermeidet doppelte TANs auf einer Karte). Den Fortschritt führt er intern über eine
Codekette; jeder abgeschlossene Teil erzeugt den Code des nächsten, damit ein alter Code
nicht weiterführt. Die Karte bleibt dabei über den Startcode erkennbar.

Die ersten 16 Startkarten gehören zu Gruppe A, die folgenden 16 zu B. Die
Reihenfolge der erzeugten Startcodes muss mit der Druckreihenfolge übereinstimmen.
Der Testcode verwendet A. Die Gruppe folgt dem Startcode durch alle Stationen.
Bei B ändern sich die Reihenfolge der Aussagen sowie die
Anordnung der Quizantworten. Nur die Kreuze unter „Richtig“ im markierten Block zählen als Fackeln. An Station 1 gibt es sechs Fackeln für 1.2. An Station 2 nutzt Gruppe A die sechs Aussagen von 2.3 a), Gruppe B die vier von 2.3 b). Danach folgen 3.1 b) und 4.2. Vor dem Drachen (Station 5) zählen die Fackeln des jeweils anderen Blocks aus 2.3 (Gruppe A 2.3 b), Gruppe B 2.3 a)); er ist im Heft nicht markiert. Eine falsche Zahl kostet wie sonst 1 Trefferpunkt je Fackel, es gibt keinen Gegenstand. Die 37 Fachpunkte werden auf Papier bewertet. Die Klasse ist davon unabhängig.

## Würfel und Geschichte

Die sieben Klassen haben eigene Spuren, Ziele und Ausgänge. Magier, Dieb, Barde und Waldläufer
erhalten +2 am Tor, Krieger, Barbar und Paladin beim Armdrücken. Mensch, Zwerg und Elf
sind mit jeder Klasse kombinierbar und verändern nur die Erzählung.

Am Tor (Rätsel) und beim Armdrücken zählen W20, Eigenschaft und Klassenbonus.
Intelligenz +2 bringt am Tor Vorteil, −2 Nachteil. Beim Armdrücken geben
Edda, Brockelbock oder das Siegel Vorteil. Der Ring der Gier hat Vorrang und gibt Nachteil.
Bei Vorteil zählt der höhere von zwei Würfen, bei Nachteil der niedrigere.
Nur die gewertete natürliche 1 oder 20 löst eine Wendung mit eigenem Nachspiel aus.
Eine erfolgreiche Rätselprobe bringt zusätzlich zum Siegel eine Schutzrune. Sie mindert den
ersten ungeschützten Drachentreffer um bis zu 2. Bei einer natürlichen 20 greift Brokk
in Runde 3 ein und verursacht 3 Schaden.

## Erfolge

Nach jeder der fünf Stationen erhält die Figur ein Abzeichen. Die Sammlung im
Heldenbogen und die Übersicht im Epilog entstehen aus dem gespeicherten Verlauf.
Entscheidungen, Würfe, Klasse, Volk, Heiltrank und Ausgang des Kampfes prägen die
Auswahl. Auf dem Deckblatt ist Platz für einen Lieblingstitel. Erfolge ändern weder
die Spielwerte noch die Bewertung. Titel, Bedingungen und SVG-Gravuren stehen in
`erfolge.py`.

## Begegnungen

Wer am Tor B wählt und im Archiv mit C die Verantwortung übernimmt, gewinnt den
Gnom Brockelbock Balkenknick als Begleiter. Auf den anderen Wegen begleitet bei C
weiterhin Edda den Helden. Beide verursachen je Runde 2 Schaden, mit Charisma +2 sind es 3.
Die Krieger Tschiegnar und Clenkey wachen als Kampfrichter über Siebelzahns Rekord.
Nur bei einer gewerteten 20 berührt seine Klaue die Tischplatte und der Rekord fällt.
Magier Wirth spricht in den Erzähltexten. Sein Bild steht nur im internen Bereich (`/lehrer`), nicht auf den Seiten, auf denen die Spielenden eintragen.

## Spuren anderer Helden

Der Dungeon behält Abdrücke aller, die vor einem durch waren. An jeder Station (1 bis 5 und
vor dem Endkampf) erscheint über den Feldern ein Absatz „Spuren im Dungeon“. Er ist reine
Erzählung und ändert weder Trefferpunkte, Gegenstände noch Bewertung. Mit `SPUREN=0` in der
`.env` bleibt er aus. Die Texte stehen in `spuren.py`.

- **Legende:** fester Text über Helden früherer Zeiten, passend zur Klasse. Immer vorhanden.
- **Überbleibsel:** Spur einer anderen Karte, die die Station schon hinter sich hat (Entscheidung,
  natürliche 1 oder 20, bei Station 2 und 4 die Klasse). Genannt werden Volk und Klasse („ein
  Zwerg-Krieger“), nie ein Name.
- **Begegnung:** eine Karte, die weiter ist, gibt im Vorbeigehen einen Rat zur Entscheidung dieser Station.
- **Geist:** ist der Held einer anderen Karte im Endkampf gefallen, warnt er vor der nächsten
  Entscheidung. Auch das ist nur Erzählung.

Gelesen werden nur Klasse, Volk und Entscheidungen der anderen Karte, nie Fackeln, Rätsel- oder
Endkampfantworten. Die Auswahl ist deterministisch aus Startcode und Station und verbraucht keinen
Würfelzufall. Sie wird beim Betreten der Station gezogen und im Spielstand gespeichert
(`z["spuren"]`, je Eintrag mit dem Startcode `von`).

## Chronik zum Ausdrucken

Der erzählte Text jedes Abschnitts (Abstieg, Stationen 1 bis 5, Endkampf) liegt im Spielstand
(`z["chronik"]`). `Kampagne.chronik(startcode, namen=None)` liefert ihn zusammen mit den Spuren
und den Erfolgen. Mit `namen={startcode: "Name"}` setzt ein späterer Ausdruck die echten
Namen anstelle von „ein Zwerg-Krieger“ ein. Eine Fassung in der Vergangenheitsform und das
Drucklayout gibt es noch nicht.

## Bis zu vier Runden gegen Siebelzahn

Jede Runde wird sofort gespeichert. Nach einer Unterbrechung mit Startcode und TAN
derselben Karte weitermachen. Nur vor dem ersten Angriff ist der Schlosscode möglich.
Bereits gewertete Runden können nicht erneut gewählt werden. Es gibt keine Fragen mehr:
Siebelzahn kündigt seinen Zug an, und die Figur wählt eine von drei Handlungen.

- **A Angriff:** Angriffswurf W20 plus Geschicklichkeit und Ausrüstung gegen 12. Ein Treffer
  richtet W6 plus Heldenwert plus 2 Schaden an. Siebelzahn schlägt danach in jedem Fall zu.
- **B Deckung:** Siebelzahns Schaden sinkt um 3, die Figur greift nicht an. Der nächste
  Treffer richtet dafür 4 Schaden mehr an.
- **C List:** Probe auf eine Eigenschaft gegen 12 (Runde 1 Intelligenz, 2 Geschicklichkeit,
  3 Charisma, 4 Intelligenz). Gelingt sie, weicht die Figur aus und trifft mit W6 plus
  Heldenwert. Misslingt sie, trifft Siebelzahn mit 1 Schaden mehr.
- Siebelzahns Schaden ist 6 plus die Nummer der Runde (7, 8, 9, 10) vor Abzügen. Schild und
  Vertragsrolle, Schutzrune, Geistersegen und Heiltrank wirken wie bisher. Das Seil hält
  Siebelzahn in Runde 1 fest. Begleiter helfen in jeder Runde, auch bei einer Deckung.
- Siebelzahn startet mit 16 Punkten Panzerung und 16 Lebenspunkten. Beim gewonnenen
  Armdrücken fehlen 8 Punkte Panzerung. In Runde 1 und 2 schützt Wirth den letzten
  Trefferpunkt des Helden. Überzähligen Schaden an der Panzerung übernimmt Runde 3
  bis zu 15 Punkten. Siebelzahns Flügelschlag fängt davon bis zu 6 Punkte ab.
  Nach einer natürlichen 1 beim Armdrücken sieht die Figur den Schlag durch Siebelzahns
  Augen voraus und entgeht ihm. Ab Runde 3 gibt Intelligenz +2 auch +2 auf den Angriffswurf.
- A beim Drachen (Station 5) macht den ersten Angriff des Endkampfs zum sicheren Treffer.
  B mindert den Schaden des Drachen um 1 je Treffer. Geschicklichkeit +2 verhindert
  1 Schaden in der Fallenkammer. Der Heiltrank heilt einmal bei höchstens 8 verbleibenden
  Trefferpunkten, auch wenn ein Treffer sonst tödlich wäre.
- Wer zuerst keine Trefferpunkte mehr hat, verliert. Fällt die Entscheidung in Runde 3, endet
  der Kampf sofort. Stehen nach Runde 4 beide, endet er unentschieden. Die Lehrerseite zeigt
  je Karte die gewählten Handlungen (A, B, C; ✗ bei misslungenem Angriff oder List).
  Eine Bonuswertung aus Rätseln oder Antworten gibt es nicht mehr.
- Die sieben SVG-Szenen in `static/` verwenden die Drachenzeichnung der privaten
  Heftvorlage. Die Darstellung bleibt stumm und folgt der Systemeinstellung für reduzierte Bewegung.

## Unterbrechung und Probelauf

Beim Zurücksetzen des Lehrertests werden nur dessen Schlosscodes freigegeben.
Bei einem Rechnerwechsel denselben Stand weiterverwenden. Vor einer Serverübernahme
Eingaben stoppen und den Dienst anhalten. Die Datei aus `ZUSTAND` und die gleichnamige
Datei mit Endung `-schloss.json` gemeinsam sichern und übertragen. Letztere entsteht
beim ersten eingelösten Schlosscode. App-Version, Startkarten und Geheimnis beibehalten.
Nur einen Dienst aktiv betreiben. Vor der Rückkehr beide Dateien gemeinsam zurückspielen.
Ohne aktuellen Stand gelten die Papierregeln der Lehrerhilfen auf Seite 1 mit dem
Ersatzblatt auf Seite 6.

## Dienst

- Öffentlich: `https://dungeonmaster.opencoding.de`
- Lehrerübersicht: `/lehrer` (Benutzer `lehrer`, Prüfwert aus `LEHRER_PASSWORT_HASH`)
- Gesundheitsprüfung: `/healthz`

## Klassenchronik für die Klausur

In der Lehrerübersicht öffnet **Rückblick öffnen** den geschützten Pfad
`/lehrer/rueckblick` in einem eigenen Tab. Erst diesen Tab auf dem Beamer zeigen.
Die Lehrertabelle enthält weiterhin Startcodes und TANs. Im Film sind nur
Summen, feste Texte und eingebettete Bilder enthalten. Er läuft ohne Ton.
Mit **Film starten** beginnt die Wiedergabe. Die Pfeiltasten wechseln die Szene,
**F** schaltet das Vollbild um. Die Leiste springt zu einzelnen Kapiteln.
Die Mitraterunden zeigen alle Heldenklassen, Völker, die Wahl des +2-Attributs
und nach dem ersten abgeschlossenen Kampf auch die Zahl der Siege.
Die Balken zeigen jeweils den Anteil an allen Karten der Runde. Die häufigsten
Antworten sind goldfarben, auch bei Gleichstand. Die Mitraterunden geben der
Klasse vier Sekunden zum Schätzen und danach zehn Sekunden für das Ergebnis.
Für mehr Bedenkzeit pausieren und mit **Jetzt auflösen** die Zahlen zeigen.
Alle anderen Szenen dauern zehn Sekunden. Erneutes Laden holt den jüngsten Stand.

Die beiden Varianten der laufenden Q1-Kampagne zählen als eine Klasse.
Jede begonnene reguläre Karte zählt mit dem letzten Stand ihrer Codekette.
Es gibt keine Personenzuordnung. Die Summen enthalten auch offene Karten,
die Kampfausgänge nur abgeschlossene Spiele. Pro Karte zählt jedes Siegel
einmal. Bei Spuren, Begegnungen und Warnungen zählt jedes angezeigte Ereignis
einer anderen gestarteten Karte. Vorgefertigte Legenden bleiben außen vor.
Für eine weitere Klasse einen eigenen Kampagnenstand verwenden.

Zum Prüfen im Dienstordner `python3 test_rueckblick.py`, `python3 test_kampagne.py`
und `python3 test_plugin.py` ausführen. Beim Imagebau müssen `rueckblick.py`
und `static/chronik.html` enthalten sein.

## Dateien

| Datei | Zweck |
|:--|:--|
| `kampagne.py` | Spiellogik (Zugang über Startcode und TAN, intern eine Codekette, Prüfung der Fackelauswahl mit Fallen, Würfeln, Trefferpunkte, Gegenstände, Endkampf mit Handlungen) |
| `spuren.py` | Legenden, Überbleibsel, Begegnungen und Geister aus den Spielständen der anderen Karten (nur Erzählung) |
| `app.py` | Webserver mit Dungeon-Design, Karte mit Standort, animiertem W20, Lehrerseite (Basic-Auth, Startcode und TAN je Karte, Testcode zurücksetzen) |
| `static/karte.jpg` | Karte (Dyson Logos, Quellenangabe auf der Seite) |
| `test_kampagne.py` | Selbsttest (`python3 test_kampagne.py`) |
| `Dockerfile`, `docker-compose.yml`, `.env.example` | Betrieb (Host-nginx, Docker auf `127.0.0.1:18260`) |

## Lokal testen

```sh
CODE_SEED=1 CODE_ANZAHL=3 TAN_GEHEIM=lokal-testgeheimnis LEHRER_PASSWORT_HASH="$(python3 app.py --passwort-hash)" ZUSTAND=/tmp/z.json PORT=8000 python3 app.py
python3 kampagne.py 3 1      # gibt die drei Startcodes aus
```

`CODE_SEED` und `TAN_GEHEIM` sind Pflicht. Die Werte im Beispiel sind nur für einen lokalen Test gedacht.

## Betrieb auf dem Server

Läuft seit 2026-12-16 auf dem neuen Host als rootless-Docker-Projekt
`/home/containers/projects/dungeonmaster` (Compose-Projekt `dungeonmaster`, Zustand im
Volume `dungeonmaster_state`). Der Host-nginx terminiert TLS (Let's Encrypt, Webroot) und
leitet auf `127.0.0.1:18260`. Die `.env` (Modus 0600) enthält den zur Druckvorlage passenden `CODE_SEED`,
das zugehörige `TAN_GEHEIM`, `CODE_ANZAHL=32`, optional einen `LEHRER_CODE` zum Durchspielen und
`LEHRER_PASSWORT_HASH`. `CODE_SEED` und `TAN_GEHEIM` sind Pflicht; es gibt keinen Standard-Seed.
Produktive Seeds und Codes gehören nicht ins Repository.
Erzeuge den gesalzenen Prüfwert lokal mit `python3 app.py --passwort-hash`.
Trage nur dessen Ausgabe in die Serverkonfiguration ein. Fehlt der Prüfwert oder ist
sein Format ungültig, bleibt der Lehrerbereich gesperrt. Für die Anmeldung wird
weiterhin das ursprüngliche Passwort über HTTPS eingegeben.

- Aktualisieren: Dateien nach `/home/containers/projects/dungeonmaster` kopieren, dort
  `docker compose up -d --build` (als Benutzer `containers`).
- Zustand vor der Klausur zurücksetzen: `docker compose down`, Volume
  `dungeonmaster_state` löschen, `docker compose up -d`.
- Prüfen: `https://dungeonmaster.opencoding.de/healthz` zeigt `ok`.

`CODE_SEED` und `TAN_GEHEIM` müssen zu den gedruckten Schülerkarten passen (Startcode und TAN je Karte;
`TAN_GEHEIM` steht ausschließlich in der geschützten Serverkonfiguration). Die Lehrerseite
liest Startcode und TANs direkt aus dem Geheimnis; ein Abgleich mit einer gedruckten Liste ist nicht nötig.
Es werden keine personenbezogenen Daten gespeichert, nur Trefferpunkte, Schaden und Gegenstände.

## Plugin-API (Classroom-Marketplace)

Die Instanz kann als **Plugin** in einen Classroom-Marketplace eingebunden werden
(Protokoll `classroom.plugin/1`, Spezifikation: `classroom_core/docs/plugins.md` im
classroom-Projekt). Da Classroom auf beliebigen Servern laufen kann, kommuniziert er
über HTTPS mit dieser Instanz — keine Loopback-Annahme.

- **Öffentlich:** `GET /.well-known/classroom-plugin.json` liefert das Manifest
  (Name, Version, `api_base`, `join_url`).
- **Mit `Authorization: Bearer <PLUGIN_API_TOKEN>`:**
  `GET /plugin/api/v1/status` (Karten-Zählung) und `GET /plugin/api/v1/overview`
  (Stand je Karte mit Nummer ab 1 in Druckreihenfolge, ohne Startcodes, TANs, Namen oder Antworten).
- Ohne `PLUGIN_API_TOKEN` ist die Plugin-API deaktiviert (404).
- `PLUGIN_BASE_URL` setzt die öffentliche Basis-URL im Manifest (produktiv Pflicht,
  z. B. `https://dungeonmaster.opencoding.de`); ohne Angabe gilt `https` + Host-Header.
- Die Logik steht in `plugin.py`, die Routen in `app.py` (`baue_handler` mit den
  optionalen Parametern `plugin_token`, `plugin_basis_url`, `plugin_name`);
  Selbsttest: `python3 test_plugin.py`.

## Screencast

`screencast.py` spielt den Dienst mit dem Lehrer-Testcode durch und zeichnet ein Video mit
Texteinblendungen auf (Playwright, Chromium). Dienst und Screencast bekommen denselben synthetischen
Testcode über `LEHRER_CODE`; die Aufrufbeispiele stehen im Skript. Das fertige Video liegt als
`archiv/dungeonmaster-durchspielen.mp4` im Inhaltsordner (nicht versioniert).

## Lokale Live-Übersicht für die Lehrkraft

`python3 lokal_uebersicht.py` holt alle 20 Sekunden den Spielstand per SSH vom Server (Alias `migration-new`,
nur Lesezugriff) und zeigt auf http://127.0.0.1:8899/ dieselbe Lehreransicht wie `/lehrer`: Übersicht über
alle Karten, Verlauf-Tooltips, Erfolge, nächste TANs und eine Ereignisliste (neue Station, Endkampf-Runde,
Ausgang, neue Erfolge). Die Seite lädt sich selbst neu und kommt ohne KI aus. Voraussetzungen: SSH-Schlüssel im
Agenten und `TAN_GEHEIM` in der geschützten lokalen Konfiguration. `CODE_SEED` wird als Umgebungsvariable
oder mit `--seed` angegeben, optional übernimmt die Ansicht `LEHRER_CODE` aus der Umgebung. Bei einem
Abruffehler bleibt der letzte Stand mit Warnhinweis stehen. Ereignisse landen zusätzlich in
`~/.local/state/dungeonmaster-uebersicht/ereignisse.log`. `--quelle datei.json` liest eine Spielstand-Datei
statt des Servers, `--einmal` schreibt die Seite einmalig nach `/tmp`.


## Classroom-Adapter und Lizenz

Der Dienstcode im Repository-Stamm steht unter der MIT-Lizenz in [`LICENSE`](LICENSE).
Das optionale Paket `dungeonmaster-classroom` und sein Entry Point sind in
[`ADAPTER.md`](ADAPTER.md) beschrieben. Für das Adapterpaket gilt abweichend die
Apache-Lizenz unter `src/dungeonmaster_classroom/LICENSE`; sie gilt nur für dieses Paket.
