# Instagram Inspector (CLI & MCP Server)

Local, **zero-cost** CLI and **Model Context Protocol (MCP)** server that extracts captions, metadata, and **offline audio transcriptions** from public media links using `yt-dlp`, `ffmpeg`, and `faster-whisper`.

Built by **Alcateia Tecnologia** to replace slow, token-heavy browser screenshot loops with pure, structured text output for AI agents.

---

## Architecture

```text
  Public URL ──► yt-dlp (metadata + audio) ──► ffmpeg (16 kHz mono WAV) ──► faster-whisper (local CPU)
                      │                                                               │
                      └─► OpenGraph fallback (image-only carousels)                   ▼
                                                                           Structured JSON (CLI / MCP)
```

- **Zero API transcription cost:** Runs `faster-whisper` (`int8` on CPU) locally.
- **Token-efficient for AI agents:** Returns clean text (`caption`, `transcript`, timestamped `segments`) instead of multi-frame video screenshots.
- **Image-carousel fallback:** Automatically falls back to OpenGraph metadata extraction when a post contains only static images.

---

## Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)**
- **ffmpeg** available on `PATH`

## Installation

```bash
git clone https://github.com/WandMei/instagram-inspector-mcp.git
cd instagram-inspector-mcp
uv sync
```

---

## Usage

### 1. CLI

Inspect a video/Reel (extracts caption + transcribes audio locally):

```bash
uv run ig-inspect "https://www.instagram.com/reel/EXAMPLE/" --model small
```

Extract only metadata/caption without downloading audio:

```bash
uv run ig-inspect "https://www.instagram.com/p/EXAMPLE/" --no-transcribe
```

Optional browser session cookies (for personal/authorized access when required):

```bash
uv run ig-inspect "https://www.instagram.com/p/EXAMPLE/" --cookies-from-browser chrome
```

### 2. MCP Server (`FastMCP`)

Register in your MCP client (`Claude Desktop`, `Cursor`, `Antigravity`, etc.):

```json
{
  "mcpServers": {
    "instagram-inspector": {
      "command": "uv",
      "args": [
        "--directory",
        "/path/to/instagram-inspector-mcp",
        "run",
        "ig-mcp"
      ]
    }
  }
}
```

Exposed tool:
- `inspect_instagram(url, transcribe=True, model_size="small", cookies_from_browser=None)`

---

## Example Output

```json
{
  "url": "https://www.instagram.com/reel/EXAMPLE/",
  "id": "EXAMPLE",
  "author": "Creator Name",
  "is_video": true,
  "caption": "5 effects that make any website feel premium...",
  "language": "pt",
  "transcript": "Cinco efeitos que deixam seu site com cara de caro...",
  "segments": [
    { "start": 0.0, "end": 3.56, "text": "Cinco efeitos que deixam seu site com cara de caro." }
  ]
}
```

---

## Development & Tests

```bash
uv sync --extra dev
uv run pytest
```

---

## Disclaimer

This tool is intended for **personal productivity, accessibility, and educational workflows** on public content. Respect platform Terms of Service and applicable copyright/privacy laws; avoid automated high-frequency scraping.
