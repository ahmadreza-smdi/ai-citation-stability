"""Follow expected bylines in a local static build, without fetching any URL."""
import argparse
import json
from pathlib import Path
from urllib.parse import urljoin
from profile_credit import Signals, check, check_url, need, obj, valid


class Byline(Signals):
    def __init__(self):
        super().__init__()
        self.lang = []
        self.author_links = []
        self.anchors = []
        self.current = None
        self.excluded = 0

    def handle_starttag(self, name, attrs):
        super().handle_starttag(name, attrs)
        if self.ignored:
            return
        fields = dict(attrs)
        need(name != "base", "base URL not supported")
        if name == "html":
            self.lang.append(fields.get("lang"))
        if name == "link" and self.in_head and "author" in (fields.get("rel") or "").lower().split():
            self.author_links.append(fields.get("href") or "")
        if name == "a" and not self.in_head:
            need(self.current is None and len(fields) == len(attrs), "ambiguous anchor")
            self.current = (fields.get("href") or "", [])
        if name in ("style", "script"):
            self.excluded += 1

    def handle_data(self, text):
        super().handle_data(text)
        if self.current is not None and not (self.ignored or self.excluded):
            self.current[1].append(text)

    def handle_endtag(self, name):
        if not self.ignored:
            if name in ("style", "script"):
                self.excluded = max(0, self.excluded - 1)
            if name == "a" and self.current is not None:
                target, text = self.current
                self.anchors.append((target, " ".join("".join(text).split())))
                self.current = None
        super().handle_endtag(name)


FIELDS = {"page", "url", "profile", "profile_url", "lang", "byline", "site", "profile_label"}


def parse(source):
    data = Byline()
    data.feed(source)
    data.close()
    need(data.pending is None and data.current is None, "unfinished element")
    return data


def audit(row, article, profile):
    need(set(row) == FIELDS and all(valid(v) for v in row.values()), "invalid manifest row")
    url, target, lang = row["url"], row["profile_url"], row["lang"]
    need(check_url(url).netloc == check_url(target).netloc and url != target, "invalid target")
    page, bio = parse(article), parse(profile)
    tests = {
        "page_canonical": page.canonicals == [url],
        "profile_canonical": bio.canonicals == [target],
        "language": page.lang == bio.lang == [lang],
        "declared_site": page.labels == bio.labels == [row["site"]],
        "named_link": any(urljoin(url, ref) == target and txt == row["byline"] for ref, txt in page.anchors),
        "rel_author": [urljoin(url, ref) for ref in page.author_links] == [target],
        "profile_reader": row["profile_label"] == row["site"],
    }
    # Avoid suggesting changes for a different file or a different language.
    suggestion = None
    if all(tests[k] for k in tests if k not in ("profile_reader", "rel_author")):
        suggestion = check(profile, row["profile_label"])["suggested"]
    return dict(url=url, profile=target, checks=tests, review=[k for k, ok in tests.items() if not ok],
                observed=row["profile_label"], suggested=suggestion)


def run(file):
    root = file.resolve().parent
    records = json.loads(file.read_text(encoding="utf-8-sig"), object_pairs_hook=obj)
    need(isinstance(records, list) and records, "expected a nonempty manifest")
    seen, output = set(), []

    def read(name):
        p = Path(name)
        need(not p.is_absolute() and ".." not in p.parts, "use relative file names")
        path = (root / p).resolve(strict=True)
        need(root in path.parents and path.is_file() and path.suffix in (".html", ".txt"), "invalid input path")
        return path.read_text(encoding="utf-8-sig")

    for row in records:
        need(isinstance(row, dict) and set(row) == FIELDS and all(valid(v) for v in row.values()),
             "invalid manifest row")
        need(row["url"] not in seen, "duplicate article URL")
        seen.add(row["url"])
        output.append(audit(row, read(row["page"]), read(row["profile"])))
    return output


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifest", type=Path)
    try:
        result = run(cli.parse_args().manifest)
    except (OSError, ValueError, RecursionError) as exc:
        cli.error(str(exc))
    print(json.dumps(result, indent=2, ensure_ascii=False))
