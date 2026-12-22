from unittest import TestCase

from audit import render


class SiteReportTest(TestCase):
    def test_partial_crawl_and_escaped_content(self):
        data = {
            "meta": dict(
                canonical_host="example.org",
                crawl_complete=False,
                pages_crawled=1,
                errors_count=0,
                robots_skipped=0,
            ),
            "summary": dict(
                broken_internal_links=[],
                missing_titles=[],
                missing_descriptions=["https://example.org/"],
                orphan_urls=[],
                uncrawled_sitemap_urls=[],
            ),
            "pages": [
                dict(
                    url="https://example.org/",
                    status=200,
                    title="<script>alert(1)</script>",
                )
            ],
        }
        html = render(data)
        self.assertIn("Partial crawl", html)
        self.assertIn("Review missing descriptions (1)", html)
        self.assertNotIn("<script>", html)
