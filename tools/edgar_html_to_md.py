"""Convert an EDGAR inline-XBRL 10-K (HTML) to page-by-page markdown text.

    python tools/edgar_html_to_md.py INPUT.htm OUTPUT.md "TITLE" "SOURCE_URL"

Hidden XBRL header content is skipped. Each printed page (split at CSS
page-break-after) becomes a "## 10-K page N" section, N taken from the page's
printed page number; pages without one are labelled by position. Text is kept
as written; table cells on one row are separated by single spaces.
"""

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

BLOCK = {"p", "div", "tr", "br", "li", "h1", "h2", "h3", "h4", "h5", "h6", "table"}


class Extractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pages, self.lines, self.line = [], [], []
        self.hidden = 0  # depth inside hidden elements
        self.stack = []

    def flush_line(self):
        text = "".join(self.line)
        text = re.sub(r"\s+", " ", text).strip()
        text = re.sub(r"\(\s+", "(", text)
        text = re.sub(r"\s+([)%,;.:])", r"\1", text)
        if text:
            self.lines.append(text)
        self.line = []

    def flush_page(self):
        self.flush_line()
        if self.lines:
            self.pages.append(self.lines)
        self.lines = []

    def handle_starttag(self, tag, attrs):
        style = (dict(attrs).get("style") or "").replace(" ", "").lower()
        hides = tag in ("ix:header", "title") or "display:none" in style
        breaks = "page-break-after:always" in style or "break-after:page" in style
        if tag in ("br",):
            self.flush_line()
            return
        self.stack.append((tag, hides, breaks))
        if hides:
            self.hidden += 1
        if tag in BLOCK:
            self.flush_line()

    def handle_endtag(self, tag):
        while self.stack:
            open_tag, hides, breaks = self.stack.pop()
            if hides:
                self.hidden -= 1
            if open_tag in ("td", "th"):
                self.line.append(" ")
            if open_tag in BLOCK:
                self.flush_line()
            if breaks and not self.hidden:
                self.flush_page()
            if open_tag == tag:
                break

    def handle_data(self, data):
        if not self.hidden:
            self.line.append(data.replace("\xa0", " "))


def convert(html: str):
    parser = Extractor()
    parser.feed(html)
    parser.close()
    parser.flush_page()
    return parser.pages


def main(src, out, title, url):
    pages = convert(Path(src).read_text(encoding="utf-8", errors="replace"))
    parts = [f"# {title} [^education]", "",
             f"Source: [SEC EDGAR filing]({url})", "",
             "Converted from the SEC EDGAR inline-XBRL HTML filing. Each section below identifies "
             "its printed 10-K page number (or its position, where the page prints none); extracted "
             "text preserves the filing content but may not retain the HTML's table layout.", ""]
    for i, lines in enumerate(pages, 1):
        last = lines[-1]
        label = f"10-K page {last}" if re.fullmatch(r"\d{1,3}", last) else f"Unnumbered page (position {i})"
        parts += [f"## {label}", "", "```text", *lines, "```", ""]
    parts += ["[^education]: Editor’s note, separate from Costco’s filing: This Markdown copy is for educational use only and is not investment advice."]
    Path(out).write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"pages: {len(pages)}; lines: {sum(map(len, pages))}; wrote {out}")


if __name__ == "__main__":
    main(*sys.argv[1:5])
