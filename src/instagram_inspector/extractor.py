"""Extrator local de metadados, legendas e transcrição de áudio do Instagram."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any


def _find_ffmpeg_dir() -> str | None:
    """Localiza o diretório do ffmpeg no PATH ou no diretório padrão do WinGet."""
    exe = shutil.which("ffmpeg")
    if exe:
        return str(Path(exe).parent)
    winget_root = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if winget_root.exists():
        for p in winget_root.rglob("ffmpeg.exe"):
            return str(p.parent)
    return None


def _build_cookie_args(
    cookies_from_browser: str | None,
    cookies_file: str | None,
) -> list[str]:
    if cookies_file:
        return ["--cookies", cookies_file]
    if cookies_from_browser:
        return ["--cookies-from-browser", cookies_from_browser]
    env_cookies = os.environ.get("IG_COOKIES_FILE")
    if env_cookies and Path(env_cookies).exists():
        return ["--cookies", env_cookies]
    return []


def _fetch_og_fallback(url: str) -> dict[str, Any] | None:
    """Fallback leve via meta tags OpenGraph para carrosséis só de imagem."""
    import html as html_lib
    import re
    import urllib.request

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
    except Exception:
        return None

    def _meta(prop: str) -> str:
        m = re.search(
            rf'<meta[^>]+(?:property|name)=["\']{re.escape(prop)}["\'][^>]+content=["\'](.*?)["\']',
            body,
            re.IGNORECASE | re.DOTALL,
        )
        if not m:
            m = re.search(
                rf'<meta[^>]+content=["\'](.*?)["\'][^>]+(?:property|name)=["\']{re.escape(prop)}["\']',
                body,
                re.IGNORECASE | re.DOTALL,
            )
        return html_lib.unescape(m.group(1)).strip() if m else ""

    og_title = _meta("og:title")
    og_desc = _meta("og:description") or _meta("description")
    if not og_title and not og_desc:
        return None

    author = ""
    m_auth = re.match(r"^(.*?)\s+no Instagram:", og_title) or re.match(r"^(.*?)\s+on Instagram:", og_title)
    if m_auth:
        author = m_auth.group(1).strip()

    caption = og_desc
    m_cap = re.search(r':\s*["“](.*)["”]\s*\.?\s*$', og_desc, re.DOTALL)
    if m_cap:
        caption = m_cap.group(1).strip()

    return {
        "id": url.split("?")[0].rstrip("/").split("/")[-1],
        "uploader": author or None,
        "title": og_title,
        "description": caption,
        "duration": None,
    }


def _run_yt_dlp_json(url: str, cookie_args: list[str]) -> dict[str, Any]:
    cmd = [
        "yt-dlp",
        "--dump-single-json",
        "--no-playlist",
        "--skip-download",
        "--ignore-no-formats-error",
        "--no-warnings",
        *cookie_args,
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode == 0 and proc.stdout.strip():
        return json.loads(proc.stdout)
    err = proc.stderr.strip() or proc.stdout.strip() or "yt-dlp failed"
    if "No video formats found" in err:
        fb = _fetch_og_fallback(url)
        if fb:
            return fb
    raise RuntimeError(err)


def _download_audio(url: str, out_dir: Path, cookie_args: list[str]) -> Path | None:
    ffmpeg_dir = _find_ffmpeg_dir()
    out_tpl = str(out_dir / "audio.%(ext)s")
    cmd = [
        "yt-dlp",
        "--no-playlist",
        "--no-warnings",
        "-x",
        "--audio-format",
        "mp3",
        "-o",
        out_tpl,
        *cookie_args,
    ]
    if ffmpeg_dir:
        cmd.extend(["--ffmpeg-location", ffmpeg_dir])
    cmd.append(url)

    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or proc.stdout.strip() or "audio download failed")

    files = list(out_dir.glob("audio.*"))
    return files[0] if files else None


def _load_audio_16k(audio_path: Path):
    """Converte áudio para WAV 16kHz mono via ffmpeg e retorna array float32."""
    import wave
    import numpy as np

    ffmpeg_dir = _find_ffmpeg_dir()
    ffmpeg_bin = str(Path(ffmpeg_dir) / "ffmpeg.exe") if ffmpeg_dir else "ffmpeg"
    wav_path = audio_path.with_suffix(".16k.wav")
    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(audio_path),
        "-ar",
        "16000",
        "-ac",
        "1",
        "-f",
        "wav",
        str(wav_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "ffmpeg wav conversion failed")

    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def _transcribe_audio(audio_path: Path, model_size: str = "small") -> dict[str, Any]:
    os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
    from faster_whisper import WhisperModel

    audio_array = _load_audio_16k(audio_path)
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments_iter, info = model.transcribe(audio_array, beam_size=5, vad_filter=True)
    segments = []
    full_parts = []
    for seg in segments_iter:
        text = seg.text.strip()
        if text:
            segments.append(
                {
                    "start": round(seg.start, 2),
                    "end": round(seg.end, 2),
                    "text": text,
                }
            )
            full_parts.append(text)
    return {
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "transcript": " ".join(full_parts),
        "segments": segments,
    }


def inspect_instagram_url(
    url: str,
    transcribe: bool = True,
    model_size: str = "small",
    cookies_from_browser: str | None = None,
    cookies_file: str | None = None,
) -> dict[str, Any]:
    """Extrai metadados, legenda e (opcionalmente) transcrição de áudio de um post/Reel."""
    cookie_args = _build_cookie_args(cookies_from_browser, cookies_file)
    meta = _run_yt_dlp_json(url, cookie_args)

    is_video = bool(meta.get("duration")) or "/reel/" in url
    result: dict[str, Any] = {
        "url": url,
        "id": meta.get("id"),
        "author": meta.get("uploader") or meta.get("channel") or meta.get("uploader_id"),
        "author_id": meta.get("uploader_id"),
        "is_video": is_video,
        "duration_seconds": meta.get("duration"),
        "title": meta.get("title"),
        "caption": meta.get("description") or "",
        "transcript": None,
        "language": None,
        "segments": [],
    }

    if transcribe and is_video:
        with tempfile.TemporaryDirectory(prefix="ig_audio_") as tmp:
            audio_path = _download_audio(url, Path(tmp), cookie_args)
            if audio_path and audio_path.exists():
                tr = _transcribe_audio(audio_path, model_size=model_size)
                result["transcript"] = tr["transcript"]
                result["language"] = tr["language"]
                result["segments"] = tr["segments"]

    return result
