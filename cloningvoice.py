from TTS.api import TTS

tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

with open("text.txt", "r") as f:
    text = f.read()

tts.tts_to_file(
    text=text,
    speaker_wav="target_voice.wav",  # sample of the person’s voice
    language="en",
    file_path="output.wav"
)