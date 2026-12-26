"""Reproduce a section-link comparison from a local copy of one public site.

Run python3 replay.py --site PATH_TO_TREE. No network or browser is required.
For the smaller, dependency-free check of the released tables, run check.py.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from importlib.metadata import version
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlsplit
from xml.etree import ElementTree

from lxml import html
from markdown_it import MarkdownIt
from readability import Document
import trafilatura

HERE = Path(__file__).resolve().parent
ORIGIN = "https://a-samadi.com/"
SITE_COMMIT = "ea28ea8a6e84e26a383651b824542e6957f2cefc"
MODES = ("published", "short", "path", "full")
READERS = ("trafilatura", "readability")
RENDER = MarkdownIt()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def snapshot(folder):
    """Use only the sitemap and the HTML and Markdown files it identifies."""
    sitemap = (folder / "sitemap.xml").read_bytes()
    records = {}
    for item in ElementTree.fromstring(sitemap).findall("{*}url/{*}loc"):
        url = item.text
        require(url.startswith(ORIGIN), "Unexpected origin")
        name = url[len(ORIGIN):]
        filename = name + "index.html" if not name or name.endswith("/") else name
        require(re.fullmatch(r"[a-zA-Z0-9._/-]+\.html", filename) and not filename.startswith("/")
                and ".." not in filename and url not in records, "Unexpected path")
        page = folder / filename
        md = page.with_suffix(".md")
        require(all(p.resolve().is_relative_to(folder.resolve()) for p in (page, md)), filename)
        raw = page.read_bytes()
        companion = md.read_bytes()
        doc = html.fromstring(raw.decode("utf-8"))
        require(doc.xpath('//link[@rel="canonical"]/@href') == [url] and not doc.xpath('//base'), url)
        require(len(doc.xpath("//main")) == 1, filename)
        records[url] = (raw.decode("utf-8"), companion.decode("utf-8"), doc)
    require(len(records) == 351, "Expected 351 sitemap entries")
    return records


def address(url):
    """Compare the actual path too. A host with an empty path denotes its root."""
    page, marker = urldefrag(url)
    parsed = urlsplit(page)
    if parsed.scheme == "https" and parsed.netloc == "a-samadi.com" and not parsed.path and not parsed.query:
        page = ORIGIN
    return page, marker


def inventory(url, doc):
    links = defaultdict(list)
    for a in doc.xpath("//main//a[@href]"):
        href = a.get("href")
        page, marker = address(urljoin(url, href))
        if page == url and marker:
            require(re.fullmatch(r"[-\w.]+", marker), "Inspect identifier " + marker)
            require(len(doc.xpath('//*[@id=$key]', key=marker)) == 1, "Not a unique target")
            hidden = bool(a.xpath('ancestor-or-self::*[@hidden or @aria-hidden="true"]'))
            links[marker].append((href, hidden))
    for href in doc.xpath("//a/@href"):
        page, marker = address(urljoin(url, href))
        if marker in links:
            require(page == url, "Ambiguous source")
            require(len({v for v, _ in links[marker]}) == 1, "Mixed forms inside main")
    return links


def rewrite(url, raw, links, mode):
    """Rewrite the same target throughout the document, with the original bytes otherwise intact."""
    prefix = {"short": "", "path": urlsplit(url).path, "full": url}
    if mode == "published":
        return raw
    changed = raw
    old = html.fromstring(raw)
    for href in sorted(set(old.xpath("//a/@href"))):
        _, marker = address(urljoin(url, href))
        if marker not in links:
            continue
        before = 'href="' + href + '"'
        after = 'href="' + prefix[mode] + "#" + marker + '"'
        require(raw.count(before) == old.xpath("//a/@href").count(href), "Unexpected source quoting")
        changed = changed.replace(before, after)
    new = html.fromstring(changed)
    require(new.text_content() == old.text_content(), "Displayed source text changed")
    destinations = lambda d: [urljoin(url, v) for v in d.xpath("//a/@href")]
    require(destinations(old) == destinations(new), "Original target changed")
    return changed


def read(url, text, reader):
    if reader == "trafilatura":
        result = trafilatura.extract(text, url=url, include_links=True, output_format="markdown")
        require(result, "Empty extraction " + url)
        markup = RENDER.render(result)
    elif reader == "readability":
        markup = Document(text, url=url).summary()
    elif reader == "publisher":
        markup = RENDER.render(text.split("---\n", 2)[-1])
    else:
        raise ValueError("Unknown reader " + reader)
    doc = html.fromstring(markup)
    prose = " ".join(" ".join(doc.itertext()).split())
    return prose, [address(urljoin(url, v)) for v in doc.xpath("//a/@href")]


def outcome(url, marker, addresses, identifiers):
    pages = {p for p, ref in addresses if ref == marker}
    if len(pages) > 1:
        raise ValueError("Multiple pages share an output marker")
    if not pages:
        return "absent", ""
    page = pages.pop()
    require(page in identifiers, "Unexpected destination " + page)
    if page == url:
        return "correct", page
    return ("other" if marker in identifiers[page] else "missing"), page


def measure(records):
    ids = {url: set(doc.xpath('//*[@id]/@id')) for url, (_, _, doc) in records.items()}
    manifest, decisions, prose = [], [], []
    for url, (raw, md, doc) in sorted(records.items()):
        refs = inventory(url, doc)
        manifest.append(dict(page=url, html_sha256=digest(raw.encode()), md_sha256=digest(md.encode()),
                             destinations=len(refs)))
        if not refs:
            continue
        cases = {}
        for marker, group in sorted(refs.items()):
            cases[marker] = dict(page=url, section=marker, language=doc.get("lang"),
                                 links=len(group), hidden_only=int(all(hidden for _, hidden in group)),
                                 supplied="short" if group[0][0].startswith("#") else "full")
        sources = {k: rewrite(url, raw, refs, k) for k in MODES}
        for reader in READERS + ("publisher",):
            versions = sources if reader != "publisher" else {"published": md}
            first = None
            for mode, source in versions.items():
                words, addresses = read(url, source, reader)
                if first is None:
                    first = words
                prose.append(dict(page=url, reader=reader, mode=mode, words_same=int(words == first),
                                  output_links=len(addresses)))
                key = reader + "_" + mode
                for marker, row in cases.items():
                    status, page = outcome(url, marker, addresses, ids)
                    row[key] = status
                    if status in ("other", "missing"):
                        require(page == ORIGIN, "Check a new unexpected destination")
        decisions.extend(cases.values())
    return {"pages.csv": manifest, "sections.csv": decisions, "text.csv": prose}


def encoded(rows):
    f = io.StringIO()
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", required=True, type=Path, help="Local root of the published site tree")
    args = parser.parse_args()
    for row in (HERE / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if row.strip() and not row.startswith("#"):
            name, expected = row.split("==")
            require(version(name) == expected, "Different dependency version for " + name)
    result = measure(snapshot(args.site))
    for name, rows in result.items():
        require(encoded(rows) == (HERE / name).read_bytes(), "Different results in " + name)
        print(f"{name} reproduced, {len(rows)} records")


if __name__ == "__main__":
    main()
