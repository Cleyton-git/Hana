import inspect
from fishaudio import FishAudio
import os
from dotenv import load_dotenv

load_dotenv()

client = FishAudio(api_key=FISH_API_KEY)
print(inspect.signature(client.tts.stream_websocket))