import os
import uuid
import whisper
import requests
from fastapi import FastAPI, UploadFile, File
from TTS.api import TTS
from utility import parse_llm_output

app = FastAPI()

# Load models once (important)
whisper_model = whisper.load_model("base")
tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")

OLLAMA_URL = "http://localhost:11434/api/generate"

@app.get("/")
def home():
    return {"message": "AI English Coach API is running. Please add /docs in url"}



def ask_llm(text):
    prompt = f"""
You are an English speaking coach.

User said: "{text}"

1. Correct the sentence
2. Explain the mistake simply
3. Reply naturally to continue conversation

Format:
Correction:
Explanation:
Reply:
"""
    response = requests.post(OLLAMA_URL, json={
        "model": "mistral",
        "prompt": prompt,
        "stream": False
    })
    return response.json()["response"]

@app.post("/talk")
async def talk(file: UploadFile = File(...)):
    # Save uploaded audio
    temp_filename = f"temp/{uuid.uuid4()}.wav"
    with open(temp_filename, "wb") as f:
        f.write(await file.read())

    # 1. Speech to text
    result = whisper_model.transcribe(temp_filename)
    user_text = result["text"]

    # 2. LLM processing
    llm_output = ask_llm(user_text)

    parsed = parse_llm_output(llm_output)

    # Extract reply (basic parsing)
    reply_text = llm_output.split("Reply:")[-1].strip()

    # 3. Text to speech
    output_audio = f"outputs/{uuid.uuid4()}.wav"
    tts.tts_to_file(text=reply_text, file_path=output_audio)

    return {
        "user_text": user_text,
        "correction": parsed["correction"],
        "explanation": parsed["explanation"],
        "reply": parsed["reply"],
        "audio_file": output_audio
    }