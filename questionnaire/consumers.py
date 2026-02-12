import json

from .response_generation.response_generation import generate_response ### <-- To be removed

from io import BytesIO
from channels.generic.websocket import AsyncWebsocketConsumer
from .services_call import call_whisper_service, llm_generate
from .services_call import process_reply
from .vad import check_sound

import os
import tempfile
import wave

class ChatConsumer(AsyncWebsocketConsumer):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.filename = None
        self.initial = True
        self.header = None
        self.frames = []

    async def connect(self):
        await self.accept()

    async def disconnect(self, close_code):
        pass

    async def receive(self, text_data=None, bytes_data=None):
        if bytes_data:
            try:
                voice = check_sound(bytes_data)

                bytes_audio = BytesIO(bytes_data)
                fd, path = tempfile.mkstemp(suffix=".wav")
                os.chmod(path, 0o644)
                self.filename = path
                os.close(fd)  # close file immediately - prevents reading issues

                with wave.open(bytes_audio, "rb") as audio_file:
                    if self.initial and voice:
                        self.header = audio_file.getparams() 
                        self.initial = False

                    chunk_frames = audio_file.readframes(audio_file.getnframes())
                    self.frames.append(chunk_frames)

                if not voice and not self.initial:
                    with wave.open(self.filename, "wb") as out_file:
                        out_file.setparams(self.header)
                        for frames in self.frames:
                            out_file.writeframes(frames)
                        
                    self.frames = []
                    self.header = None
                    self.initial = True
                    await self.send(text_data=json.dumps({"type": "turn_off", "message": ""}))
                    
                    transcription = await call_whisper_service(self.filename) # Calls transcription microservice
                    await self.send(text_data=json.dumps({"type": "transcription", "message": transcription}))

                    llm_response = await llm_generate(transcription) # Calls LLM microservice
                    await process_reply(llm_response, self.send)
            finally:
                if self.filename and os.path.exists(self.filename):
                    os.remove(self.filename)

