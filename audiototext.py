import whisper
from datetime import datetime
import time

current_time= datetime.now()
print(current_time) 
# time.sleep(4)
model = whisper.load_model("base")
result = model.transcribe("/home/rabindra-jar/Downloads/bad_habits.mp3",language="en")
# result = model.transcribe(
#     "/home/rabindra-jar/Downloads/chiso.mp3",
#     language="ne"
# )
output_path = "/home/rabindra-jar/Downloads/nepali.txt"
with open(output_path, "w", encoding="utf-8") as f:
    f.write(result["text"])

print(datetime.now()-current_time) 
print("Transcription saved to:", output_path)