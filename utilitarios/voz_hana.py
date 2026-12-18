from fishaudio import FishAudio
from fishaudio.utils import play

client = FishAudio(api_key=API_KEY)

def Voz_Hana(conteudo):
    audio = client.tts.convert(
        text=conteudo,
        reference_id=HANA_VOICE_ID,
        model="s3-pro-free"
    )
    play(audio, use_ffmpeg=False)
    