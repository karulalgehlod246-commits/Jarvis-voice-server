
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
import edge_tts
from fastapi.responses import HTMLResponse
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
        communicator = edge_tts.Communicate(
    text,
    VOICE,
    rate="-12%",
    pitch="-18Hz",
    volume="+0%"
        )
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
@app.get("/listen", response_class=HTMLResponse)
async def listen():
    return """
    <!DOCTYPE html>
    <html>
    <head>
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>JARVIS Audio Player</title>
    </head>
    <body style="background:#101820;color:white;text-align:center;font-family:Arial;padding:30px">
      <h1>J.A.R.V.I.S</h1>
      <p>Hindi Male Voice</p>
      <button onclick="playVoice()" style="padding:15px;font-size:18px">
        PLAY JARVIS VOICE
      </button>
      <p id="status">System Ready</p>
      <audio id="player" controls></audio>

      <script>
        async function playVoice() {
          const status = document.getElementById("status");
          status.innerText = "Generating voice...";
          try {
            const response = await fetch("/tts", {
              method: "POST",
              headers: {"Content-Type": "application/json"},
              body: JSON.stringify({
                text: "नमस्कार सर, मैं जार्विस हूँ। आपका सिस्टम तैयार है।"
              })
            });

            if (!response.ok) throw new Error("Voice server error");

            const blob = await response.blob();
            const url = URL.createObjectURL(blob);
            const player = document.getElementById("player");
            player.src = url;
            await player.play();
            status.innerText = "JARVIS is speaking";
          } catch (error) {
            status.innerText = "Error: " + error.message;
          }
        }
      </script>
    </body>
    </html>
    """   
    
import os
import json
import asyncio
import urllib.request
import urllib.error


class ChatRequest(BaseModel):
    message: str


def ask_ai_provider(url, api_key, model, message):
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": "You are JARVIS, a helpful personal AI assistant. Reply clearly in the user's language."
            },
            {
                "role": "user",
                "content": message
            }
        ]
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=45) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["choices"][0]["message"]["content"]


@app.post("/chat")
async def chat(data: ChatRequest):

    message = data.message.strip()

    if not message or len(message) > 4000:
        raise HTTPException(
            status_code=400,
            detail="Message must be between 1 and 4000 characters"
        )

    providers = [
        {
            "name": "Groq",
            "url": "https://api.groq.com/openai/v1/chat/completions",
            "key": os.getenv("GROQ_API_KEY"),
            "model": os.getenv("GROQ_MODEL")
        },
        {
            "name": "OpenRouter",
            "url": "https://openrouter.ai/api/v1/chat/completions",
            "key": os.getenv("OPENROUTER_API_KEY"),
            "model": os.getenv("OPENROUTER_MODEL")
        }
    ]

    for provider in providers:
        if not provider["key"] or not provider["model"]:
            continue

        try:
            answer = await asyncio.to_thread(
                ask_ai_provider,
                provider["url"],
                provider["key"],
                provider["model"],
                message
            )

            return {
                "status": "success",
                "provider": provider["name"],
                "reply": answer
            }

        except Exception:
            continue

    raise HTTPException(
        status_code=503,
        detail="No AI provider available. Check provider configuration."
    )
    
