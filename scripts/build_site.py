"""Build a self-contained GitHub Pages directory from local sources."""
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^]]+)\]\((https://[^)]+)\)")


def link(title, url):
    if urlsplit(url).scheme != "https" or not urlsplit(url).hostname:
        raise ValueError(url)
    return f'<a href="{escape(url)}">{escape(title)}</a>'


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


def build():
    rows = []
    for title, url, provider, label, topics, description, review, access in sorted(resources()):
        rows.append(f'''<article data-provider="{escape(provider)}" data-topics="{escape('|'.join(topics))}">
<span>{escape(topics[0])}</span>
<div>{escape(label)}</div>
<h2>{link(title, url)}</h2>
<p>{prose(description)}</p>
<small>{escape(review)}</small>
{f'<p class="access">{prose(access)}</p>' if access else ''}
</article>''')
    template = (ROOT / "site/index.html").read_text()
    output = ROOT / "_site"
    output.mkdir(exist_ok=True)
    (output / "index.html").write_text(template.replace("<!-- resources -->", "\n".join(rows)))
    print(f"Built {len(rows)} resources")


if __name__ == "__main__":
    build()
