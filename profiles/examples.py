"""Fictional personal profiles for a controlled localization check."""
from html import escape
from itertools import product
from json import dumps

HOME = "https://profile.example/"
WEBSITE = HOME + "#website"
PERSON = HOME + "#person"
EMPLOYER = HOME + "#employer"
NAMES = {
    "en": ("Hana Farid", "Meadow Observatory", "My work on urban gardens"),
    "fa": ("هانا فرید", "پژوهشگاه باغ‌های شهری", "پژوهش من دربارهٔ باغ‌های شهری"),
    "ar": ("هنا فريد", "مركز دراسات الحدائق الحضرية", "أبحاثي حول الحدائق الحضرية"),
}
KEEP = (
    "company publishes", "publisher absent", "other publisher", "conflict", "subject differs",
    "no employment", "unlinked employer", "another domain", "unlinked website",
    "no website", "second website", "site names disagree", "two site names",
    "missing site name", "two companies", "shared ID", "no profile", "different profile URL",
    "no canonical", "duplicate key", "no context", "employer mentioned", "wrong label",
    "empty label", "already correct", "dictionary of types", "another person", "external graph",
    "unusual employment", "unfinished script",
)
REVIEW = ("base", "unrelated company", "extra breadcrumbs")


def example(lang="en", nested=False, reverse=False, via_role=True, case="base"):
    if case not in KEEP + REVIEW:
        raise ValueError("unknown example")
    label, company, title = NAMES[lang]
    url = HOME + lang + "/"
    shown = company
    site = {"@id": WEBSITE, "@type": "WebSite", "url": HOME,
            "name": label, "publisher": {"@id": PERSON}}
    employer = {"@id": EMPLOYER, "@type": "Organization", "name": company}
    organization = {"@id": EMPLOYER}
    relation = {"@type": "OrganizationRole", "worksFor": organization} if via_role else organization
    person = {"@id": PERSON, "@type": "Person", "name": label, "worksFor": [relation]}
    profile = {"@id": url + "#profile", "@type": "ProfilePage", "url": url,
               "isPartOf": {"@id": WEBSITE}, "mainEntity": person if nested else {"@id": PERSON}}
    nodes = [site, profile, employer]
    if not nested:
        nodes.append(person)
    canonical = f'<link rel="canonical" href="{url}">'
    meta = f'<meta property="og:site_name" content="{label}">'
    graph = {"@context": "https://schema.org", "@graph": nodes}
    extra = ""
    if case == "company publishes":
        site["publisher"]["@id"] = EMPLOYER
    elif case == "publisher absent":
        del site["publisher"]
    elif case == "other publisher":
        site["publisher"] = {"@id": HOME + "#press"}
    elif case == "conflict":
        profile["publisher"] = {"@id": EMPLOYER}
    elif case == "subject differs":
        profile["mainEntity"] = {"@id": HOME + "#another"}
    elif case == "no employment":
        del person["worksFor"]
    elif case == "unlinked employer":
        organization["@id"] = HOME + "#studio"
    elif case == "another domain":
        site["url"] = "https://elsewhere.example/"
    elif case == "unlinked website":
        profile["isPartOf"] = {"@id": HOME + "#directory"}
    elif case == "no website":
        nodes.remove(site)
    elif case == "second website":
        nodes.append(dict(site, **{"@id": HOME + "#second"}))
    elif case == "site names disagree":
        site["name"] = "Directory"
    elif case == "two site names":
        meta += '<meta property="og:site_name" content="Directory">'
    elif case == "missing site name":
        meta = ""
    elif case == "two companies":
        nodes.append(dict(employer, **{"@id": HOME + "#company2"}))
    elif case == "shared ID":
        employer["@id"] = PERSON
        organization["@id"] = PERSON
    elif case == "no profile":
        nodes.remove(profile)
    elif case == "different profile URL":
        profile["url"] += "other"
    elif case == "no canonical":
        canonical = ""
    elif case == "no context":
        graph.pop("@context")
    elif case == "employer mentioned":
        profile["mentions"] = {"@id": EMPLOYER}
        person.pop("worksFor")
    elif case == "wrong label":
        shown = "Unknown"
    elif case == "empty label":
        shown = ""
    elif case == "already correct":
        shown = label
    elif case == "dictionary of types":
        person["@type"] = {"role": "Person"}
    elif case == "another person":
        nodes.append({"@type": "Person", "@id": HOME + "#another"})
    elif case == "external graph":
        extra = '<script type="application/ld+json" src="other.json"></script>'
    elif case == "unusual employment":
        person["worksFor"] = [15]
    elif case == "unrelated company":
        nodes.append({"@type": "Organization", "@id": HOME + "#x", "name": "Kite"})
    elif case == "extra breadcrumbs":
        extra = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"BreadcrumbList"}</script>'
    if reverse:
        nodes.reverse()
    body = dumps(graph, ensure_ascii=False, indent=2)
    if case == "duplicate key":
        body = '{"@context":"https://unknown.example/",' + body[1:]
    end = "" if case == "unfinished script" else "</script>"
    direction = "ltr" if lang == "en" else "rtl"
    html = (
        f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8">'
        f'<title>{escape(title)}</title>{canonical}{meta}'
        f'<script type="application/ld+json">{body}{end}{extra}</head>'
        f'<body><main><h1>{escape(title)}</h1><p>{escape(label)} · {escape(company)}</p>'
        f'</main></body></html>'
    )
    return html, shown


def combinations():
    return product(NAMES, [False, True], [False, True], [False, True], REVIEW + KEEP)
