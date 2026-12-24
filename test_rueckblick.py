"""Künstliche Spielstände für den Klassenrückblick."""
import unittest
from tempfile import TemporaryDirectory
from pathlib import Path

from kampagne import Kampagne, neue_codes
from rueckblick import aufloesung, film, zusammenfassen, szenen, uebersicht
from test_kampagne import mit_tan


class ChronikTest(unittest.TestCase):
    def test_klasse(self):
        with TemporaryDirectory() as ordner:
            codes = neue_codes(18, 123)
            a, b, test = codes[0], codes[16], codes.pop()
            ka = Kampagne(str(Path(ordner) / "stand.json"), codes, [test])
            self.assertIn(b"Noch keine", film(zusammenfassen(ka)))
            for w in (a, b, test):
                wahl = {a: "1 2 -2 -1 1 1", b: "2 1 -2 -1 4 2", test: "1 2 -2 -1 3 3"}
                _, c = mit_tan(ka, w, wahl[w])
                _, c = mit_tan(ka, c, "S3 A")
                self.assertTrue(c)
            stand = ka.uebersicht()
            for w, _, z in stand:
                z["spuren"] = {}
                if w == a:
                    z["spuren"] = {"1": [
                        {"art": "begegnung", "von": b, "vorlage": "VERTRAULICH"},
                        {"art": "legende", "von": b},
                        {"art": "geist", "von": test},
                        {"art": "spur", "von": a},
                        {"art": "spur", "von": codes[1]},
                    ]}
                    z["trophaeen"] = ["acht", "acht"]
                if w == b:
                    z.update(fertig=True, ergebnis="Sieg: VERTRAULICH", zuege=[(1, True), (2, False), (0, True)])
            k = zusammenfassen(ka, stand)
            self.assertEqual(k.varianten, {"A": 1, "B": 1})
            self.assertEqual(k.fertig, {"B": 1})
            self.assertEqual(k.ereignisse, {"begegnung": 1})
            self.assertEqual(k.orte, {"1": 1})
            self.assertEqual(k.zuege, {"Deckung": 1, "List": 1, "Angriff": 1})
            self.assertEqual(k.gelungen, {"Deckung": 1, "Angriff": 1})
            self.assertEqual(k.berufe, {"Magier": 1, "Barbar": 1})
            self.assertEqual(k.voelker, {"Mensch": 1, "Zwerg": 1})
            self.assertEqual(k.staerken, {"Stärke": 1, "Geschicklichkeit": 1})
            runden = {motiv: werte for _, motiv, *_, werte in szenen(k) if motiv.startswith("?")}
            self.assertEqual(len(runden["?klassen"]), 7)
            self.assertIn((0, "Elf"), runden["?voelker"])
            self.assertIn("Stärke und Geschicklichkeit teilen sich Platz eins", aufloesung("?werte", runden["?werte"]))
            self.assertIn("1 Mensch ", aufloesung("?voelker", runden["?voelker"]))
            self.assertIn("1 Sieg ", aufloesung("?finale", runden["?finale"]))
            self.assertTrue(all(sum(v for v, _ in runden[key]) == 2
                                for key in ("?klassen", "?voelker", "?werte")))
            self.assertEqual(k.ausgang, {"Sieg": 1})
            self.assertEqual(k.siegel["acht"], 1)
            html = film(k).decode()
            self.assertIn("Meisterstück", html)
            self.assertEqual(html.count('class="quiz"'), 4)
            self.assertIn("<span>Elfen</span><b>0</b>", html)
            self.assertIn("0/1", html)
            sekunden = 10 * html.count("<article ") + 4 * 4
            self.assertIn(f"{sekunden // 60}:{sekunden % 60:02d}", uebersicht(k))
            self.assertNotIn("VERTRAULICH", html)
            self.assertNotIn("Geisterwarnungen", html)


if __name__ == "__main__":
    unittest.main()
