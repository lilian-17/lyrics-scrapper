from lyrics_scraper import extract_lyrics, fetch_lyrics
from unittest.mock import patch, MagicMock
import requests

SAMPLE_HTML = """
<html><body>
  <div data-lyrics-container="true">
    Première ligne<br/>
    Deuxième ligne
  </div>
  <div data-lyrics-container="true">
    Troisième ligne
  </div>
</body></html>
"""

EMPTY_HTML = "<html><body><p>No lyrics here</p></body></html>"

def test_extracts_text_from_lyrics_containers():
    result = extract_lyrics(SAMPLE_HTML)
    assert "Première ligne" in result
    assert "Deuxième ligne" in result
    assert "Troisième ligne" in result

def test_returns_empty_string_when_no_container():
    result = extract_lyrics(EMPTY_HTML)
    assert result == ""

def test_joins_multiple_containers_with_newline():
    result = extract_lyrics(SAMPLE_HTML)
    lines = [l for l in result.splitlines() if l.strip()]
    assert len(lines) >= 3

def test_fetch_lyrics_calls_extract_lyrics():
    mock_response = MagicMock()
    mock_response.text = SAMPLE_HTML
    mock_response.raise_for_status = MagicMock()
    with patch("lyrics_scraper.requests.get", return_value=mock_response) as mock_get:
        with patch("lyrics_scraper.time.sleep"):
            result = fetch_lyrics("https://genius.com/fake-url")
    mock_get.assert_called_once()
    call_kwargs = mock_get.call_args
    assert call_kwargs.kwargs.get("timeout") == 10 or call_kwargs[1].get("timeout") == 10
    mock_response.raise_for_status.assert_called_once()
    assert "Première ligne" in result

def test_fetch_lyrics_raises_on_http_error():
    mock_response = MagicMock()
    mock_response.raise_for_status.side_effect = requests.HTTPError("403")
    with patch("lyrics_scraper.requests.get", return_value=mock_response):
        with patch("lyrics_scraper.time.sleep"):
            try:
                fetch_lyrics("https://genius.com/fake-url")
                assert False, "Should have raised HTTPError"
            except requests.HTTPError:
                pass
