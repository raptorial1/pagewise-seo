# Optional dashboard

Open `optional/dashboard/dashboard.html` in a browser for the portable edition. Choose a saved
HTML file and enter its original address to run eight offline checks. These
cover indexing meta tags, title, viewport, first H1, description, canonical,
image alt attributes and social preview image. The example uses a fictitious
page. Use Import JSON for one or more full reports from the toolkit.

For live public URLs, start `./seo dashboard` from the repository root
after setup on Linux. Visit http://127.0.0.1:8765/ on that machine. Choose a
different port with `--port 8766`. Keep the service local. Stop with Ctrl+C.
It accepts HTTP and HTTPS addresses on standard ports and uses upstream
fetch protection. Avoid private addresses or URLs containing secrets.
Saved HTML is processed locally. No account or API key is needed.

- **Findings** lists evidence and actions. Filter by priority or expand a row.
- **Google AI search** flags potential indexing and snippet restrictions in
  available source fields. Check scope, including named crawlers, manually.
  The guide is https://developers.google.com/search/docs/fundamentals/ai-optimization-guide
- **Changes** compares the selected report with compatible earlier reviews.
  Use the same page, review mode and rules version. Check skipped tests separately.
- **Coverage** explains missing evidence. A fetch does not verify indexing,
  mobile rendering, search rankings or AI citation eligibility.

Use Print / PDF to print all sections. Download JSON to keep a baseline.
Dashboard history is held only in this tab. Import the previous report and
rerun after publishing. Reports can contain page text and URLs. Keep them private.
Single-page reviews are separate from the full-site workflow below.
