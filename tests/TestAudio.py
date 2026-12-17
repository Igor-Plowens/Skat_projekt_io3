import unittest

from src.skat_analyzer.audio.Mowa import SpeechRecognition

class TestAudio(unittest.TestCase):
    def test_wartosci_18(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/osiemnascie.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [18])

    def test_wartosci_120(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/sto_dwadziescia.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [120])

    def test_wartosci_126(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/sto_dwadziescia_szesc.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [126])

    def test_wartosci_108(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/sto_osiem.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [108])

    def test_wartosci_132(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/sto_trzydziesci_dwa.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [132])

    def test_kilku_wartosci_pod_rzad(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/testowanie_wartosci.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, [60,66,117])


    def test_komunikatu_tak(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/tak.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, ['tak'])

    def test_komunikatu_pas(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/pas-olek.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, ['pas'])

    def test_kilku_komunikatow_pod_rzad(self):
        speech_recognizer = SpeechRecognition("data/samples/audio/testowanie.mp4")
        wartosci = []
        while True:
            pomoc = speech_recognizer.getNextWord()
            if pomoc == 'Koniec nagrania':
                break
            wartosci.append(pomoc[0])

        self.assertEqual(wartosci, ['tak', 'pas', 18])


if __name__ == '__main__':
    unittest.main()
