# Introducing Pagewise SEO — see what changed after you ship

You fixed the canonical tag, rewrote the title and pushed the new template. Did the fixes make it into the HTML your site actually serves?

**Pagewise SEO lets you check a page before and after a deploy, right from your terminal.** Save the first report, run the check again and see which findings are new, which remain and which disappeared. If a check had to be skipped, Pagewise tells you.

Here's the result from the two versions of a hiking guide included in the repo.

```text
                        Before    After
Checks run                  47       47
Findings                     7        2
Checks skipped               2        2
```

Five warnings disappeared. The two that stayed are the interesting part. The guide is short and has no social preview metadata. Would you add another paragraph just to clear a warning? I'd check whether a hiker can make a better decision after reading it. That's why Pagewise shows the evidence and suggests what to check next.

## Try it on a page you care about

On Linux with Python 3.12, run the following from the project directory.

```sh
./seo setup --skip-browser
./seo review https://example.com --out output/before
```

Make your change, publish it and run the comparison against the same URL.

```sh
./seo review https://example.com --before output/before/review.json
```

**No API key or subscription required.** Open the HTML report, pass the JSON to your own tools or run a site crawl to find broken internal links. Prefer to try it offline? The [included demo](https://github.com/raptorial1/pagewise-seo#try-the-before-and-after-demo) walks through both versions of the hiking guide.

Pagewise is an MIT-licensed adaptation of [Claude SEO by Agrici Daniel](https://github.com/AgriciDaniel/claude-seo). Thanks to Daniel and the upstream contributors for the engine behind these checks.

**What’s one SEO regression you wish you’d caught before launch?** Share a small, anonymized example in [Issues](https://github.com/raptorial1/pagewise-seo/issues). A few lines of HTML and the result you expected are especially useful.
