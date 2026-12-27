"""python3 -m unittest scripts/test_wagi.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zbuduj as z  # noqa: E402


def p(i, wynik, prior, ranga=None, scenariusz=None):
    return {"id": i, "outcome": wynik, "prior": prior, **({} if ranga is None else {"rank": ranga}), **({"scenario": {"id": scenariusz}} if scenariusz else {})}


class Wagi(unittest.TestCase):
    def test_ranga_mnozy_wage_rozstrzygniecia(self):
        u = z.scored_units([p("a", "sprawdzona", .5, 2), p("b", "chybiona", .5, 0), p("c", "kierunek-zgodny", .5, 2), p("d", "sprawdzona", .5)])
        self.assertEqual([x[0][2] for x in u], [2, .5, 1, 1])

    def test_glowna_teza_liczy_sie_cztery_razy_mocniej_niz_dygresja(self):
        self.assertAlmostEqual(z.advantage(z.scored_units([p("a", "sprawdzona", .5, 2), p("b", "chybiona", .5, 0)]))[0], (2 * .5 - .5 * .5) / 2.5)

    def test_bez_rang_wynik_jak_dawniej(self):
        tezy = [p("a", "sprawdzona", .5, 2), p("b", "chybiona", .5, 0)]
        self.assertEqual(z.advantage(z.scored_units(tezy, rowno=True))[0], 0)

    def test_scenariusz_wazy_tyle_co_jedna_teza(self):
        u = z.scored_units([p("a", "sprawdzona", .5, 2, "s"), p("b", "sprawdzona", .5, 2, "s")])
        self.assertEqual((len(u), sum(x[2] for x in u[0])), (1, 2))


if __name__ == "__main__":
    unittest.main()
