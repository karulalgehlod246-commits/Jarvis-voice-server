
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
