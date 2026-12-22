
from fishaudio import FishAudio
import sounddevice as sd
import soundfile as sf
import numpy as np
import io
import os
from dotenv import load_dotenv

load_dotenv()
FISH_API_KEY = os.getenv("FISH_API_KEY")
HANA_VOICE_ID = os.getenv("HANA_VOICE_ID")

client = FishAudio(api_key=FISH_API_KEY)

def Voz_Hana(conteudo, sinais=None):
    audio = client.tts.convert(
        text=conteudo,
        reference_id=HANA_VOICE_ID,
        model="s3-pro-free"
    )

    dados, frequencia = sf.read(
        io.BytesIO(audio),
        dtype="float32"
    )

    # Fones + VB-CABLE
    saida_fones = sd.OutputStream(
        samplerate=frequencia,
        channels=dados.shape[1] if dados.ndim > 1 else 1,
        device=5
    )

    saida_cable = sd.OutputStream(
        samplerate=frequencia,
        channels=dados.shape[1] if dados.ndim > 1 else 1,
        device=6
    )

    saida_fones.start()
    saida_cable.start()
    
    if sinais:
        sinais.fala_iniciada.emit()

    try:
        bloco = 1024
        for i in range(0, len(dados), bloco):
            trecho = dados[i:i + bloco]
            saida_fones.write(trecho)
            saida_cable.write(trecho)
    finally:
        saida_fones.stop()
        saida_fones.close()
        saida_cable.stop()
        saida_cable.close()
        if sinais:
            sinais.fala_finalizada.emit()
