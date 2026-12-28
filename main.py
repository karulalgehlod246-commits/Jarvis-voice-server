
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts

app = FastAPI(title="JARVIS Voice Server")

VOICE = "hi-IN-MadhurNeural"

class SpeechRequest(BaseModel):
    text: str

@app.get("/")
async def home():
    return {"status": "JARVIS voice server online"}

@app.post("/tts")
async def make_speech(data: SpeechRequest):
    text = data.text.strip()

    if not text or len(text) > 300:
        raise HTTPException(status_code=400, detail="Invalid text")

    try:
        communicator = edge_tts.Communicate(text, VOICE)
        audio = bytearray()

        async for chunk in communicator.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])

        if not audio:
            raise Exception("No audio received")

        return Response(
            content=bytes(audio),
            media_type="audio/mpeg"
        )

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="Voice service unavailable"
        )
      
