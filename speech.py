"""Text-to-speech backed by Microsoft Edge voices (free, no API key)."""

import asyncio
from pathlib import Path

import edge_tts

# Voices offered in the UI. Keys are what the browser sends.
VOICES = {
    "aria": ("en-US-AriaNeural", "English (US) - Aria"),
    "guy": ("en-US-GuyNeural", "English (US) - Guy"),
    "sonia": ("en-GB-SoniaNeural", "English (UK) - Sonia"),
    "neerja": ("en-IN-NeerjaNeural", "English (India) - Neerja"),
    "prabhat": ("en-IN-PrabhatNeural", "English (India) - Prabhat"),
    "swara": ("hi-IN-SwaraNeural", "Hindi - Swara"),
    "sapna": ("kn-IN-SapnaNeural", "Kannada - Sapna"),
    "pallavi": ("ta-IN-PallaviNeural", "Tamil - Pallavi"),
    "shruti": ("te-IN-ShrutiNeural", "Telugu - Shruti"),
}

DEFAULT_VOICE = "aria"


def resolve_voice(key: str) -> str:
    """Map a UI voice key to an Edge voice name, falling back to the default."""
    return VOICES.get(key, VOICES[DEFAULT_VOICE])[0]


async def _synthesize(chunks: list[str], voice: str, rate: str, output_file: Path) -> None:
    """Stream every chunk into one MP3 by appending the encoded audio frames."""
    with output_file.open("wb") as handle:
        for chunk in chunks:
            communicate = edge_tts.Communicate(chunk, voice, rate=rate)
            async for item in communicate.stream():
                if item["type"] == "audio":
                    handle.write(item["data"])


def build_mp3(chunks: list[str], voice_key: str, slow: bool, output_file: Path) -> None:
    """Convert text chunks into a single MP3 file."""
    asyncio.run(
        _synthesize(
            chunks=chunks,
            voice=resolve_voice(voice_key),
            rate="-25%" if slow else "+0%",
            output_file=output_file,
        )
    )
