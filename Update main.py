#!/usr/bin/env python3
"""Save the text of any element on a web page into a txt file."""
import argparse
import re
import sys
from pathlib import Path
import requests
from bs4 import BeautifulSoup

DEFAULT_FOLDER = Path(__file__).resolve().parent / "savedTXT"
BLOCK_TAGS = ["p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "section", "article"]


def fetchHTML(url):
    headerer = {"User-Agent": "Mozilla/5.0 (compatible; web-text-saver/1.0)"}
    response = requests.get(url, headers=headerer, timeout=30)
    response.raise_for_status()
    
    
    return response.content


def extractText(html, selector):
    Dsoup = BeautifulSoup(html, "html.parser")
    elements = Dsoup.select(selector)
    
    
    if not elements:
        raise ValueError(f"nothing matches the selector '{selector}'.")

    for junk in Dsoup.select("script, style, iframe, noscript"):
        junk.decompose()
    for br in Dsoup.find_all("br"):
        br.replace_with("\n")
    for block in Dsoup.find_all(BLOCK_TAGS):
        
        block.insert_before("\n\n")
        block.insert_after("\n\n")
        

    top = [e for e in elements
           if not any(parent is other for parent in e.parents for other in elements)]
    text = "\n\n".join(e.get_text() for e in top)
    lines = [line.strip() for line in text.splitlines()]
    text = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()
    if not text:
        raise ValueError("no text found (the page may load it with JS).")
    return text


def saveText(text, folder):
    folder.mkdir(parents=True, exist_ok=True)
    number = 1
    while True:
        path = folder / f"file{number}.txt"
        try:
            with path.open("x", encoding="utf-8") as file:
                file.write(text)
            return path
        except FileExistsError:
            number += 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url", nargs="?", help="web page address")
    parser.add_argument("selector", nargs="?", help="CSS selector, e.g. '#content' or '.post'")
    parser.add_argument("-o", "--output", help=f"folder (default: {DEFAULT_FOLDER})")
    
    args = parser.parse_args()

    interactive = not (args.url and args.selector)
    url = args.url or input("Website URL: ").strip()
    
    selector = args.selector or input("CSS selector (#id, .class, tag): ").strip()
    output = args.output
    if interactive and not output:
        output = input(f"Folder [{DEFAULT_FOLDER}]: ").strip().strip('"')
    folder = Path(output).expanduser() if output else DEFAULT_FOLDER

    try:
        path = saveText(extractText(fetchHTML(url), selector), folder)
        
    except Exception as error:
        
        sys.exit(f"Error: {error}")
    print(f"Saved to {path}")


if __name__ == "__main__":
    main()
