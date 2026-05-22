from unittest.mock import patch, MagicMock
from genius_client import find_artist_id, get_artist_songs

SEARCH_RESPONSE = {
    "response": {
        "hits": [
            {
                "result": {
                    "primary_artist": {
                        "id": 2522,
                        "name": "Booba"
                    }
                }
            }
        ]
    }
}

SONGS_PAGE_1 = {
    "response": {
        "songs": [
            {"title": "Pitbull", "url": "https://genius.com/Booba-pitbull", "album": {"name": "Lunatic"}, "primary_artist": {"name": "Booba"}},
            {"title": "Feat Track", "url": "https://genius.com/other-feat", "album": None, "primary_artist": {"name": "Other"}},
        ],
        "next_page": None
    }
}

def test_find_artist_id_returns_id():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = SEARCH_RESPONSE
        mock_get.return_value.raise_for_status = MagicMock()
        result = find_artist_id("Booba", token="fake_token")
        assert result == 2522

def test_find_artist_id_returns_none_when_not_found():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"response": {"hits": []}}
        mock_get.return_value.raise_for_status = MagicMock()
        result = find_artist_id("Unknown Artist", token="fake_token")
        assert result is None

def test_get_artist_songs_filters_featuring():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = SONGS_PAGE_1
        mock_get.return_value.raise_for_status = MagicMock()
        songs = get_artist_songs(artist_id=2522, artist_name="Booba", token="fake_token", max_songs=10)
        assert len(songs) == 1
        assert songs[0]["title"] == "Pitbull"
        assert songs[0]["url"] == "https://genius.com/Booba-pitbull"
        assert songs[0]["album"] == "Lunatic"

def test_get_artist_songs_handles_null_album():
    songs_with_null_album = {
        "response": {
            "songs": [
                {"title": "Track", "url": "https://genius.com/track", "album": None, "primary_artist": {"name": "Booba"}},
            ],
            "next_page": None
        }
    }
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = songs_with_null_album
        mock_get.return_value.raise_for_status = MagicMock()
        songs = get_artist_songs(artist_id=2522, artist_name="Booba", token="fake_token", max_songs=10)
        assert songs[0]["album"] == "Unknown"

def test_find_artist_id_returns_none_when_no_exact_match():
    # hits exist but none match the searched name
    no_match_response = {
        "response": {
            "hits": [
                {"result": {"primary_artist": {"id": 888, "name": "SCH feat. Damso"}}}
            ]
        }
    }
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = no_match_response
        mock_get.return_value.raise_for_status = MagicMock()
        result = find_artist_id("SCH", token="fake_token")
        assert result is None

def test_get_artist_songs_paginates():
    page1 = {
        "response": {
            "songs": [
                {"title": "Song A", "url": "https://genius.com/a", "album": {"name": "Album1"}, "primary_artist": {"name": "Booba"}},
            ],
            "next_page": 2
        }
    }
    page2 = {
        "response": {
            "songs": [
                {"title": "Song B", "url": "https://genius.com/b", "album": {"name": "Album2"}, "primary_artist": {"name": "Booba"}},
            ],
            "next_page": None
        }
    }
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.raise_for_status = MagicMock()
        mock_get.return_value.json.side_effect = [page1, page2]
        songs = get_artist_songs(artist_id=2522, artist_name="Booba", token="fake_token", max_songs=10)
    assert len(songs) == 2
    assert songs[0]["title"] == "Song A"
    assert songs[1]["title"] == "Song B"
