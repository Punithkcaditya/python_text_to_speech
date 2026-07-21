---
title: Notes To Audio
emoji: 🎧
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

# Notes To Audio

Paste answers from Claude or ChatGPT, get a single MP3 to listen to while revising.

There are two ways to use this project:

- **Web UI** (`web_app.py`) - paste text in the browser, get one MP3. This is the main way.
- **Command line** (`chat_to_audio.py`) - convert a text file into MP3 parts.

## Install

This project uses a virtual environment in `.venv`. Create it once:

```powershell
cd D:\july18\python_text_to_speech
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Web UI

Double click `start.bat`, or run:

```powershell
.venv\Scripts\python.exe web_app.py
```

Plain `python web_app.py` only works if the virtual environment is active
(`.venv\Scripts\Activate.ps1`). Otherwise you get `ModuleNotFoundError: No module named 'flask'`,
because Flask is installed inside `.venv` and not in the system Python.

Open <http://127.0.0.1:5000>, paste your notes, pick a voice, click **Generate audio**
(or press Ctrl+Enter). You can play the result in the page or download it.

Long notes are split into chunks internally to keep each request small, then merged back
into one continuous MP3 so there is only a single file to listen to.

Files are also saved into `audio_output` with a timestamp, so nothing gets overwritten.

## Voices

Speech uses Microsoft Edge voices through `edge-tts`: free, no API key, and more natural
than the older gTTS voices. Available voices are listed in `speech.py` - add more by
putting extra entries in the `VOICES` dictionary.

## Command line

```bash
python chat_to_audio.py notes.txt --name react_python_interview
```

This still uses gTTS and writes numbered parts into `audio_output`:

```text
interview_notes_part_01.mp3
interview_notes_part_02.mp3
```

Options: `--slow`, `--lang hi`, `--skip-code`, `--max-chars`.

By default everything is read aloud, including text inside code blocks, so pasted
diagrams and flows are not lost. Diagram-drawing glyphs (arrows, box lines, bullets)
are stripped so they do not get mispronounced or skipped. Pass `--skip-code` (or tick
"Skip code blocks" in the web UI) to drop fenced code blocks entirely instead.

## Hosting

The app is packaged for container hosting with the included `Dockerfile`.

Environment variables:

| Variable       | Purpose                                                    |
| -------------- | ---------------------------------------------------------- |
| `PORT`         | Port to listen on. Defaults to 5000 locally, 7860 in Docker |
| `APP_PASSWORD` | If set, the whole app requires this password to open        |
| `OUTPUT_DIR`   | Where MP3 files are written                                 |

Leaving `APP_PASSWORD` unset (the local default) leaves the app open with no login.
Always set it when hosting somewhere reachable from the internet.

## Files

- `web_app.py`: Flask web UI
- `speech.py`: edge-tts voices and MP3 generation
- `chat_to_audio.py`: command line script, and the text cleaning and chunking logic
- `templates/index.html`: the web page
- `audio_output`: generated MP3 files
- `Dockerfile`: for hosting
