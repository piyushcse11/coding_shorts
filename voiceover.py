import edge_tts
import asyncio
import os
import random


# -----------------------------
# Available Voices (Good Quality)
# -----------------------------
VOICES = {
    "male_india": "en-IN-PrabhatNeural",
    "female_india": "en-IN-NeerjaNeural",

    "male_us": "en-US-GuyNeural",
    "female_us": "en-US-JennyNeural",

    "male_uk": "en-GB-RyanNeural",
    "female_uk": "en-GB-SoniaNeural"
}


# Default voice
DEFAULT_VOICE = VOICES["male_india"]


async def _gen(text, output, voice, rate, pitch):
    communicate = edge_tts.Communicate(
        text=text,
        voice=voice,
        rate=rate,
        pitch=pitch
    )
    await communicate.save(output)


def generate_voice(
    text,
    output="assets/voice.wav",
    voice_name=None,
    rate="+0%",
    pitch="+0Hz",
    random_voice=False
):
    """
    Generates voice audio using Microsoft Edge TTS

    voice_name: key from VOICES dict (example: "female_india")
    random_voice: if True, picks random voice automatically
    """

    os.makedirs("assets", exist_ok=True)

    # choose voice
    if random_voice:
        voice = random.choice(list(VOICES.values()))
    elif voice_name and voice_name in VOICES:
        voice = VOICES[voice_name]
    else:
        voice = DEFAULT_VOICE

    asyncio.run(_gen(text, output, voice, rate, pitch))

    return output
