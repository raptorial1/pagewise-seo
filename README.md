# Pagewise SEO

**Catch SEO regressions before your next deploy. Verify the fixes after it.**

Pagewise is an open-source command-line toolkit for developers, site owners and SEO teams. Crawl a site, inspect one page or compare two versions of saved HTML. Each report shows the evidence, suggested next steps and anything the checker couldn't verify.

[Quick start](#quick-start) · [Run the demo](#try-the-before-and-after-demo) · [Codex guide](CODEX-START.md) · [Launch post](LAUNCH.md) · [MIT license](LICENSE)

```text
$ ./seo review https://trail.example/field-notes --file examples/field-notes-updated.html --before output/before/review.json

47 checks · 2 findings · 2 skipped
  Medium · missing-open-graph
  Medium · thin-content
  New · 0
  Still present · 2
  No longer detected · 5
  Coverage changed or unavailable · 0
```

That’s the comparison from the included demo. The original guide had seven findings. Five disappeared after editing the HTML. The guide is still short, so the report asks whether it answers the reader’s question. Google has no minimum word count.

## Quick start

Use Linux with Git and Python 3.12 including venv support. Setup downloads the Python dependencies. The core checks require no API key, AI subscription or running web server.

```sh
git clone https://github.com/raptorial1/pagewise-seo.git
cd pagewise-seo
./seo setup --skip-browser
./seo review https://example.com
```

Open the HTML report at the printed path. The JSON alongside it is your baseline for future comparisons. Run `./seo setup` without the flag to install Chromium for PDF export.

## Try the before-and-after demo

These commands use local files after setup. The example domain is fictional.

```sh
./seo review https://trail.example/field-notes \
  --file examples/field-notes.html --out output/before

./seo review https://trail.example/field-notes \
  --file examples/field-notes-updated.html \
  --before output/before/review.json --out output/after
```

Compare the [original HTML](examples/field-notes.html) with [the revision](examples/field-notes-updated.html). The second version adds a description, canonical URL and image alternative, improves the title and replaces “Click here” with a descriptive link. Both runs skip two checks because saved HTML lacks HTTP response headers.

Use a fresh output directory for each run. Comparisons track finding IDs, so inspect the evidence when the same warning appears twice.

## Pick the right check

| Goal | Command |
| --- | --- |
| Find broken links and missing titles across a site | `./seo audit https://example.com --max-pages 50` |
| Review an individual page with up to 49 source checks | `./seo review https://example.com` |
| Send a printable report to a client | `./seo review https://example.com --pdf` |
| Check your installation | `./seo doctor` |

The crawler respects robots.txt and reports partial coverage. Page reviews check source HTML and available response headers. Verify rendered behavior, field performance and actual indexing separately.

## What about AI search?

Pagewise flags possible indexing and snippet restrictions and includes a manual checklist based on [Google’s AI optimization guide](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide). It explains what to verify in Search Console. It cannot predict rankings or citations.

## Use it your way

- [Codex and CLI setup](CODEX-START.md) covers project skills, specialist definitions and integration limits.
- [Optional dashboard](optional/dashboard/README.md) lets you explore single-page reports in a browser.
- [Upstream documentation](UPSTREAM.md) explains Claude Code workflows. Its installer links target the original project.

## Help improve the checks

Found a false positive? [Open an issue](https://github.com/raptorial1/pagewise-seo/issues) with the command, a minimal HTML example and what you expected. Remove private URLs, account data and customer content first.

Run the adapter tests after setup with `python3 -m unittest discover -s bridge`.

## Credits

Pagewise SEO is an independent adaptation of [Claude SEO](https://github.com/AgriciDaniel/claude-seo) by Agrici Daniel and [contributors](CONTRIBUTORS.md). It preserves the upstream engine and [MIT license](LICENSE). Pagewise adds a standalone CLI, before-and-after reports, Codex project definitions and an optional dashboard.
