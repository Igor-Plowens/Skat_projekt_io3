import unittest

from src.skat_analyzer.audio.Mowa import SpeechRecognition
class MyTestCase(unittest.TestCase):
    def test_poprawnej_gry_diamenty(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Normalna_gra_diamenty.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'pas','pas','diamenty'])

    def test_Null_otwarty(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Null_otwarty_blad.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [20,'pas','pas','otwarty', 'null'])

    def test_niedolozenie_do_atutu(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Niedolozenie_do_atutu.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, ['pas',18,'pas','serca'])

    def test_niedolozenie_do_koloru(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Niedolozenie_do_koloru.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'pas', 'pas','grand'])

    def test_niezgodnie_z_ruchem_zegara(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Niezgodnie_z_ruchem_zegara.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18, 'tak','pas', 'pas','wino'])

    def test_dolozenie_atutu_do_koloru(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Dolozenie_atutu_do_koloru_mimo_posiadania_tego_kol.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'pas', 'pas','żołędzie'])

    def test_otwarty_grand(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Otwarty_Grand.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'tak',20,'tak',22,'tak',24,'tak',27,'tak', 'pas',30,'tak',33,'tak',35,'tak',36,'tak',40,'tak',44,'tak',45,'tak',46,'tak','pas', 'otwarty','grand'])

    def test_ta_sama_karta_dwa_razy(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Polozenie_tej_samej_karty_dwa_razy.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'tak','pas', 'pas','wino'])

    def test_przelicytowanie(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Przelicytowanie.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'tak',20,'pas', 'pas','diamenty'])

    def test_zle_rozpoczecie(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/Zle_ropzoczeczie_po_zebraniu_lewy.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18,'pas','pas','żołędzie'])

if __name__ == '__main__':
    unittest.main()
