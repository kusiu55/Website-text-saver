from pathlib import Path
import requests
from bs4 import BeautifulSoup

#change thoes three
URL = "https://github.com/kusiu55"                      #URL to website
SELECTOR = ".p-label"                                  #for exaple "#id", ".class" or a tag name like "h1"
FOLDER = Path.home() / "Documents" / "saved0231" #path were save files

response = requests.get(URL, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
response.raise_for_status()

elements = BeautifulSoup(response.content, "html.parser").select(SELECTOR)
if not elements:
    raise SystemExit("Nothing matches the selector.")


text = "\n\n".join(e.get_text("\n", strip=True) for e in elements)


FOLDER.mkdir(parents=True, exist_ok=True)
(FOLDER / "file.txt").write_text(text, encoding="utf-8")
print("Saved to", FOLDER / "file.txt")
