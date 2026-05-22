import re

def parse_lyrics(raw_text: str) -> list[str]:
    lines = raw_text.splitlines()
    result = []
    for line in lines:
        line = ' '.join(re.sub(r'\[.*?\]', '', line).split())
        if len(line.split()) >= 3:
            result.append(line)
    return result
