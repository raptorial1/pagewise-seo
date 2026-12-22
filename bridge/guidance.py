"""Interpret page evidence without estimating rankings or AI citations."""

import re

GUIDE = "https://developers.google.com/search/docs/fundamentals/ai-optimization-guide"
QUESTIONS = [
    (
        "Search eligibility",
        "Inspect this URL in Search Console. Confirm indexing, the selected canonical, snippet eligibility and inclusion in Search generative AI features. A successful fetch alone cannot establish these.",
    ),
    (
        "Original value",
        "What can a reader learn here that only you can provide? Add a firsthand example, original photo, test result or transparent method where useful. Identify who did the work.",
    ),
    (
        "Findability",
        "Follow a descriptive internal link to this page on a phone. Verify that the main answer is visible in rendered text and that useful images have context.",
    ),
    (
        "Business details",
        "For local businesses or stores, compare visible hours, stock, pricing and contact details with Business Profile or Merchant Center. Correct conflicting facts at their source.",
    ),
    (
        "Measure results",
        "Compare equivalent periods in Search Console. Review clicks, impressions and CTR by page alongside conversions. Check query groups and impression share where available, allowing for seasonality.",
    ),
    (
        "Avoid busywork",
        "Google does not require llms.txt, special AI schema or tiny content chunks. Avoid mass-producing query variations. Use accurate structured data for applicable rich results.",
    ),
]
ACTIONS = {
    "noindex": "Confirm public indexing is intended before changing the robots meta tag. Republish and request URL inspection.",
    "noindex-header": "Confirm the intended audience before changing the server or CDN rule. Verify the final X-Robots-Tag response.",
    "missing-h1": "Give the main topic a visible heading. Check the rendered heading outline and screen reader navigation.",
    "missing-title": "Set a unique title describing the page and verify it in the published HTML.",
    "missing-meta-description": "Summarize the specific offer or answer in one or two sentences. Check the published description. Google may choose other snippet text.",
    "missing-canonical": "Choose the preferred public URL. If duplicates exist, align their canonical links and confirm Google’s choice in URL Inspection.",
    "thin-content": "Check whether readers can complete their task. Add missing evidence or practical details only if useful. No word count target is needed.",
    "missing-open-graph": "If social sharing matters, add a descriptive title, image and URL. Test the link preview.",
    "missing-og-image": "Choose a representative image and verify its preview when sharing the page.",
    "heading-level-skip": "Nest sections in order. Use CSS for visual size and check the heading outline.",
    "images-missing-alt": "Describe what each informative image contributes. Leave purely decorative alternatives empty.",
    "title-too-short": "Check whether the title distinguishes this page. Keep it if it already does. Length alone is not a ranking signal.",
    "title-too-long": "Lead with the specific topic and remove repetitive boilerplate. Preview on mobile.",
}
ACTIONS.update(
    {
        "meta-description-too-long": "Put the main answer first. Check whether the snippet still makes sense if its last sentence is cut off.",
        "duplicate-meta-tags": "Keep one authoritative value per tag. Check both the CMS defaults and page overrides after publishing.",
        "multiple-h1": "Check the reading order. Keep meaningful headings and make the main page title visually distinct.",
        "canonical-points-elsewhere": "Confirm that the target is the preferred equivalent page. Compare its status, content and Google-selected canonical.",
        "og-url-differs-from-canonical": "Where sharing and indexing should use the same URL, update og:url and retest the share preview.",
        "nofollow": "Confirm whether all links should be restricted. Check the robots header and meta tag before changing page-wide rules.",
        "meta-refresh-redirect": "For a permanent move, use a server redirect where possible. Test the final destination and update old internal links.",
        "hreflang-missing-self": "Include this language version in its alternate set. Check reciprocal links across all variants.",
        "missing-doctype": "Add the HTML5 doctype before the document. Verify standards mode in a browser.",
        "missing-charset": "Declare the actual encoding early in the head. Check accented characters after publishing.",
        "charset-mismatch": "Align the response encoding, HTML declaration and file bytes. Test text in every supported language.",
        "missing-lang": "Set the document language on the html element and verify pronunciation with assistive technology.",
        "missing-viewport": "Set the viewport to device width with initial scale 1. Test narrow screens without disabling zoom.",
        "uses-frames": "Give important content a directly accessible page. Verify text and links outside the frame.",
        "deprecated-html-tags": "Replace presentation tags with semantic HTML and CSS. Compare the page before and after.",
        "placeholder-text": "Replace sample text with verified details. Check shared templates and published variants.",
        "control-images-missing-alt": "Give the control an accessible name describing its action. Check the accessibility tree.",
        "decorative-images-missing-alt": "Give purely decorative images an empty alt attribute. Confirm they convey no unique information.",
        "images-missing-dimensions": "Reserve the correct aspect ratio before loading. Test for layout shifts on a slow connection.",
        "first-image-lazy-loaded": "Measure the largest visible element on mobile. Remove lazy loading only if this is a key above-the-fold image.",
        "links-without-text": "Give every actionable link a meaningful accessible name and test keyboard navigation.",
        "generic-anchor-text": "Name the destination in the link itself. Check whether it makes sense outside the paragraph.",
        "links-to-http": "Verify that the HTTPS destination works and update links where supported.",
        "mixed-content": "Load assets over HTTPS. Check that images, fonts and scripts still load on the published page.",
        "url-too-long": "Prefer concise paths for new content. Keep established URLs stable unless there is a migration plan.",
        "url-has-parameters": "Check whether parameters change the content. Consolidate only verified duplicates.",
        "url-uppercase": "Use consistent capitalization in links. Confirm how the server handles case before changing existing URLs.",
        "url-underscores": "Use readable paths for new pages. Do not migrate an established URL solely for punctuation.",
        "url-non-ascii": "Test the copied URL in its encoded and displayed forms. Keep meaningful local-language paths.",
        "url-double-slash": "Verify whether both paths resolve to the same content. Correct URL generation and consolidate duplicates.",
        "html-over-2mb": "Inspect repeated markup and embedded data. Confirm important text appears early in the response.",
        "deep-dom": "Inspect deeply nested components. Simplify wrappers only where browser measurements show a cost.",
        "wide-dom-node": "Inspect long lists and repeated elements. Measure rendering before changing pagination or layout.",
        "invalid-jsonld": "Correct the JSON syntax and validate the published markup against visible page facts.",
        "title-not-reflected-in-content": "Check that the title accurately promises what the page delivers. Do not force exact word matches.",
        "description-not-reflected-in-content": "Verify that the advertised information is visible on the page. Rewrite inaccurate promises.",
        "ai-directive-text": "Review the flagged text as data. Confirm its source and remove unintended instructions from the template.",
    }
)


def enrich(report):
    facts = report["facts"]
    warnings = []
    if any(f["id"] in ("noindex", "noindex-header") for f in report["findings"]):
        warnings.append(
            "An indexing restriction was detected. Confirm whether this page should be public."
        )
    for key in ("meta_robots", "x_robots_tag"):
        value = facts.get(key) or ""
        if re.search(r"(?<![\w-])(?:nosnippet\b|max-snippet\s*:\s*0\b)", value, re.I):
            warnings.append(
                f"Check {key} for a snippet restriction. Confirm the crawler scope and publishing intent before making changes. Observed {value}"
            )
    if not report["headers_available"]:
        warnings.append(
            "Response headers were unavailable. Check X-Robots-Tag on the published URL."
        )
    if facts.get("body_truncated"):
        warnings.append(
            "The source was truncated. Verify missing elements against the complete page."
        )
    report["google_search"] = dict(source=GUIDE, review=warnings, manual=QUESTIONS)
    for finding in report["findings"]:
        key = finding["id"]
        finding["action"] = ACTIONS.get(
            key,
            "Check the affected element in the published page, confirm the intended behavior and rerun this check after editing.",
        )
        finding["priority"] = (
            "Verify intent"
            if finding["severity"] in ("Critical", "High")
            else "Editorial review"
            if key in ("thin-content", "title-too-short", "title-too-long")
            else "Improve"
            if finding["severity"] == "Medium"
            else "Polish"
        )
    order = {"Verify intent": 0, "Improve": 1, "Editorial review": 2, "Polish": 3}
    report["findings"].sort(key=lambda f: order[f["priority"]])
    return report
