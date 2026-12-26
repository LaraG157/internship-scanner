"""Check careers pages and report which ones have changed since the last run."""
import csv
import hashlib
import json
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from urllib.robotparser import RobotFileParser

AGENT = "internship-scanner (student project)"
ROOT = Path(__file__).parent
STATE = ROOT / "state.json"


class TextOnly(HTMLParser):
    """Collect the visible text of a page, skipping scripts and styles."""

    def __init__(self):
        super().__init__()
        self.skip = 0
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip and data.strip():
            self.parts.append(" ".join(data.split()))


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8", errors="replace")


def allowed(url):
    """Respect the site's robots.txt. If it can't be read, skip the site."""
    try:
        rules = RobotFileParser()
        rules.parse(fetch(urljoin(url, "/robots.txt")).splitlines())
    except urllib.error.HTTPError as error:
        return error.code == 404
    except OSError:
        return False
    return rules.can_fetch(AGENT, url)


def fingerprint(html):
    parser = TextOnly()
    parser.feed(html)
    return hashlib.sha256(" ".join(parser.parts).encode()).hexdigest()


def main():
    old = json.loads(STATE.read_text()) if STATE.exists() else {}
    new = dict(old)
    changed, skipped = [], []
    with open(ROOT / "pages.csv", newline="") as file:
        for row in csv.DictReader(file):
            name, url = row["employer"], row["url"]
            if not allowed(url):
                skipped.append(f"{name}: not allowed or robots.txt unreadable, check by hand ({url})")
                continue
            try:
                new[url] = fingerprint(fetch(url))
            except OSError as error:
                skipped.append(f"{name}: could not load, {error} ({url})")
                continue
            if url in old and old[url] != new[url]:
                changed.append(f"- {name}: {url}")
    STATE.write_text(json.dumps(new, indent=2) + "\n")
    report = ROOT / "changes.md"
    report.unlink(missing_ok=True)
    if changed:
        report.write_text("These pages changed:\n\n" + "\n".join(changed) + "\n")
    print(f"Changed: {len(changed)}. Skipped: {len(skipped)}.")
    print("\n".join(changed + skipped))


if __name__ == "__main__":
    main()
