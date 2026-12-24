"""Screencast: spielt den Dungeonmaster mit dem Lehrer-Testcode durch und zeigt, was Schülerinnen und Schüler tun.

Der Ausgang hängt von Würfeln ab. Für denselben Verlauf startet man den Dienst mit festem Zufallsstartwert (Seed 10).
Das folgende Beispiel verwendet ausschließlich synthetische Zugangswerte:
  CODE_ANZAHL=5 CODE_SEED=1 LEHRER_CODE=TST TAN_GEHEIM=screencast-geheimnis PORT=18920 \
    python3 -c "import random,runpy;random.seed(10);runpy.run_path('app.py',run_name='__main__')"

Aufruf (Dienst läuft lokal mit denselben Werten):
    LEHRER_CODE=TST TAN_GEHEIM=screencast-geheimnis python3 screencast.py http://127.0.0.1:18920/ ausgabe.webm

Playwright zeichnet das Video auf, eine Texteinblendung unten erklärt jeden Schritt.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).parent))
from kampagne import Kampagne  # noqa: E402

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18920/"
AUSGABE = sys.argv[2] if len(sys.argv) > 2 else "dm-durchspielen.webm"
CODE = os.environ.get("LEHRER_CODE", "").strip().upper()
if not CODE:
    raise SystemExit("LEHRER_CODE fehlt: Der Screencast braucht denselben synthetischen Testcode wie der lokale Dienst.")
TANS = Kampagne("/tmp/screencast-tan.json", [], [CODE], os.environ["TAN_GEHEIM"]).tans(CODE)

INIT = """
(() => {
  const stil = document.createElement('style');
  stil.textContent = `
   #zeiger{position:fixed;z-index:99998;width:22px;height:22px;margin:-4px 0 0 -4px;border:3px solid #871f1c;border-radius:50%;
     background:rgba(135,31,28,.18);pointer-events:none;transition:transform .08s;left:-50px;top:-50px}
   #zeiger.klick{transform:scale(.6);background:rgba(135,31,28,.6)}
   #beschriftung{position:fixed;z-index:99999;left:0;right:0;bottom:0;padding:14px 28px;background:#211f1aee;color:#fff;
     font:600 24px/1.35 Georgia,serif;text-align:center;letter-spacing:.02em;border-top:4px double #fff;min-height:64px}`;
  document.addEventListener('DOMContentLoaded', () => {
    document.head.appendChild(stil);
    const z = document.createElement('div'); z.id = 'zeiger'; document.body.appendChild(z);
    const b = document.createElement('div'); b.id = 'beschriftung';
    b.textContent = sessionStorage.getItem('beschriftung') || ''; document.body.appendChild(b);
    document.body.style.paddingBottom = '90px';
    const pos = JSON.parse(sessionStorage.getItem('zeiger') || '[-50,-50]'); z.style.left = pos[0] + 'px'; z.style.top = pos[1] + 'px';
    document.addEventListener('mousemove', e => { z.style.left = e.clientX + 'px'; z.style.top = e.clientY + 'px';
      sessionStorage.setItem('zeiger', JSON.stringify([e.clientX, e.clientY])); });
    document.addEventListener('mousedown', () => z.classList.add('klick'));
    document.addEventListener('mouseup', () => z.classList.remove('klick'));
  });
})();
"""


def main():
    with sync_playwright() as p:
        seite = None
        browser = p.chromium.launch(executable_path="/usr/bin/chromium", args=["--no-sandbox"])
        kontext = browser.new_context(viewport={"width": 1280, "height": 800},
                                      record_video_dir="/tmp/screencast-roh", record_video_size={"width": 1280, "height": 800})
        kontext.add_init_script(INIT)
        seite = kontext.new_page()
        try:
            ablauf(seite, kontext, browser)
        except Exception:
            seite.screenshot(path="/tmp/screencast-fehler.png")
            raise
        return


def ablauf(seite, kontext, browser):
    def text(t, pause=2200):
        seite.evaluate("t => { sessionStorage.setItem('beschriftung', t); const b = document.getElementById('beschriftung'); if (b) b.textContent = t; }", t)
        seite.wait_for_timeout(pause)

    def hin(ziel, schritte=22):
        kasten = seite.locator(ziel).first
        kasten.evaluate("e => e.scrollIntoView({block: 'center', behavior: 'smooth'})")
        seite.wait_for_timeout(450)
        b = kasten.bounding_box()
        seite.mouse.move(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2, steps=schritte)
        return b

    def klick(ziel, pause=500):
        hin(ziel)
        seite.mouse.down(); seite.wait_for_timeout(90); seite.mouse.up()
        seite.wait_for_timeout(pause)

    def schloss_tippen(titel, wert):
        """Drei Zeichen in die Fächer eines Schlosses tippen; der Sprung geht von selbst weiter."""
        feld = seite.locator(".schloss:has-text('%s') .fenster input" % titel).first
        feld.evaluate("e => e.scrollIntoView({block: 'center', behavior: 'smooth'})")
        seite.wait_for_timeout(400)
        feld.click()
        for zeichen in wert:
            seite.keyboard.type(zeichen, delay=160)
        seite.wait_for_timeout(400)

    def tan_eingeben(erklaerung, zeile, ausfuehrlich=False):
        """Erst der Startcode, dann die TAN der Spalte, die die Seite nennt."""
        seite.goto(URL)
        text(erklaerung, 2200)
        schloss_tippen("Dein Startcode", CODE)
        klick("text=Eintreten", 1000)
        if ausfuehrlich:
            text("Die Seite nennt die TAN-Spalte, die dran ist. Gemeint ist die Überschrift der Spalte auf deiner Karte, nicht die Nummer der Station im Heft.", 4200)
        schloss_tippen("TAN aus Spalte", TANS[zeile])
        klick("text=Öffnen", 1000)

    def abschicken(pause=1500):
        klick("button:has-text('Absenden')", pause)

    def weiter(pause=2600):
        text("Der Teil ist gespeichert. Jetzt meldest du dich ab, damit die nächste Person ihre Karte benutzen kann.", pause)
        klick("a.abmelden", 800)

    def fackeln(anzahl):
        """Ein Klick auf die n-te Fackel entzündet die ersten n."""
        klick(".fackel:has(input[value='%d'])" % anzahl, 450)

    # 1. Einstieg
    seite.goto(URL)
    text("Die Prüfung des Magiers Wirth. So arbeiten die Schülerinnen und Schüler mit dem Dungeonmaster.", 4200)
    text("Neben dem Heft liegt eine Karte mit einem Startcode und sieben TANs, eine für jeden Teil der Prüfung.", 4200)
    text("Die Aufgaben im Heft beantworten sie auf Papier. Am Rechner kommen Geschichte, Würfel und Entscheidungen dazu.", 4200)
    text("Zuerst stellt man den Startcode am Kellereingang ein. Tippen geht auch.", 2400)
    schloss_tippen("Dein Startcode", CODE)
    klick("text=Eintreten", 1200)
    text("Danach nennt die Seite die TAN-Spalte, die dran ist. Hier: Start.", 3400)
    schloss_tippen("TAN aus Spalte", TANS[0])
    klick("text=Öffnen", 1200)

    # 2. Held anlegen
    text("Beim ersten Mal legt man seinen Helden an.", 2200)
    text("Verteile +2, +1, −1 und −2 auf die vier Eigenschaften. Jeder Wert kommt genau einmal vor.", 3600)
    for eigenschaft, wert in (("s", "2"), ("g", "1"), ("i", "-1"), ("c", "-2")):
        klick("label.chip:has(input[name=%s][value='%s'])" % (eigenschaft, wert), 450)
    text("Fehlt noch etwas, sagt die Seite direkt im Formular, was.", 2400)
    abschicken(1800)
    text("Klasse und Volk fehlen noch. Jede Klasse hat ihr eigenes Zeichen.", 3000)
    klick("label.wahlkarte:has-text('Krieger')", 900)
    klick("label.wahlkarte:has-text('Elf')", 700)
    abschicken(1800)
    text("Die Geschichte beginnt. Klasse und Volk bestimmen, was man erzählt bekommt. Rechts stehen Trefferpunkte und Karte.", 5200)
    weiter(3000)

    # 3. Station 1
    tan_eingeben("Station 1, das Tor. Gefragt ist Aufgabe 1.2 im Heft.", 1, ausfuehrlich=True)
    text("Die Fackeln stehen für die Zahl der Kreuze unter „Richtig“ im markierten Block. Gezählt wird nur die Anzahl.", 4200)
    fackeln(3)
    text("Ein Klick auf die dritte Fackel entzündet die ersten drei, die Stellung der Kreuze ist egal.", 3400)
    text("Dann entscheidet man, wie man am Golem Brokk vorbeikommt. Jede Option nennt, was sie kostet oder voraussetzt.", 4200)
    klick("label.opt:has(input[name=w][value=C])", 600)
    abschicken(700)
    text("Der Dungeonmaster würfelt den Rätselwurf. Man sieht Wurf, Bonus und Ergebnis.", 4400)
    text("Darunter stehen Geschichte, Ergebnis, erhaltene Gegenstände und der nächste Schritt.", 4000)
    weiter()

    # 4. Station 2: absichtlich falsch gezählt
    tan_eingeben("Station 2, die Schreibstube. Gefragt ist Aufgabe 2.3.", 2)
    text("Die Fackeln werden nur einmal geprüft. Hier zählen wir absichtlich falsch.", 3200)
    fackeln(3)
    abschicken(700)
    text("Falsche Zahl: Es gibt eine Falle. Jede Fackel zu viel oder zu wenig kostet 1 Trefferpunkt, und der Heiltrank fehlt.", 5200)
    weiter()

    # 5. Station 3
    tan_eingeben("Station 3, das Archiv. Gefragt sind die Klassenköpfe aus 3.1 b).", 3)
    fackeln(2)
    text("Edda bittet um etwas. Auch hier wählt man, wie man handeln will.", 3200)
    klick("label.opt:has(input[name=w][value=A])", 600)
    abschicken(700)
    text("Jede Wahl verändert Ausrüstung und Geschichte.", 3600)
    weiter()

    # 6. Station 4
    tan_eingeben("Station 4, die Fallenkammer. Gefragt sind die Aussagen zu 4.2.", 4)
    fackeln(3)
    abschicken(700)
    text("Die Fallenkammer ist geschafft.", 2600)
    weiter()

    # 7. Station 5
    tan_eingeben("Station 5, Siebelzahns Hort. Zuerst zählen die Fackeln des anderen Blocks aus 2.3.", 5)
    text("Dieser Block ist im Heft nicht markiert. Die Seite nennt, welchen man zählt.", 4000)
    fackeln(2)
    text("Wer eine Voraussetzung nicht erfüllt, kann die Option nicht wählen: Sie ist ausgegraut und nennt den Grund.", 5000)
    klick("label.opt.gesperrt", 700)
    text("Mit Charisma −2 ist Verhandeln nicht möglich. Man wählt etwas anderes.", 3600)
    klick("label.opt:has(input[name=w][value=A])", 600)
    abschicken(700)
    text("Die Vorbereitung ist beendet. Als Nächstes kommt der Endkampf.", 3400)
    weiter()

    # 8. Endkampf
    tan_eingeben("Endkampf. Die TAN der Spalte Kampf gilt für alle Runden.", 6)
    text("Siebelzahn kündigt seinen Angriff an. Man wählt eine von drei Handlungen: Angriff, Deckung oder List.", 5000)
    text("Jede Handlung zeigt, was sie bewirkt. Es gibt keine Fragen mehr, entscheidend sind die eigenen Entscheidungen und die Würfel.", 5200)
    erklaerungen = {
        1: "Ein Angriff trifft stark, aber der Drache schlägt zurück.",
        2: "Eine List verlangt eine Probe auf eine Eigenschaft. Gelingt sie, weicht man aus und trifft.",
        3: "Eine Deckung senkt den Schaden, und der nächste Treffer wird stärker.",
        4: "Die Entscheidung fällt frühestens in Runde 3. Wer zuerst keine Trefferpunkte mehr hat, verliert.",
    }
    for i, handlung in enumerate("ACBA", 1):
        if not seite.locator("input[name=e%d]" % i).count():
            break
        text("Runde %d. %s" % (i, erklaerungen[i]), 4200)
        klick("label.opt:has(input[name=e%d][value=%s])" % (i, handlung), 700)
        abschicken(2600)
        klick("#weiter", 900)

    # 9. Ausgang und Erfolge
    text("Am Ende zeigt die Seite den Ausgang und erzählt einen Epilog, der zu den eigenen Entscheidungen passt.", 6000)
    seite.evaluate("window.scrollTo({top: document.body.scrollHeight * 0.45, behavior: 'smooth'})")
    text("Unterwegs sammelt man Erfolge. Sie zählen nur für die Geschichte, nicht für die Note.", 6000)
    seite.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
    seite.wait_for_timeout(800)
    klick("a.abmelden", 800) if seite.locator("a.abmelden").count() else None
    text("Zum Schluss meldet man sich ab, damit der Rechner frei ist. Die Fachpunkte werden wie immer im Heft vergeben.", 6000)
    kontext.close()
    video = seite.video.path()
    browser.close()
    Path(AUSGABE).write_bytes(Path(video).read_bytes())


if __name__ == "__main__":
    main()
