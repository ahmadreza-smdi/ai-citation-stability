"""Check a site label against a saved personal profile. Ahmadreza Samadi, 2026.

Runs on local UTF-8 bytes. No network, DOM execution, URL requests or file edits.
A recommendation describes a page's own declarations, never verified identity.
"""
import argparse
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


class Ambiguous(ValueError):
    """The available declarations do not justify replacing the label."""


def need(test, message):
    if not test:
        raise Ambiguous(message)


def one(items, message):
    values = list(items)
    need(len(values) == 1, message)
    return values[0]


def valid(text):
    return isinstance(text, str) and bool(text.strip()) and text.strip() == text


def obj(pairs):
    record = dict(pairs)
    need(len(record) == len(pairs), "duplicate JSON key")
    return record


def invalid(name):
    raise Ambiguous("invalid JSON value")


class Signals(HTMLParser):
    def __init__(self):
        super().__init__()
        self.labels, self.canonicals, self.blocks = [], [], []
        self.pending = None
        self.in_head = False
        self.ignored = 0

    def handle_starttag(self, name, attrs):
        if name in ("noscript", "template"):
            self.ignored += 1
        if self.ignored:
            return
        if name == "head":
            self.in_head = True
        if name == "body":
            self.in_head = False
        fields = dict(attrs)
        if name in ("meta", "link", "script"):
            need(len(fields) == len(attrs), "repeated HTML attribute")
        if name == "meta" and self.in_head and fields.get("property") == "og:site_name":
            self.labels.append(fields.get("content"))
        if name == "link" and self.in_head and "canonical" in (fields.get("rel") or "").lower().split():
            self.canonicals.append(fields.get("href"))
        if name == "script" and (fields.get("type") or "").lower() == "application/ld+json":
            need("src" not in fields, "external graph")
            self.pending = []

    def handle_data(self, text):
        if self.pending is not None:
            self.pending.append(text)

    def handle_endtag(self, name):
        if name in ("noscript", "template"):
            self.ignored = max(0, self.ignored - 1)
        if self.ignored:
            return
        if name == "head":
            self.in_head = False
        if name == "script" and self.pending is not None:
            value = json.loads("".join(self.pending), object_pairs_hook=obj, parse_constant=invalid)
            self.blocks.append(value)
            self.pending = None


def identifier(record):
    need(isinstance(record, dict) and valid(record.get("@id")), "missing or ambiguous identifier")
    return record["@id"]


def check_url(value):
    need(valid(value) and not any(c.isspace() or ord(c) < 32 or c == "\\" for c in value),
         "invalid URL")
    address = urlsplit(value)
    need(address.scheme == "https" and address.hostname and address.username is None
         and address.password is None and not address.fragment, "expected a canonical HTTPS address")
    _ = address.port
    return address


def graph(page, observed):
    signals = Signals()
    signals.feed(page)
    signals.close()
    need(signals.pending is None, "unfinished graph")
    declared = one(signals.labels, "expected one Open Graph site name")
    need(valid(declared) and valid(observed), "missing site label")
    canonical = one(signals.canonicals, "expected one canonical address")
    need(valid(canonical), "empty canonical address")
    source = check_url(canonical)
    nodes = []
    for block in signals.blocks:
        need(isinstance(block, dict) and block.get("@context") in
             ("https://schema.org", "https://schema.org/"), "unsupported context")
        if block.get("@type") == "BreadcrumbList" and "@graph" not in block and "publisher" not in block:
            continue
        need(set(block) == {"@context", "@graph"} and isinstance(block["@graph"], list),
             "unsupported graph container")
        nodes.extend(block["@graph"])
    need(all(isinstance(n, dict) and n.get("@type") in
             ("WebSite", "ProfilePage", "Person", "Organization") for n in nodes),
         "unsupported graph shape")
    site = one((n for n in nodes if n["@type"] == "WebSite"), "expected one website")
    profile = one((n for n in nodes if n["@type"] == "ProfilePage"), "expected one profile")
    need(profile.get("url") == canonical, "different profile address")
    need(valid(site.get("url")), "missing website address")
    home = check_url(site["url"])
    need((home.scheme, home.netloc) == (source.scheme, source.netloc), "different origin")
    need(profile.get("isPartOf") == {"@id": identifier(site)}, "unlinked website")
    need(site.get("name") == declared, "site declarations disagree")
    subject = profile.get("mainEntity")
    who = identifier(subject)
    people = [n for n in nodes if n["@type"] == "Person"]
    if subject.get("@type") == "Person":
        people.append(subject)
        nodes.append(subject)
    else:
        need(set(subject) == {"@id"}, "unexpected subject reference")
    person = one(people, "ambiguous person")
    need(identifier(person) == who, "profile subject differs")
    need(valid(person.get("name")), "unnamed subject")
    ids = [identifier(n) for n in nodes]
    need(len(ids) == len(set(ids)), "identifier reused")
    need(all(urlsplit(i).scheme == "https" and urlsplit(i).netloc == home.netloc for i in ids),
         "unsupported identifier origin")
    need(site.get("publisher") == {"@id": who}, "publisher is not the profile subject")
    for n in nodes:
        if "publisher" in n:
            need(n["publisher"] == {"@id": who}, "conflicting publishers")
    need(isinstance(person.get("worksFor"), (dict, list)), "missing employment record")
    roles = person["worksFor"]
    employers = set()
    for role in roles if isinstance(roles, list) else [roles]:
        need(isinstance(role, dict), "unsupported employment record")
        employer = role.get("worksFor") if role.get("@type") == "OrganizationRole" else role
        need(isinstance(employer, dict) and set(employer) == {"@id"}, "unsupported employer reference")
        employers.add(identifier(employer))
    company = one((n for n in nodes if n.get("name") == observed and n["@type"] == "Organization"),
                  "displayed label does not identify exactly one organization")
    need(identifier(company) in employers, "organization is not a linked employer")
    need(declared != observed, "site already agrees")
    return declared, canonical


def check(page, observed):
    """Return a suggestion and explanation. Keep original values available to a reviewer."""
    report = {"observed": observed, "suggested": None, "decision": "keep"}
    try:
        label, canonical = graph(page, observed)
    except Ambiguous as exc:
        report["reason"] = str(exc)
    except (ValueError, RecursionError, UnicodeError):
        report["reason"] = "invalid or unsupported input"
    else:
        report.update(decision="review", suggested=label, canonical=canonical,
                      reason="website and Open Graph agree, displayed name belongs to an employer")
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("html", type=Path, help="Local UTF-8 HTML file")
    cli.add_argument("--shown", required=True, help="Site label printed by the reader")
    args = cli.parse_args()
    print(json.dumps(check(args.html.read_text(encoding="utf-8-sig"), args.shown), ensure_ascii=False, indent=2))
