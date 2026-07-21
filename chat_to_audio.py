from argparse import ArgumentParser
from pathlib import Path
import re


# Glyphs used to draw flow diagrams and arrows. They read badly aloud (or get
# skipped by the TTS engine), so strip them but keep the words around them.
#   arrows U+2190-21FF, box drawing U+2500-257F, block/shape U+2580-25FF
_DIAGRAM_CHARS = re.compile(r"[←-⇿─-╿▀-◿]")


def clean_chatgpt_text(raw_text: str, skip_code: bool = False) -> str:
    """Make copied ChatGPT/Claude notes sound better when read aloud."""
    text = raw_text.replace("\r\n", "\n")

    if skip_code:
        # Opt-in: drop fenced blocks entirely, for people pasting real code.
        text = re.sub(r"```.*?```", " Code example skipped. ", text, flags=re.DOTALL)
    else:
        # Default: keep what is inside the fences, just remove the ``` markers,
        # so diagrams and flows pasted in code blocks still get read aloud.
        text = re.sub(r"```[^\n`]*\n?", "", text)
        text = text.replace("```", "")

    # Drop diagram glyphs, then collapse ascii dash/underscore rules like ---- .
    text = _DIAGRAM_CHARS.sub(" ", text)
    text = re.sub(r"[-_]{2,}", " ", text)
    # Remove ascii pipes used as flow connectors (a lone "|"), but keep "a|b".
    text = re.sub(r"(?m)(^|(?<=\s))\|(?=\s|$)", " ", text)

    replacements = {
        "**": "",
        "__": "",
        "*": "",
        "`": "",
        "#": "",
        "•": "",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    # Remove list-marker hyphens at the start of a line, but keep hyphens inside
    # words like "auth-service" or "well-known".
    text = re.sub(r"(?m)^[ \t]*-[ \t]+", "", text)

    text = re.sub(r"\bQ\s*[:.-]", "Question: ", text, flags=re.IGNORECASE)
    text = re.sub(r"\bA\s*[:.-]", "Answer: ", text, flags=re.IGNORECASE)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]+", " ", text)

    return text.strip()


def split_text(text: str, max_chars: int) -> list[str]:
    """Split long notes into MP3-sized chunks without cutting mid-paragraph."""
    paragraphs = [part.strip() for part in text.split("\n\n") if part.strip()]
    chunks: list[str] = []
    current = ""

    for paragraph in paragraphs:
        if len(paragraph) > max_chars:
            sentences = re.split(r"(?<=[.!?])\s+", paragraph)
            for sentence in sentences:
                current = add_piece(chunks, current, sentence, max_chars)
        else:
            current = add_piece(chunks, current, paragraph, max_chars)

    if current.strip():
        chunks.append(current.strip())

    return chunks


def add_piece(chunks: list[str], current: str, piece: str, max_chars: int) -> str:
    if not current:
        return piece

    candidate = f"{current}\n\n{piece}"
    if len(candidate) <= max_chars:
        return candidate

    chunks.append(current.strip())
    return piece


def make_audio_files(chunks: list[str], output_dir: Path, base_name: str, language: str, slow: bool) -> list[Path]:
    try:
        from gtts import gTTS
    except ModuleNotFoundError as error:
        raise SystemExit("gTTS is not installed. Run: pip install -r requirements.txt") from error

    output_dir.mkdir(parents=True, exist_ok=True)
    created_files: list[Path] = []

    for index, chunk in enumerate(chunks, start=1):
        file_path = output_dir / f"{base_name}_part_{index:02}.mp3"
        tts = gTTS(text=chunk, lang=language, slow=slow)
        tts.save(str(file_path))
        created_files.append(file_path)
        print(f"Created: {file_path}")

    return created_files


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(description="Convert ChatGPT interview notes into MP3 study audio.")
    parser.add_argument(
        "input_file",
        nargs="?",
        default="notes.txt",
        help="Text or markdown file copied from ChatGPT.",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        default="audio_output",
        help="Folder where MP3 files will be saved.",
    )
    parser.add_argument(
        "-n",
        "--name",
        default="interview_notes",
        help="Base name for generated MP3 files.",
    )
    parser.add_argument(
        "-l",
        "--lang",
        default="en",
        help="Language code, such as en for English or hi for Hindi.",
    )
    parser.add_argument("--slow", action="store_true", help="Use slower speech speed.")
    parser.add_argument(
        "--skip-code",
        action="store_true",
        help="Skip code blocks instead of reading their contents aloud.",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=3500,
        help="Maximum characters per MP3 part.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()
    input_path = Path(args.input_file)

    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    raw_text = input_path.read_text(encoding="utf-8")
    cleaned_text = clean_chatgpt_text(raw_text, skip_code=args.skip_code)

    if not cleaned_text:
        raise SystemExit("No readable text found in the input file.")

    chunks = split_text(cleaned_text, max_chars=args.max_chars)
    files = make_audio_files(
        chunks=chunks,
        output_dir=Path(args.output_dir),
        base_name=args.name,
        language=args.lang,
        slow=args.slow,
    )

    print(f"\nDone. Created {len(files)} MP3 file(s) in {Path(args.output_dir).resolve()}")


if __name__ == "__main__":
    main()
