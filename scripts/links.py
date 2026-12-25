"""Advisory checks for reviewed URLs on the trusted default branch only."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
import ipaddress
import argparse
import os
import re
from pathlib import Path
import socket
import time
from urllib.parse import urldefrag, urlsplit

import requests

from catalog import load, normalize, overdue, urls


GUIDES = (Path("docs/COURSES_AND_BOOKS.md"), Path("docs/OPEN_COURSES.md"))


def discovery_links(guides, records):
    """Read the first cell of each guide row, keeping leads out of review counts."""
    seen = {normalize(r["website"]) for r in records}
    for guide in guides:
        for number, line in enumerate(guide.read_text(encoding="utf8").splitlines(), 1):
            line = line.strip()
            if not line.startswith("|") or line.startswith(("| Resource |", "| ---")):
                continue
            cell = line.split("|", 2)[1].strip()
            match = re.fullmatch(r"\[[^\]]+\]\((https://[^\s<>()|]+)\)", cell)
            if not match:
                raise ValueError(f"{guide}:{number}: expected one linked HTTPS title")
            url = match.group(1)
            key = normalize(url)
            if key in seen:
                raise ValueError(f"{guide}:{number}: duplicate discovery URL {url}")
            seen.add(key)
            yield url, guide.stem


def classify(code, body):
    if code in (404, 410):
        return "possibly broken"
    if code in (401, 403, 407, 451):
        return "restricted or blocked"
    if code == 429:
        return "rate limited"
    if 300 <= code < 400:
        return "redirect"
    if code >= 500 or code == 408:
        return "temporary failure"
    if code != 200:
        return "unexpected response"
    body = body.lower()
    if any(s in body for s in (b'type="password"', b"sign in to continue", b"login required")):
        return "possible login"
    if any(s in body for s in (b"enable javascript", b"just a moment...", b"requires javascript")):
        return "possible JS or challenge"
    if any(s in body for s in (b"<title>404", b"<title>page not found")):
        return "possible soft 404"
    return "responded"


def check(url):
    host = urlsplit(url).hostname
    try:
        addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
            return "blocked address", "-"
        with requests.Session() as client:
            client.trust_env = False
            client.headers["User-Agent"] = "AwesomeUniversityLinkCheck/1.0 (+https://github.com/annasehgal/awesome-university)"
            with client.get(url, allow_redirects=False, stream=True, timeout=(5, 10)) as r:
                body = next(r.iter_content(32768), b"") if "html" in r.headers.get("Content-Type", "") else b""
                return classify(r.status_code, body), str(r.status_code)
    except (requests.RequestException, OSError, UnicodeError, ValueError) as exc:
        return "network or TLS error", type(exc).__name__


def batch(items):
    results = []
    limited = False
    for i, u in enumerate(items):
        if limited:
            results.append(("deferred after 429", "-", u))
            continue
        if i:
            time.sleep(1)
        label, code = check(u)
        limited = code == "429"
        results.append((label, code, u))
    return results


def url_owners(providers, platforms, records):
    owners = defaultdict(set)
    for r in records:
        for u in urls(r):
            owners[urldefrag(u).url].add(r["id"])
    for group, field in [(providers, "lead"), (platforms, "url")]:
        for name, p in group.items():
            if p[field]:
                owners[urldefrag(p[field]).url].add(name)
    for url, guide in discovery_links(GUIDES, records):
        owners[urldefrag(url).url].add(guide)
    return owners


def coverage(owners, snapshot):
    checked = set(re.findall(r"<(https://[^>]+)>", snapshot))
    current = {u.replace("|", "%7C") for u in owners}
    return current - checked, checked - current


def report():
    providers, platforms, _, records, warnings = load()
    owners = url_owners(providers, platforms, records)
    hosts = defaultdict(list)
    for url in sorted(owners):
        hosts[urlsplit(url).hostname].append(url)
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = sorted(item for group in pool.map(batch, hosts.values()) for item in group)
    counts = Counter(label for label, _, _ in results)
    today = date.today()
    revision = os.environ.get("GITHUB_SHA", "local checkout")
    lines = ["# Link review", "", f"Run on {today} across {len(results)} distinct URLs. "
             "Includes discovery leads. A response says nothing about course quality or availability. "
             "Redirects are left for manual review. No verification dates changed.", "",
             f"Source revision: `{revision}`.", "",
             '[Read the manual link reviews](LINK_REVIEW_NOTES.md).', "", "## Summary", ""]
    lines.extend(f"- {k.capitalize()} — {v}" for k, v in sorted(counts.items()))
    lines.extend(["", "## Evidence older than 180 days", ""])
    lines.extend(f"- {rid}" for rid in overdue(records, today) or ["None"])
    lines.extend(["", "## Metadata flags", ""] + [f"- {w}" for w in warnings or ["None"]])
    for ok, title in [(False, "Review queue"), (True, "Other responses")]:
        lines.extend(["", "## "+title, "", "| Result | HTTP or error | Record or lead | URL |",
                      "| --- | --- | --- | --- |"])
        for label, code, u in results:
            if (label == "responded") == ok:
                safe = u.replace("|", "%7C")
                lines.append(f"| {label} | {code} | {', '.join(sorted(owners[u]))} | <{safe}> |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--coverage", action="store_true", help="Compare URLs offline without changing files")
    args = parser.parse_args()
    path = Path("docs/LINK_REPORT.md")
    if args.coverage:
        providers, platforms, _, records, _ = load()
        owners = url_owners(providers, platforms, records)
        pending, obsolete = coverage(owners, path.read_text(encoding="utf8"))
        print(f"{len(owners)} current URLs, {len(pending)} pending, {len(obsolete)} obsolete")
        for u in sorted(pending):
            print("Pending:", u)
    else:
        path.write_text(report(), encoding="utf8")
