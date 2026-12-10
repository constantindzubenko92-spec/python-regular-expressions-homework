"""Analyze the tags, headings, and links in a controlled HTML fragment."""

import re
from collections import Counter

HTML = """
<html>
    <body>
        <h1>Python Development</h1>
        <p>Learn Python programming.</p>
        <h2>Regular Expressions</h2>
        <p>Find and replace text.</p>
        <a href="https://python.org">Python</a>
        <a href="https://docs.python.org">Documentation</a>
    </body>
</html>
"""

# Quoted attribute values may contain a literal greater-than sign.
ATTRIBUTES = r"""(?:[^<>"']|"[^"]*"|'[^']*')*"""
TAG_PATTERN = re.compile(rf"</?(?P<name>[A-Za-z][\w:-]*){ATTRIBUTES}>")
HEADING_PATTERN = re.compile(
    rf"<(?P<tag>h[12])(?=[\s>]){ATTRIBUTES}>(?P<text>.*?)</(?P=tag)\s*>",
    re.IGNORECASE | re.DOTALL,
)
LINK_PATTERN = re.compile(
    rf"(?P<opening><a(?=[\s>]){ATTRIBUTES}>).*?(?P<closing></a\s*>)",
    re.IGNORECASE | re.DOTALL,
)
ATTRIBUTE_PATTERN = re.compile(
    r"""\s+(?P<name>[\w:-]+)\s*=\s*(?P<quote>["'])(?P<value>.*?)(?P=quote)""",
    re.DOTALL,
)


def analyze_html(html: str) -> dict:
    tags = list(TAG_PATTERN.finditer(html))
    counts = Counter(
        tag["name"].lower() for tag in tags if not tag.group().startswith("</")
    )
    urls = [
        attribute["value"]
        for tag in tags
        for attribute in ATTRIBUTE_PATTERN.finditer(tag.group())
        if attribute["name"].lower() == "href"
    ]
    return {
        "tags": [tag.group() for tag in tags],
        "paragraph_count": counts["p"],
        "headings": [
            TAG_PATTERN.sub("", heading["text"]).strip()
            for heading in HEADING_PATTERN.finditer(html)
        ],
        "urls": urls,
        "tag_counts": dict(counts),
        "updated_html": LINK_PATTERN.sub(r"\g<opening>LINK\g<closing>", html),
    }


def main() -> None:
    report = analyze_html(HTML)
    print("HTML-теги:", ", ".join(report["tags"]))
    print("Кількість абзаців:", report["paragraph_count"])
    print("Заголовки:", ", ".join(report["headings"]))
    print("URL:", ", ".join(report["urls"]))
    print("Статистика тегів:", report["tag_counts"])
    print(report["updated_html"].strip())


if __name__ == "__main__":
    main()
