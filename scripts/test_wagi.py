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

    def test_niesprawdzalne_czesci_scenariusza_nie_obnizaja_punktow_smialosci(self):
        tezy = [p("a", "sprawdzona", .2, scenariusz="s"), p("b", "otwarta", .4, scenariusz="s"), p("c", "chybiona", .9),
                *(p(f"n{i}", "nierozstrzygalna", None, scenariusz="s") for i in range(3))]
        self.assertAlmostEqual(z.punkty_smialosci(tezy), (.8 + .6) / 2 + .1)

    def test_udzial_niesprawdzalnych_ma_jeden_mianownik_z_tezami_otwartymi(self):
        wyp = {i: {"sourceId": "caly" if i < 10 else "probka"} for i in range(12)}
        wyniki = ["nierozstrzygalna"] * 2 + ["otwarta"] * 4 + ["sprawdzona"] * 4 + ["nierozstrzygalna", "chybiona"]
        tezy = [{**p(str(i), w, None), "statementIds": [i]} for i, w in enumerate(wyniki)]
        tezy.append({**p("x", "nierozstrzygalna", None), "statementIds": [0], "unreviewed": True})
        self.assertEqual(z.udzial_niesprawdzalnych(tezy, wyp, {"probka"}), {"n": 2, "of": 10, "share": 20})
        self.assertIsNone(z.udzial_niesprawdzalnych(tezy[:z.MIN_N - 1], wyp, {"probka"})["share"])

    def test_probki_to_materialy_ze_wszystkich_doborow_standardu(self):
        for plik in sorted((z.AN / "cykle").glob("standard-*.json")):
            cykl = z.load_json(plik)
            self.assertLessEqual(set(cykl.get("materialy") or {}), set(z.materialy_z_losu(cykl["person"])), plik.name)


if __name__ == "__main__":
    unittest.main()
