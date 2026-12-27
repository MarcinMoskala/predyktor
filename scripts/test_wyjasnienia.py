"""python3 -m unittest scripts/test_wyjasnienia.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import wyjasnienia as w  # noqa: E402
import zbuduj as z  # noqa: E402


def teza(punkty, *wady):
    return {"teza": "t", "wyjasnienie": [], "punkty": dict(zip(w.KRYTERIA, punkty)), "powod": "", "wady": [{"rodzaj": "chaos", "sens": "", "cytat": "", "waga": x} for x in wady]}


class Wyjasnienia(unittest.TestCase):
    def test_wady_odejmuja_punkty_ale_nie_ponizej_zera(self):
        self.assertEqual(w.punkty(teza((2, 2, 0, 1, 0))), 50)
        self.assertEqual(w.punkty(teza((2, 2, 0, 1, 0), 1, 0)), 40)
        self.assertEqual(w.punkty(teza((2, 2, 0, 1, 0), 2, 1)), 20)
        self.assertEqual(w.punkty(teza((1, 0, 0, 0, 0), 2)), 0)

    def test_material_to_srednia_przebiegow_a_nieocenione_sie_nie_licza(self):
        a, b = teza((2, 2, 2, 2, 2)), teza((0, 0, 0, 0, 0))
        self.assertEqual(w.wynik_materialu({"przebiegi": [[a], [a, b]]}), 75)
        self.assertEqual(w.wynik_materialu({"przebiegi": [[a], [{"teza": "bez punktów"}]]}), 100)
        self.assertIsNone(w.wynik_materialu({"przebiegi": []}))

    def test_srednia_wazona_slowami(self):
        self.assertEqual(z.srednia_wazona([(80, 9000), (20, 1000)]), 74)

    def test_rozdzialy_ksiazki_wchodza_osobno(self):
        r = {"score": 50, "words": 1000, "theses": [{"points": [2, 0, 0, 0, 0], "flaws": []}]}
        m = z.wyjasnienia_razem([{"explain": {"score": 50, "words": 8000, "chapters": [r] * 8}}], "x")
        self.assertEqual((m["score"], m["n"], m["words"], m["criteria"]["fakty"], m["flawed"]), (50, 1, 8000, [0, 100], 0))


if __name__ == "__main__":
    unittest.main()
