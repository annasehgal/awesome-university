"""Offline catalog checks and deterministic reader indexes. Run from repository root."""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

from jsonschema import Draft202012Validator, FormatChecker


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key}")
        result[key] = value
    return result


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"), object_pairs_hook=unique)


def validator(name):
    schema = read(f"schemas/{name}.json")
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def normalize(url):
    u = urlsplit(url)
    if not u.hostname or u.username is not None or u.port not in (None, 443) or '\\' in url:
        raise ValueError(f"invalid public URL {url}")
    return urlunsplit(("https", u.hostname.lower(), u.path.rstrip("/"), u.query, ""))


def urls(record):
    return {u for u in [record["website"], *record["verification"]["sources"],
                        *record["materials"].values()] if u}


def key(value):
    return re.sub(r"[\W_]+", "", (value or "").casefold())


def overdue(records, today):
    return sorted(r["id"] for r in records
                  if (today - date.fromisoformat(r["verification"]["date"])).days > 180)


def audit(providers, platforms, groups, records):
    errors, warnings = [], []
    seen, shared = {}, defaultdict(set)
    topics = [t for tags in groups.values() for t in tags]
    if len(set(topics)) != len(topics):
        errors.append("subject in multiple groups")
    for pid, p in providers.items():
        if p["lead"]:
            normalize(p["lead"])
        name = key(p["name"])
        if name in seen:
            errors.append(f"duplicate provider {pid}")
        seen[name] = pid
    for pid, platform in platforms.items():
        normalize(platform["url"])
        if platform["provider"] not in providers:
            errors.append(f"{pid}: unknown platform owner")
    for r in records:
        rid, p, platform = r["id"], r["provider"], r["platform"]
        v = r["verification"]
        if p not in providers or (platform and platforms.get(platform, {}).get("provider") != p):
            errors.append(f"{rid}: invalid provider or platform")
        if not set(r["subjects"]) <= set(topics):
            errors.append(f"{rid}: unknown subject")
        if r["website"] not in v["sources"]:
            errors.append(f"{rid}: website missing from sources")
        if r.get("video_warning") and not r["materials"]["video"]:
            errors.append(f"{rid}: video warning without video")
        notes = v.get("observations", {})
        structure = [r["materials"][k] for k in ("syllabus", "lectures")]
        if v["level"] >= 2 and not any(u in v["sources"] for u in structure) and not notes.get("structure"):
            errors.append(f"{rid}: cite a syllabus or lecture index or document structure")
        for level, field in enumerate(("materials", "access", "progression"), 3):
            if v["level"] >= level and not notes.get(field, "").strip():
                errors.append(f"{rid}: missing {field} observation")
        if v["level"] >= 4 and r["access"] == "unknown":
            errors.append(f"{rid}: access evidence needed")
        age = (date.today() - date.fromisoformat(v["date"])).days
        if age < 0:
            errors.append(f"{rid}: future review")
        edition = key(r["edition"])
        identities = [("id", rid), ("series", r["series"], edition),
                      ("title", p, key(r["title"]), edition),
                      ("website", normalize(r["website"]), edition)]
        if r["code"]:
            identities.append(("code", p, key(r["code"]), edition))
        for identity in identities:
            if identity in seen:
                errors.append(f"{rid}: duplicate {identity[0]} with {seen[identity]}")
            seen[identity] = rid
        for u in urls(r):
            shared[normalize(u)].add(rid)
    for u, ids in sorted(shared.items()):
        if len(ids) > 1:
            label = "Shared repository" if "github.com" in u else "Shared URL"
            warnings.append(f"{label} {u} — {', '.join(sorted(ids))}")
    return errors, warnings


def load():
    tables = []
    for name in ("providers", "platforms", "subjects"):
        table = read(f"data/{name}.json")
        validator(name).validate(table)
        tables.append(table)
    check = validator("resource")
    records = []
    for path in sorted(Path("data/resources").rglob("*.json")):
        r = read(path)
        check.validate(r)
        if path != Path("data/resources", r["provider"], r["id"] + ".json"):
            raise ValueError(f"incorrect record path {path}")
        records.append(r)
    if not records:
        raise ValueError("empty catalog")
    errors, warnings = audit(*tables, records)
    if errors:
        raise ValueError("\n".join(errors))
    return *tables, records, warnings


def md(s):
    text = (s or "unknown").replace("\\", "\\\\").replace("\n", " ")
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return re.sub(r"([`*_[\]{}()#+.!|~-])", r"\\\1", text)


def markdown_destination(url):
    return url.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def record(r):
    return f"../data/resources/{r['provider']}/{r['id']}.json"


def render(providers, platforms, groups, records, warnings):
    banner = "<!-- Generated by scripts/catalog.py. Edit data instead. -->\n"
    index = [banner, "# Learning catalog\n", "Each entry appears under its first subject. Search this page for additional tags. "
             "Open the record for prerequisites, credentials, rights and sources. "
             "[Verification levels](VERIFICATION.md) describe review depth. Unknown means unconfirmed.\n"]
    stan = [banner, "# Stanford University\n", "## Discovery routes\n"]
    for p in platforms.values():
        if p["provider"] == "stanford":
            stan.append(f"- [{md(p['name'])}]({markdown_destination(p['url'])}) — {md(p['note'])}")
    stan.append("\n## Courses and other resources\n\nLinks can point to indexes or individual samples. "
                "A dash means unconfirmed. Check dates on rolling sites. [Review policy](VERIFICATION.md)\n")
    stats = [banner, "# Evidence inventory\n",
             f"{len(records)} entries from {len(set(r['provider'] for r in records))} providers. "
             f"{len(providers)} provider identities including discovery leads.\n",
             "| Review level | Entries |\n| --- | ---: |"]
    counts = Counter(r["verification"]["level"] for r in records)
    stats.extend(f"| {i} | {counts[i]} |" for i in range(1, 6))
    stats.append("\n## Review calendar\n")
    stats.append("Recheck each group after 180 days. Run `python3 scripts/catalog.py` to list records overdue today.\n")
    due = Counter(date.fromisoformat(r["verification"]["date"]) + timedelta(days=181) for r in records)
    stats.extend(f"- From {day} · {count} records" for day, count in sorted(due.items()))
    stats.append("\n## Shared URLs\n")
    stats.extend(f"- {w}" for w in warnings or ["None"])
    primary = Counter(r["subjects"][0] for r in records)
    index.append("## Jump to a subject\n")
    for name, tags in groups.items():
        count = sum(primary[t] for t in tags)
        if count:
            anchor = name.lower().replace(" ", "-")
            index.append(f"- [{name}](#{anchor}) · {count}")
    index.append("\n[Try a study route](STUDY_ROUTES.md) · [Browse providers](PROVIDERS.md)\n")
    index.append("More to explore pending human review · [Courses and textbooks](COURSES_AND_BOOKS.md) · [International study materials](OPEN_COURSES.md)\n")
    for name, tags in groups.items():
        matches = [r for r in records if r["subjects"][0] in tags]
        if not matches:
            continue
        index.append(f"## {name}\n")
        for r in sorted(matches, key=lambda r: (r["title"], r["edition"] or "")):
            label = md(" ".join(filter(None, (r["code"] if r["code"] != r["title"] else None,
                                             r["title"], r["edition"]))))
            v = r["verification"]
            index.extend([f"### [{label}]({markdown_destination(r['website'])})\n",
                          f"{providers[r['provider']]['name']} · {r['kind']} · {r['level'] or 'level unknown'} · "
                          f"{', '.join(r['subjects'])}\n", f"{md(r['description'])}\n",
                          f"**Access** ({r['access']}) {md(r['limitations'])}\n",
                          f"[Details and sources]({record(r)}) · L{v['level']} · {v['date']} · status {r['status']}\n"])
            if r["provider"] == "stanford":
                labels = {"video": "video (" + r["video_warning"] + ")"} if r.get("video_warning") else {}
                materials = " · ".join(
                    f"[{md(labels.get(k, k))}]({markdown_destination(u)})"
                    for k, u in r["materials"].items() if u
                )
                stan.extend([f"### [{label}]({markdown_destination(r['website'])})\n", md(r["description"])+"\n",
                             f"- **Instructor** {md(r['instructors'])}",
                             f"- **Preparation** {md(r['prerequisites'])}",
                             f"- **Materials** {materials or '—'}",
                             f"- **Access** {md(r['limitations'])}",
                             f"- **Rights** {md(r['license'])}",
                             f"- [Full record]({record(r)}) · L{v['level']} · {v['date']}\n"])
    directory = [banner, "# Provider directory", "",
                 "An entry without reviewed resources is a discovery lead. Locations use ISO country codes.", ""]
    for kind, heading in [("academic", "Universities and academic institutions"),
                          ("industry", "Industry education"), ("research", "Research institutions"),
                          ("community", "Independent and community projects")]:
        directory.extend([f"## {heading}", "", "| Provider | Location | Catalog records |",
                          "| --- | --- | --- |"])
        for pid, provider in sorted(providers.items(), key=lambda item: item[1]["name"].casefold()):
            if provider["type"] != kind:
                continue
            name = md(provider["name"])
            if provider["lead"]:
                name = f"[{name}]({markdown_destination(provider['lead'])})"
            count = sum(r["provider"] == pid for r in records)
            resources = f"[{count}](../data/resources/{pid}/)" if count else "Discovery lead"
            if pid == "stanford":
                resources += " · [Course guide](STANFORD.md)"
            directory.append(f"| {name} | {provider['country'] or '—'} | {resources} |")
        directory.append("")
    return {f"docs/{name}.md": "\n".join(lines).rstrip()+"\n" for name, lines in
            [("PROVIDERS", directory), ("CATALOG", index), ("STANFORD", stan), ("VERIFICATION_REPORT", stats)]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = load()
    for file, content in render(*data).items():
        if args.write:
            Path(file).write_text(content, encoding="utf8")
        elif not Path(file).exists() or Path(file).read_text(encoding="utf8") != content:
            sys.exit(f"Regenerate {file} with --write")
    print(f"{len(data[3])} records validated. {len(data[4])} review flags.")
    for rid in overdue(data[3], date.today()):
        print(f"Review overdue: {rid}")
