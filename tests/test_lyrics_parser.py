from lyrics_parser import parse_lyrics

def test_removes_section_tags():
    raw = "[Couplet 1]\nJe suis le mal\n[Hook]\nQuand la nuit"
    result = parse_lyrics(raw)
    assert result == ["Je suis le mal", "Quand la nuit"]

def test_filters_empty_lines():
    raw = "Ligne une deux\n\n\nLigne deux trois"
    result = parse_lyrics(raw)
    assert result == ["Ligne une deux", "Ligne deux trois"]

def test_filters_lines_shorter_than_3_words():
    raw = "Yo\nJe suis là\nOK"
    result = parse_lyrics(raw)
    assert result == ["Je suis là"]

def test_strips_whitespace():
    raw = "  Je suis le mal  \n  Quand la nuit s'éveille  "
    result = parse_lyrics(raw)
    assert result == ["Je suis le mal", "Quand la nuit s'éveille"]

def test_empty_input_returns_empty_list():
    assert parse_lyrics("") == []

def test_only_tags_returns_empty_list():
    raw = "[Couplet 1]\n[Hook]\n[Bridge]"
    assert parse_lyrics(raw) == []

def test_inline_tag_content_kept_if_enough_words():
    raw = "Tu sais [Hook] ce que je veux dire"
    result = parse_lyrics(raw)
    assert result == ["Tu sais ce que je veux dire"]

def test_inline_tag_removes_double_space():
    raw = "Tu sais [Hook] ce que je veux dire"
    result = parse_lyrics(raw)
    assert "  " not in result[0]

def test_filters_exactly_two_word_line():
    raw = "Bien sûr"
    result = parse_lyrics(raw)
    assert result == []
