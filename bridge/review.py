"""Report on upstream page checks without modifying the managed runtime."""

import argparse
import json
import subprocess
from datetime import datetime, timezone
from html import escape
from pathlib import Path

from guidance import GUIDE, enrich
from reports import ROOT, destination, write_report


def changes(old, new):
    for key in ("url", "source", "headers_available", "thresholds"):
        if old[key] != new[key]:
            raise ValueError(f"Cannot compare different {key} values")
    if any(r["facts"].get("body_truncated") for r in (old, new)):
        raise ValueError("Cannot compare truncated pages")

    def ids(report, key):
        return {item["id"] for item in report[key]}

    a, b = (ids(r, "findings") for r in (old, new))
    skipped = ids(old, "not_checked") | ids(new, "not_checked")
    return {
        "New": sorted(b - a - skipped),
        "Still present": sorted(a & b),
        "No longer detected": sorted(a - b - skipped),
        "Coverage changed or unavailable": sorted((a ^ b) & skipped),
    }


def safe(value):
    return escape(str(value))


def render(r):
    summary = r["summary"]
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>SEO | Page review</title><style>
body{margin:4% auto;padding:0 5%;max-width:820px;font:17px/1.55 system-ui;color:#162e40;overflow-wrap:anywhere}
header{border-top:6px solid #008578}small,b{color:#006c61}h1{line-height:1.15}
article{break-inside:avoid;border-top:1px solid #ccd8df;padding:16px 0}
code{display:block;background:#eff5f6;padding:12px}strong{color:#a33421}
@media print{body{font-size:11pt}}</style><header><p>SEO &nbsp; / &nbsp; PAGE REVIEW</p>""",
        f"<h1>{safe(r['url'])}</h1>{safe(r['created'])} · {safe(r['source'])} · ",
        f"{summary['checks_run']} checks run · {summary['total']} findings</header>",
        "<p>Source HTML only. Rankings, field performance and rendered content were not measured.</p>",
    ]
    if r["facts"].get("body_truncated"):
        parts.append(
            "<strong>Partial response. Missing elements may be outside the captured HTML.</strong>"
        )
    for label, items in r.get("changes", {}).items():
        parts.append(f"<p><b>{label}</b> · {safe(', '.join(items) or 'None')}</p>")
    if "google_search" in r:
        parts.append("<h2>Google AI search</h2>")
        for warning in r["google_search"]["review"]:
            parts.append(f"<p><strong>{safe(warning)}</strong></p>")
        parts.append(
            f'<p>Indexing and visibility require separate verification. <a href="{GUIDE}">Google guidance</a></p>'
        )
    parts.append("<h2>Review in priority order</h2>")
    for f in r["findings"]:
        parts.append(f"""<article><b>{safe(f["severity"])}</b> · {safe(f["id"])}
<p>{safe(f["message"])}</p><code>{safe(f["evidence"])}</code><p>{safe(f.get("action", ""))}</p></article>""")
    parts.append("<h2>Checks skipped</h2>")
    for f in r["not_checked"]:
        parts.append(f"<p>{safe(f['id'])} · {safe(f['reason'])}</p>")
    for title, note in r.get("google_search", {}).get("manual", []):
        parts.append(f"<article><b>{safe(title)}</b><p>{safe(note)}</p></article>")
    parts.append("</html>")
    return "\n".join(parts)


def main():
    p = argparse.ArgumentParser(
        prog="./seo review",
        description="Check one page and save HTML and JSON reports.",
    )
    p.add_argument("url")
    p.add_argument("--file", type=Path)
    p.add_argument("--before", type=Path)
    p.add_argument("--pdf", action="store_true")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    folder = destination(p, args.out)
    cmd = [str(ROOT / "scripts/claude-seo"), "run", "page_checks.py"]
    cmd += (
        ["--file", str(args.file), "--base-url", args.url]
        if args.file
        else ["--url", args.url]
    )
    proc = subprocess.run(cmd, stdout=subprocess.PIPE)
    if proc.returncode:
        raise SystemExit(proc.stdout.decode(errors="replace") or proc.returncode)
    r = json.loads(proc.stdout)
    if "error" in r:
        p.error(r["error"])
    now = datetime.now(timezone.utc)
    r["created"] = now.isoformat(timespec="seconds")
    if args.before:
        try:
            r["changes"] = changes(json.loads(args.before.read_text()), r)
        except (KeyError, TypeError, ValueError, OSError) as exc:
            p.error(str(exc))
    enrich(r)
    report = render(r)
    write_report(folder, "review", r, report, args.pdf)
    print(
        f"{r['summary']['checks_run']} checks · {len(r['findings'])} findings · {len(r['not_checked'])} skipped"
    )
    for item in r["findings"][:3]:
        print(f"  {item['severity']} · {item['id']}")
    if args.before:
        for label, items in r["changes"].items():
            print(f"  {label} · {len(items)}")


if __name__ == "__main__":
    main()
