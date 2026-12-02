from Mowa import *

pomoc = SpeechRecognition('../../../data/samples/audio/osiemnascie.mp4')

print(pomoc.getNextWord())
print(pomoc.getNextWord())
print(pomoc.getNextWord())
