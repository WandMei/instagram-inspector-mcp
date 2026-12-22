"""Servidor MCP local para inspeção rápida de posts e Reels do Instagram."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP
from instagram_inspector.extractor import inspect_instagram_url

mcp = FastMCP("instagram-inspector")


@mcp.tool()
def inspect_instagram(
    url: str,
    transcribe: bool = True,
    model_size: str = "small",
    cookies_from_browser: str | None = None,
) -> dict:
    """Extrai autor, legenda e transcrição de áudio (quando vídeo) de um link do Instagram."""
    return inspect_instagram_url(
        url=url,
        transcribe=transcribe,
        model_size=model_size,
        cookies_from_browser=cookies_from_browser,
    )


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
