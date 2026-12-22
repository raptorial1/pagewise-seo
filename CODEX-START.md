# SEO for Codex

This is an additive adapter for AgricIDaniel/claude-seo v3.0.0 at
f599db7b1f4dbc3208ae0991792fc4b52181290a. The upstream engine and MIT license are preserved.
No model weights or account configuration are included.

## Run from a new checkout

Extract on Linux with Python 3.12 and a POSIX shell. Open the extracted
directory as a trusted Codex project after reviewing it. From its root run

```sh
./seo setup
./seo doctor
./seo audit https://example.com --max-pages 20
./seo review https://example.com --out output/first --pdf
./seo review https://example.com --before output/first/review.json --pdf
./seo review https://example.com --file saved.html
python3 -m unittest discover -s bridge
```

Use `./seo setup --skip-browser` if you only need JSON and HTML.
The default setup downloads dependencies and Chromium.

## Choosing a report

- `audit` crawls up to 100 pages by default. The static crawl checks internal
  links, titles, descriptions and sitemap coverage. Partial counts are lower bounds.
- `review` runs the detailed page checker on one URL or saved source. The Google
  AI search section applies [Google’s guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).
  Confirm indexing and snippet eligibility separately in Search Console.
- Both write under `output/` by default. Use `--out` with a new directory
  and add `--pdf` for a printable copy. No server is required.
- The [optional dashboard](optional/dashboard/README.md) accepts single-page
  review JSON. It is independent of the CLI reporting workflow.

Each review writes to a new
directory. Keep output private because evidence may contain page content.
Compare the same URL, input mode, headers coverage and rules version. Changes
track finding IDs, so counts and evidence can change within a persistent ID.
A finding disappearing does not prove a fix. Confirm intent and check rendered
pages separately for JS-heavy sites. PDF printing uses offline Chromium.

## Work with Codex

Read AGENTS.md and skills/seo/SKILL.md for routing. For a full site audit ask
Codex to follow skills/seo-audit/SKILL.md and its deliverables reference.
The review command covers one page only. Set both CLAUDE_PLUGIN_ROOT and
CLAUDE_SEO_DATA_DIR to the absolute repository root for direct script calls.
Run python3 bridge/sync.py after updating sources. Inspect generated changes
and remove obsolete entries if upstream renames a role or skill.

The 30 project skill links and 20 read-only role definitions depend on host
discovery. If unavailable, read relevant skills and agent Markdown inline.
The original plugin installer alone does not install this project adapter.
Claude hooks are unchanged and do not enforce controls in Codex. Role prompts
are guidance, not a security boundary. Keep credentials outside the workspace
and paid tools and external writes disabled until independently configured
and authorized. Review invokes only the original page checker and optional
local PDF printing. No analytics account or paid provider is required.
