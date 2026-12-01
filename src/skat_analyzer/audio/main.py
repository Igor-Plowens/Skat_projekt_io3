from Mowa import *

pomoc = SpeechRecognition('../../../data/samples/audio/wino.mp4')

print(pomoc.getNextWord())
print(pomoc.getNextWord())
print(pomoc.getNextWord())
