from fishaudio import FishAudio
from fishaudio.utils import play
import os
from dotenv import load_dotenv

load_dotenv()
FISH_API_KEY = os.getenv("FISH_API_KEY")
HANA_VOICE_ID = os.getenv("HANA_VOICE_ID")

client = FishAudio(api_key=FISH_API_KEY)

def Voz_Hana(conteudo):
    audio = client.tts.convert(
        text=conteudo,
        reference_id=HANA_VOICE_ID,
        model="s3-pro-free"
    )
    play(audio, use_ffmpeg=False)
    