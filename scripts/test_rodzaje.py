"""python3 scripts/test_rodzaje.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import zbuduj as z  # noqa: E402


class Rodzaje(unittest.TestCase):
    def test_nierozstrzygalne(self):
        self.assertEqual(z.ustal_rodzaj("Jeżeli X, to Y", "nierozstrzygalna", []), "warunkowa")
        self.assertEqual(z.ustal_rodzaj("Coś się wydarzy", "nierozstrzygalna", [{"type": "warunkowa"}]), "warunkowa")
        self.assertEqual(z.ustal_rodzaj("To może się zmienić", "nierozstrzygalna", [{"type": "prognoza"}]), "mozliwosc")
        self.assertEqual(z.ustal_rodzaj("Opis zdarzeń", "nierozstrzygalna", [{"type": "scenariusz"}]), "mozliwosc")
        self.assertEqual(z.ustal_rodzaj("Zjawisko trwa", "nierozstrzygalna", [{"type": "prognoza"}]), "prognoza")

    def test_rozstrzygniete_i_otwarte(self):
        self.assertEqual(z.ustal_rodzaj("Teza", "sprawdzona", [{"type": "warunkowa"}]), "warunkowa")
        self.assertEqual(z.ustal_rodzaj("Teza", "otwarta", [{"type": "prognoza"}]), "prognoza")


if __name__ == "__main__":
    unittest.main()
