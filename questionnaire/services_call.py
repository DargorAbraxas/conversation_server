import httpx
import json
import re
from django.conf import settings
from io import BytesIO
from pydub import AudioSegment

# Global client to shave some ms in latency
client = httpx.AsyncClient(timeout=None)

# Speech to text
async def call_whisper_service(filename: str) -> str:
    response = await client.post(
        settings.TRANSCRIPTION_SERVICE["URL"],
        json={"filename": filename}
    )
    return response.json()["text"]

# LLM generation
async def load_llm_model(model_path: str) -> str:
    response = await client.post(
        settings.LLM_SERVICE["LOAD_URL"],
        json={"model_name": model_path}
        
    )
    response.raise_for_status()
    return response.json

async def llm_generate(transcription: str) -> str:
    generation = await client.post(
        settings.LLM_SERVICE["GENERATE_URL"],
        json={
            "prompt": transcription,
            "max_new_tokens": settings.LLM_SERVICE["MAX_NEW_TOKENS"]
        }
    )
    generation.raise_for_status()
    return generation.json()["text"]

# Text to speech
async def call_tts(sentence: str) -> str:
    response = await client.post(
        settings.TTS_SERVICE["URL"], 
        json={"sentence": sentence}
    )
    return response.content

async def process_reply(text, send_fn):
    sentences = re.split(r'(?<=[.!?])\s+', text)
    for sentence in sentences:
        audio_response = await call_tts(sentence)  ## Wav bytes

        # Send sentence
        await send_fn(text_data=json.dumps({
            "type": "response",
            "turn_end": False,
            "message": sentence
        }))

        # Send audio
        sound = AudioSegment.from_wav(BytesIO(audio_response))
        memory_buff = BytesIO()
        sound.export(memory_buff, format="mp3")

        await send_fn(bytes_data=memory_buff.getvalue())
