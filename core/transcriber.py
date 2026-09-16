from dotenv import load_dotenv
import whisper
import os
import torch
import requests

load_dotenv()

SARVAM_PIECE_SECONDS = 25

DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
SARVAM_STT_TRANSLATE_URL = "https://api.sarvam.ai/speech-to-text-translate"

_model = None


def get_whisper_model_name():
    return os.getenv("WHISPER_MODEL", "base")


def get_sarvam_api_key():
    return os.getenv("SARVAM_API_KEY")


def get_sarvam_model():
    return os.getenv("SARVAM_STT_MODEL", "saaras:v2.5")


def load_model():
    global _model
    if _model is None:
        model_name = get_whisper_model_name()
        if DEVICE == "cpu" and model_name.startswith("large"):
            print(f"Notice: 'large' Whisper model on CPU is too heavy. Overriding to 'base' model for speed.")
            model_name = "base"
        print(f"Loading Whisper model: {model_name} on {DEVICE} ...")
        try:
            _model = whisper.load_model(model_name, device=DEVICE)
        except Exception as e:
            print(f"Notice: Failed to load Whisper model '{model_name}': {e}")
            print("Falling back to 'base' Whisper model...")
            _model = whisper.load_model("base", device=DEVICE)
        print("Whisper model loaded successfully.")
    return _model


def transcribe_chunk_whisper(chunk_path: str, task: str = "transcribe") -> str:
    model = load_model()
    result = model.transcribe(
        chunk_path,
        task=task,
        temperature=0,
        condition_on_previous_text=False,
        no_speech_threshold=0.6,
    )
    return result["text"]


def _send_to_sarvam(piece_path: str) -> str:
    """Send one ≤30s WAV file to Sarvam and return the English transcript."""
    api_key = get_sarvam_api_key()
    if not api_key:
        raise RuntimeError("SARVAM_API_KEY is not set in environment / .env")

    headers = {"api-subscription-key": api_key}

    with open(piece_path, "rb") as f:
        files = {"file": (os.path.basename(piece_path), f, "audio/wav")}
        data = {"model": get_sarvam_model(), "with_diarization": "false"}
        response = requests.post(
            SARVAM_STT_TRANSLATE_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=120,
        )

    if not response.ok:
        print(f"\n❌ Sarvam returned {response.status_code}: {response.text}\n")
        response.raise_for_status()

    return response.json().get("transcript", "")


def transcribe_chunk_sarvam(chunk_path: str) -> str:
    """
    Sarvam sync API only accepts ≤30s audio. We split this chunk into
    25-second pieces, send each in parallel, and join the transcripts.
    Falls back to local Whisper if Sarvam API key is missing or fails.
    """
    api_key = get_sarvam_api_key()
    if not api_key:
        print("⚠️ SARVAM_API_KEY missing in .env. Falling back to Whisper translation...")
        return transcribe_chunk_whisper(chunk_path, task="translate")

    # Use ffmpeg CLI to split into SARVAM_PIECE_SECONDS segments (avoids pydub/pyaudioop)
    import shutil
    import subprocess
    from concurrent.futures import ThreadPoolExecutor

    ffmpeg_cmd = shutil.which("ffmpeg")
    if not ffmpeg_cmd:
        raise RuntimeError("ffmpeg not found on PATH. Install ffmpeg or add it to PATH.")

    out_pattern = f"{chunk_path}_sv_%03d.wav"
    seconds = SARVAM_PIECE_SECONDS
    cmd = [
        ffmpeg_cmd,
        "-y",
        "-i",
        chunk_path,
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "segment",
        "-segment_time",
        str(seconds),
        "-reset_timestamps",
        "1",
        out_pattern,
    ]
    subprocess.run(cmd, check=True)

    # Collect generated pieces
    pieces = []
    i = 0
    while True:
        piece_path = out_pattern % i
        if not os.path.exists(piece_path):
            break
        pieces.append((i, piece_path))
        i += 1

    if not pieces:
        return ""

    def process_piece(idx_path):
        idx, piece_path = idx_path
        try:
            print(f"  → Sarvam piece {idx + 1}/{len(pieces)} ...")
            return _send_to_sarvam(piece_path)
        except Exception as e:
            print(f"⚠️ Sarvam piece {idx + 1} failed: {e}. Using Whisper fallback...")
            return transcribe_chunk_whisper(piece_path, task="translate")
        finally:
            try:
                os.remove(piece_path)
            except Exception:
                pass

    with ThreadPoolExecutor(max_workers=min(4, len(pieces))) as executor:
        results = list(executor.map(process_piece, pieces))

    full_text = " ".join([r for r in results if r])
    return full_text.strip()



def transcribe_chunk(chunk_path: str, language: str = "english") -> str:
    """
    Route one chunk to Whisper or Sarvam depending on language choice.
    - english  → Whisper (local model)
    - hinglish → Sarvam (translates to English while transcribing)
    """
    if language.lower() == "hinglish":
        return transcribe_chunk_sarvam(chunk_path)
    return transcribe_chunk_whisper(chunk_path)


def transcribe_all(chunks: list, language: str = "english") -> str:
    full_transcript = ""

    engine = "Sarvam AI" if language.lower() == "hinglish" else "Whisper"
    print(f"Using {engine} for transcription.")

    for i, chunk in enumerate(chunks):
        print(f"Transcribing chunk {i + 1}/{len(chunks)}...")
        text = transcribe_chunk(chunk, language=language)
        full_transcript += text + " "

    print("Transcription complete.")
    return full_transcript.strip()