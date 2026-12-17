import json
import wave

from vosk import Model, KaldiRecognizer, SetLogLevel
from moviepy import VideoFileClip

SetLogLevel(-1)

class SpeechRecognition:
    AKCEPTOWALNE_SLOWA = ['tak','pas', 'z ręki', 'otwarty', 'krawiec', 'biały', 'serca', 'diamenty', 'żołędzie', 'wino']
    AKCEPTOWALNE_SLOWA_ANGIELSKIE = ['grand', 'null']

    SLOWNIK_LICYTACJI = {
        "osiemnaście": 18,
        "dwadzieścia": 20,
        "dwadzieścia dwa": 22,
        "dwadzieścia trzy": 23,
        "dwadzieścia cztery": 24,
        "dwadzieścia siedem": 27,
        "trzydzieści": 30,
        "trzydzieści trzy": 33,
        "trzydzieści pięć": 35,
        "trzydzieści sześć": 36,
        "czterdzieści": 40,
        "czterdzieści cztery": 44,
        "czterdzieści pięć": 45,
        "czterdzieści sześć": 46,
        "czterdzieści osiem": 48,
        "pięćdziesiąt": 50,
        "pięćdziesiąt cztery": 54,
        "pięćdziesiąt pięć": 55,
        "pięćdziesiąt dziewięć": 59,
        "sześćdziesiąt": 60,
        "sześćdziesiąt trzy": 63,
        "sześćdziesiąt sześć": 66,
        "siedemdziesiąt": 70,
        "siedemdziesiąt dwa": 72,
        "siedemdziesiąt siedem": 77,
        "osiemdziesiąt": 80,
        "osiemdziesiąt jeden": 81,
        "osiemdziesiąt cztery": 84,
        "osiemdziesiąt osiem": 88,
        "dziewięćdziesiąt": 90,
        "dziewięćdziesiąt sześć": 96,
        "dziewięćdziesiąt dziewięć": 99,
        "sto": 100,
        "sto osiem": 108,
        "sto dziesięć": 110,
        "sto siedemnaście": 117,
        "sto dwadzieścia": 120,
        "sto dwadzieścia jeden": 121,
        "sto dwadzieścia sześć": 126,
        "sto trzydzieści": 130,
        "sto trzydzieści dwa": 132,
        "sto trzydzieści pięć": 135,
        "sto czterdzieści": 140,
        "sto czterdzieści trzy": 143,
        "sto czterdzieści cztery": 144,
        "sto pięćdziesiąt": 150,
        "sto pięćdziesiąt trzy": 153,
        "sto pięćdziesiąt cztery": 154,
        "sto pięćdziesiąt sześć": 156,
        "sto sześćdziesiąt": 160,
        "sto sześćdziesiąt dwa": 162,
        "sto sześćdziesiąt pięć": 165,
        "sto sześćdziesiąt osiem": 168,
        "sto siedemdziesiąt": 170,
        "sto siedemdziesiąt sześć": 176,
        "sto osiemdziesiąt": 180,
        "sto osiemdziesiąt siedem": 187,
        "sto dziewięćdziesiąt dwa": 192,
        "sto dziewięćdziesiąt osiem": 198,
        "dwieście cztery": 204,
        "dwieście szesnaście": 216,
        "dwieście czterdzieści": 240,
        "dwieście sześćdziesiąt cztery": 264
    }

    def __init__(self, video_path):
        video = VideoFileClip(video_path)
        video.audio.write_audiofile("data/samples/audio/nagranie.wav", fps=16000, nbytes=2, codec="pcm_s16le", ffmpeg_params=['-ac','1'], logger=None)
        video.close()
        wf = wave.open("data/samples/audio/nagranie.wav", "rb")
        if wf.getnchannels() != 1 or wf.getsampwidth() != 2 or wf.getcomptype() != "NONE":
            print("Błąd: Plik audio musi być w formacie WAV mono PCM 16-bit.")
            exit(1)
        self.audio = wf
        model_pl = Model('data/samples/audio/vosk-model-small-pl-0.22')
        model_en = Model('data/samples/audio/vosk-model-small-en-us-0.15')
        self.recognizer_pl = KaldiRecognizer(model_pl, wf.getframerate())
        self.recognizer_en = KaldiRecognizer(model_en, wf.getframerate())

        self.recognizer_en.SetWords(True)
        self.recognizer_pl.SetWords(True)

    def getNextWord(self):
        while True:
            data = self.audio.readframes(4000)
            if len(data) == 0:
                break

            if self.recognizer_pl.AcceptWaveform(data):
                res = json.loads(self.recognizer_pl.Result())
                print(res.get('text', ''))
                if res.get('text','') in self.AKCEPTOWALNE_SLOWA:
                    return [res.get('text', ''),res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]
                elif res.get('text','') in self.SLOWNIK_LICYTACJI.keys():
                    return [self.SLOWNIK_LICYTACJI[res.get('text', '')],res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]

            if self.recognizer_en.AcceptWaveform(data):
                res = json.loads(self.recognizer_en.Result())
                print(res.get('text', ''))
                if res.get('text','') in self.AKCEPTOWALNE_SLOWA_ANGIELSKIE:
                    return [res.get('text', ''),res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]


        res = json.loads(self.recognizer_pl.FinalResult())
        print(res.get('text', ''))
        if res.get('text', '') in self.AKCEPTOWALNE_SLOWA:
            return [res.get('text', ''),res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]
        elif res.get('text', '') in self.SLOWNIK_LICYTACJI.keys():
            return [self.SLOWNIK_LICYTACJI[res.get('text', '')],res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]

        res = json.loads(self.recognizer_en.FinalResult())
        print(res.get('text', ''))
        if res.get('text', '') in self.AKCEPTOWALNE_SLOWA_ANGIELSKIE:
            return [res.get('text', ''),res.get('result', [])[0]['start'], res.get('result', [])[0]['end']]

        return 'Koniec nagrania'