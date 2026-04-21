import os
import time
import uuid
import whisper
import requests
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import FileResponse
from TTS.api import TTS
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure folders exist
os.makedirs("temp", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

# Load models once
whisper_model = whisper.load_model("base")
tts = TTS(model_name="tts_models/en/ljspeech/glow-tts")

OLLAMA_URL = "http://localhost:11434/api/generate"

conversation_history = []

@app.get("/")
def home():
    return {"message": "AI English Coach API is running. Go to /docs"}

# FIXED LLM FUNCTION
def ask_llm(text):
    conversation_history.append(f"User: {text}")

    base_instruction = """
You are an English speaking coach.

For the user input:
1. Correct the sentence
2. Explain the mistake simply
3. Reply naturally to continue conversation

Format:
Correction:
Explanation:
Reply:
"""

    history = "\n".join(conversation_history[-6:])

    prompt = base_instruction + "\n" + history + "\nAI:"

    response = requests.post(OLLAMA_URL, json={
        "model": "mistral",
        "prompt": prompt,
        "stream": False
    })

    reply = response.json()["response"]
    conversation_history.append(f"AI: {reply}")

    return reply

# Extract only reply for TTS
def extract_reply(text):
    if "Reply:" in text:
        return text.split("Reply:")[-1].strip()
    return text

@app.get("/audio/{filename}")
def get_audio(filename: str):
    return FileResponse(f"outputs/{filename}", media_type="audio/wav")

@app.post("/talk")
async def talk(file: UploadFile = File(...)):
    # Save audio
    temp_filename = f"temp/{uuid.uuid4()}.wav"
    with open(temp_filename, "wb") as f:
        f.write(await file.read())

    # 1. Speech-to-text
    result = whisper_model.transcribe(temp_filename)
    user_text = result["text"]
    print("User said:", user_text)

    # 2. LLM
    llm_output = ask_llm(user_text)

    # 3. Extract reply
    reply_text = extract_reply(llm_output)
    print("Reply:", reply_text)

    # 4. Text-to-speech
    output_audio = f"outputs/{uuid.uuid4()}.wav"
    tts.tts_to_file(text=reply_text, file_path=output_audio)

    filename = output_audio.split("/")[-1]
    # Ensure file is ready
    for _ in range(10):
        if os.path.exists(output_audio) and os.path.getsize(output_audio) > 1000:
            break
        time.sleep(0.2)

    print("Audio size:", os.path.getsize(output_audio))

    filename = output_audio.split("/")[-1]

    return JSONResponse({
        "user_text": user_text,
        "llm_output": llm_output,
        "reply": reply_text,
        "audio_url": f"http://127.0.0.1:8000/audio/{filename}"
        })

#     return JSONResponse({
#     "user_text": user_text,
#     "llm_output": llm_output,
#     "reply": reply_text,
#     "audio_file": output_audio
# })
    # return FileResponse(
    #     output_audio,
    #     media_type="audio/wav",
    #     filename="response.wav",
    #     headers={
    #         "Cache-Control": "no-cache, no-store, must-revalidate"
    #     }
    # )

