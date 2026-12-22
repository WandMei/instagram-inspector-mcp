"""Testes unitários offline para o extrator do instagram-inspector."""

from __future__ import annotations

from unittest.mock import patch

from instagram_inspector.extractor import _build_cookie_args, _fetch_og_fallback


class _FakeResponse:
    def __init__(self, html: str) -> None:
        self._data = html.encode("utf-8")

    def read(self) -> bytes:
        return self._data

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


def test_build_cookie_args_priority(monkeypatch, tmp_path):
    cookie_file = tmp_path / "cookies.txt"
    cookie_file.write_text("# Netscape HTTP Cookie File\n", encoding="utf-8")
    monkeypatch.setenv("IG_COOKIES_FILE", str(cookie_file))

    assert _build_cookie_args(None, "explicit.txt") == ["--cookies", "explicit.txt"]
    assert _build_cookie_args("chrome", None) == ["--cookies-from-browser", "chrome"]
    assert _build_cookie_args(None, None) == ["--cookies", str(cookie_file)]


def test_fetch_og_fallback_parses_author_and_caption():
    sample_html = """
    <html><head>
      <meta property="og:title" content="Alcateia Tech no Instagram: &quot;Dica de IA&quot;" />
      <meta property="og:description" content="100 likes, 5 comments - techalcateia on Dec 22, 2026: &quot;Conteudo completo da legenda.&quot;" />
    </head></html>
    """
    with patch("urllib.request.urlopen", return_value=_FakeResponse(sample_html)):
        res = _fetch_og_fallback("https://www.instagram.com/p/ABC123/?img_index=2")

    assert res is not None
    assert res["id"] == "ABC123"
    assert res["uploader"] == "Alcateia Tech"
    assert res["description"] == "Conteudo completo da legenda."
    assert res["duration"] is None
