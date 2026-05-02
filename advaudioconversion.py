import whisper
from datetime import datetime

current_time= datetime.now()
print(current_time) 
model = whisper.load_model("base")
audio_path = "/home/rabindra-jar/Downloads/bad_habits.mp3"
result = model.transcribe(audio_path)
output_path = "/home/rabindra-jar/Downloads/transcription.txt"

with open(output_path, "w", encoding="utf-8") as f:
    for segment in result["segments"]:
        text = segment["text"].strip()
        f.write(text + "\n")


print("Time took:", datetime.now() - current_time)
print("Saved:", output_path)