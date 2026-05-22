import time
import requests
from bs4 import BeautifulSoup

def extract_lyrics(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    containers = soup.find_all("div", attrs={"data-lyrics-container": "true"})
    if not containers:
        return ""
    parts = []
    for container in containers:
        for br in container.find_all("br"):
            br.replace_with("\n")
        parts.append(container.get_text())
    return "\n".join(parts)

def fetch_lyrics(url: str, sleep: float = 1.5) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    result = extract_lyrics(response.text)
    time.sleep(sleep)
    return result
