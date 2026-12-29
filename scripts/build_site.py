"""Generate Jekyll pages from the catalog and both discovery guides."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^]]+)\]\((https://[^)]+)\)")


def link(title, url, *, visit=False):
    if urlsplit(url).scheme != "https" or not urlsplit(url).hostname:
        raise ValueError(url)
    style = ' class="visit"' if visit else ""
    return f'<a{style} href="{escape(url)}">{escape(title)}</a>'


def prose(value):
    parts = []
    start = 0
    for match in LINK.finditer(value):
        parts.extend([escape(value[start:match.start()]), link(*match.groups())])
        start = match.end()
    return "".join(parts) + escape(value[start:])


def resources():
    providers = json.loads((ROOT / "data/providers.json").read_text())
    groups = json.loads((ROOT / "data/subjects.json").read_text())
    subjects = {tag: name for name, tags in groups.items() for tag in tags}
    for path in sorted((ROOT / "data/resources").glob("*/*.json")):
        item = json.loads(path.read_text())
        provider = providers[item["provider"]]["name"]
        label = " · ".join(filter(None, [provider, item["code"], item["edition"]]))
        topics = list(dict.fromkeys(subjects[tag] for tag in item["subjects"]))
        review = item["verification"]
        note = f'Level {review["level"]} review · {review["date"]} · {item["access"]}'
        yield (item["title"], item["website"], provider, label, topics,
               item["description"], note, item["limitations"] or "")

    for guide in ["COURSES_AND_BOOKS", "OPEN_COURSES"]:
        for line in (ROOT / f"docs/{guide}.md").read_text().splitlines():
            if line.startswith("## "):
                section = line[3:]
            if not line.startswith("| ["):
                continue
            resource, label, exercise, *extra = map(str.strip, line.strip("|").split("|"))
            title, url = LINK.fullmatch(resource).groups()
            key = label.split()[0].lower()
            provider = (providers[key]["name"] if key in {"mit", "harvard", "stanford", "yale"}
                        else label.split(" · ")[0])
            topics = [section]
            if "AI Inference" in title or "Artificial Intelligence" in title:
                topics.append("Artificial intelligence")
            yield (title, url, provider, label, topics, "Suggested exercise — " + exercise,
                   "Human review pending", " ".join(extra))


def slug(value):
    return re.sub("[^a-z0-9]+", "-", value.lower()).strip("-")


def page(source, path, title, body, **options):
    # Keep catalog text out of the Liquid interpreter.
    fields = dict(layout="default", title=title, permalink=path,
                  render_with_liquid=False, has_toc=False, **options)
    front = "\n".join(f"{k}: {json.dumps(v)}" for k, v in fields.items())
    file = source / (path.strip("/").replace("/", "-") or "index")
    file = file.with_suffix(".html")
    if path != "/" and file.exists():
        raise ValueError(f"Duplicate page: {path}")
    file.write_text(f"---\n{front}\n---\n{body}\n")


def generate(source):
    rows = []
    groups = {"Subjects": defaultdict(list), "Providers": defaultdict(list)}
    for title, url, provider, label, topics, description, review, access in sorted(resources()):
        key = hashlib.sha256((label + url).encode()).hexdigest()[:10]
        path = f"resources/{slug(title)}-{key}/"
        name = escape(title)
        summary = f"<p>{prose(description)}</p>"
        notes = f"<p>{escape(review)}</p>" + (f"<p>{prose(access)}</p>" if access else "")
        for topic in topics:
            groups["Subjects"][topic].append((path, name, label))
        groups["Providers"][provider].append((path, name, label))
        page(source, f"/{path}", title, f'''<h1>{name}</h1>
<p><strong>{escape(label)}</strong></p>
<p>{escape(" · ".join(topics))}</p>
{summary}
{link('Visit original resource ↗', url, visit=True)}
<h2>Access and review</h2>{notes}
<p><a href="../../">Browse all resources</a></p>''', nav_exclude=True)
        rows.append(f'''<article data-provider="{escape(provider)}" data-topics="{escape('|'.join(topics))}">
<span>{escape(topics[0])}</span>
<div>{escape(label)}</div>
<h2><a href="{path}">{name}</a></h2>
{summary}
<small>{escape(review)}</small>
</article>''')
    for order, (section, values) in enumerate(groups.items(), 2):
        links = []
        for group, entries in sorted(values.items()):
            heading = escape(group)
            links.append(f'<li><a href="{slug(group)}/">{heading}</a> ({len(entries)})</li>')
            items = "".join(f'<li><a href="../../{path}">{name}</a> · {escape(label)}</li>'
                            for path, name, label in entries)
            page(source, f"/{section.lower()}/{slug(group)}/", group,
                 f"<h1>{heading}</h1><ul>{items}</ul>", parent=section, search_exclude=True)
        page(source, f"/{section.lower()}/", section,
             f'<h1>{section}</h1><ul>{"".join(links)}</ul>', nav_order=order,
             has_children=True, search_exclude=True)
    template = (source / "index.html").read_text()
    page(source, "/", "All resources", template.replace("<!-- resources -->", "\n".join(rows)),
         nav_order=1, search_exclude=True)
    print(f"Generated {len(rows)} resources")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true", help="Serve from the root of localhost")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        source = Path(directory) / "site"
        shutil.copytree(ROOT / "site", source)
        generate(source)
        subprocess.run(["bundle", "exec", "jekyll", "build", "--source", str(source),
                        "--destination", str(ROOT / "_site"), "--disable-disk-cache",
                        *(["--baseurl", ""] if args.local else [])],
                       cwd=ROOT, check=True)
