from unittest import TestCase

from guidance import ACTIONS, enrich


class GuidanceTest(TestCase):
    def test_meta_and_header(self):
        for key in ("meta_robots", "x_robots_tag"):
            for value, expected in [
                ("nosnippet", 1),
                ("MAX-SNIPPET: 0", 1),
                ("max-snippet:-1", 0),
                ("max-snippet:30", 0),
                ("max-image-preview:none", 0),
            ]:
                report = dict(facts={key: value}, headers_available=True, findings=[])
                self.assertEqual(
                    len(enrich(report)["google_search"]["review"]), expected
                )

    def test_priority(self):
        findings = [
            dict(id=x, severity="Medium") for x in ("thin-content", "missing-h1")
        ]
        report = enrich(dict(facts={}, findings=findings, headers_available=False))
        self.assertEqual(report["findings"][0]["id"], "missing-h1")
        self.assertIn("unavailable", report["google_search"]["review"][0])
        self.assertTrue(all(f["action"] == ACTIONS[f["id"]] for f in findings))
