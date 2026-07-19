from argparse import ArgumentParser
from pathlib import Path
import platform
import subprocess


def text_to_speech(text: str, language: str, slow: bool, output_file: Path) -> Path:
    """Convert text into an MP3 file using Google Text-to-Speech."""
    try:
        from gtts import gTTS
    except ModuleNotFoundError as error:
        raise SystemExit(
            "gTTS is not installed. Run: pip install -r requirements.txt"
        ) from error

    speech = gTTS(text=text, lang=language, slow=slow)
    speech.save(str(output_file))
    return output_file


def play_audio(file_path: Path) -> None:
    """Open the MP3 file with the default audio player."""
    system = platform.system()

    if system == "Windows":
        subprocess.run(["cmd", "/c", "start", "", str(file_path)], check=False)
    elif system == "Darwin":
        subprocess.run(["open", str(file_path)], check=False)
    else:
        subprocess.run(["xdg-open", str(file_path)], check=False)


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(description="Convert written text into spoken MP3 audio.")
    parser.add_argument(
        "text",
        nargs="?",
        default="Welcome to GeeksforGeeks Joe!",
        help="Text to convert into speech.",
    )
    parser.add_argument(
        "-l",
        "--lang",
        default="en",
        help="Language code, such as en for English or hi for Hindi.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="welcome.mp3",
        help="Output MP3 file name.",
    )
    parser.add_argument(
        "--slow",
        action="store_true",
        help="Use slower speech speed.",
    )
    parser.add_argument(
        "--play",
        action="store_true",
        help="Play the MP3 after creating it.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    output_file = Path(args.output)
    text_to_speech(
        text=args.text,
        language=args.lang,
        slow=args.slow,
        output_file=output_file,
    )

    print(f"Audio saved to: {output_file.resolve()}")

    if args.play:
        play_audio(output_file)


if __name__ == "__main__":
    main()
