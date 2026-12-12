"""Static checks for the public landing page in site/."""

import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site" / "index.html"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "use"}


class LandingParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.ids = set()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if attrs.get("href"):
            self.hrefs.append(attrs["href"])
        if tag not in VOID:
            self.stack.append((tag, self.getpos()))

    def handle_startendtag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if attrs.get("href"):
            self.hrefs.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            self.errors.append(f"unexpected </{tag}> at line {self.getpos()[0]}")
            return
        self.stack.pop()


def parse_landing():
    parser = LandingParser()
    parser.feed(SITE.read_text(encoding="utf-8"))
    parser.close()
    return parser


def test_landing_page_markup_is_balanced():
    parser = parse_landing()

    assert parser.errors == []
    assert parser.stack == []


def test_landing_page_features_the_messenger_blocks():
    html = SITE.read_text(encoding="utf-8")
    parser = parse_landing()

    assert {"messenger", "blocks", "messenger-block", "login-block", "signup-block"} <= parser.ids
    assert {"admin-block", "start", "components"} <= parser.ids
    assert "Chats and calls, rendered on the server." in html
    assert html.count('href="#messenger"') >= 3
    for macro in ("messenger_shell", "mobile_chat_list", "mobile_conversation", "mobile_call"):
        assert macro in html
    assert 'data-msg-theme-option="dark"' in html


def test_landing_page_internal_links_resolve():
    parser = parse_landing()

    for href in parser.hrefs:
        if href.startswith("#"):
            assert href[1:] in parser.ids, f"{href} has no matching id"


def test_landing_page_repository_links_point_to_existing_files():
    parser = parse_landing()
    prefix = "https://github.com/phcodesage/jinjalume/"
    checked = 0

    for href in parser.hrefs:
        match = re.match(re.escape(prefix) + r"(?:blob|tree)/main/([^#]+)(?:#(.+))?$", href)
        if not match:
            continue
        path, anchor = match.groups()
        target = ROOT / path
        assert target.exists(), f"{href} points to a missing path"
        if anchor and target.suffix == ".md":
            headings = re.findall(r"^#+\s+(.+)$", target.read_text(encoding="utf-8"), re.M)
            slugs = {re.sub(r"[^a-z0-9 -]", "", h.lower()).replace(" ", "-") for h in headings}
            assert anchor in slugs, f"{href} points to a missing heading"
        checked += 1

    assert checked > 0
