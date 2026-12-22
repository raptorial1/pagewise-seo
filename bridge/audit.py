"""Summarize the original robots-aware site crawler without fetching pages twice."""

import argparse
import json
import subprocess
from html import escape
from pathlib import Path

from reports import ROOT, destination, write_report


def render(data):
    meta, summary = data["meta"], data["summary"]
    status = "Complete" if meta["crawl_complete"] else "Partial"
    rows = []
    for page in data["pages"]:
        fields = [
            page["url"],
            page.get("status") or "Unavailable",
            page.get("title") or "—",
            page.get("h1_count", "—"),
        ]
        rows.append(
            "<tr>"
            + "".join(f"<td>{escape(str(value))}</td>" for value in fields)
            + "</tr>"
        )
    issues = [
        (
            "Repair broken internal links",
            [
                f"{x['source_url']} → {x['target_url']} ({x['status']})"
                for x in summary["broken_internal_links"]
            ],
        ),
        ("Write a distinct page title", summary["missing_titles"]),
        ("Review missing descriptions", summary["missing_descriptions"]),
        ("Check internal links to sitemap pages", summary["orphan_urls"]),
        ("Verify sitemap coverage", summary["uncrawled_sitemap_urls"]),
    ]
    actions = []
    for label, items in issues:
        if items:
            actions.append(
                f"<h3>{label} ({len(items)})</h3><ul>"
                + "".join(f"<li>{escape(item)}</li>" for item in items)
                + "</ul>"
            )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Pagewise | Site crawl</title>
<style>body{{max-width:960px;margin:4% auto;padding:0 4%;color:#163e34;font:16px/1.5 system-ui;overflow-wrap:anywhere}}
h1{{border-top:6px solid #17634d;padding-top:15px}}table{{width:100%;table-layout:fixed;border-collapse:collapse}}
td,th{{padding:8px;text-align:left;border-bottom:1px solid #ccd9d3}}th{{background:#eff6ee}}tr{{break-inside:avoid}}
@media(max-width:600px){{table{{font-size:12px}}td,th{{padding:3px}}}}</style>
<h1>{escape(meta["canonical_host"])}</h1><b>{status} crawl · {meta["pages_crawled"]} pages · {meta["errors_count"]} errors · {meta["robots_skipped"]} skipped by robots.txt</b>
<p>{"Counts are lower bounds. " if status == "Partial" else ""}Coverage reflects discovered links and the configured crawl limits. Indexing, rendered content and rankings were not measured.</p>
<h2>Next steps</h2>{"".join(actions) or "<p>No issues in the selected categories. Check coverage and individual pages separately.</p>"}
<h2>Pages</h2><table><thead><tr><th style="width:38%">URL</th><th style="width:15%">HTTP</th><th>Title</th><th style="width:10%">H1s</th></tr></thead><tbody>{"".join(rows)}</tbody></table></html>"""


def main():
    p = argparse.ArgumentParser(prog="./seo audit", description=__doc__)
    p.add_argument("url")
    p.add_argument(
        "--max-pages", type=int, default=100, help="1–500 pages, default 100"
    )
    p.add_argument("--out", type=Path, help="New report directory")
    p.add_argument("--pdf", action="store_true", help="Also print a PDF with Chromium")
    args = p.parse_args()
    if not 1 <= args.max_pages <= 500:
        p.error("--max-pages must be between 1 and 500")
    folder = destination(p, args.out)
    result = subprocess.run(
        [
            ROOT / "scripts/claude-seo",
            "run",
            "crawl_site.py",
            args.url,
            "--max-pages",
            str(args.max_pages),
            "--json",
        ],
        stdout=subprocess.PIPE,
    )
    if result.returncode:
        raise SystemExit(result.stdout.decode(errors="replace") or result.returncode)
    data = json.loads(result.stdout)
    meta = data["meta"]
    if meta.get("crawl_blocked_reason") or not meta["pages_crawled"]:
        raise SystemExit(
            meta.get("crawl_blocked_reason")
            or "No pages could be crawled. Check the URL and robots.txt."
        )
    print(
        "Complete" if meta["crawl_complete"] else "Partial",
        f"crawl · {meta['pages_crawled']} pages · {meta['errors_count']} errors",
    )
    write_report(folder, "audit", data, render(data), args.pdf)


if __name__ == "__main__":
    main()
