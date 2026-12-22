"""Print the escaped, self-contained report with the managed Chromium."""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

path = Path(sys.argv[1])
with sync_playwright() as engine:
    browser = engine.chromium.launch()
    page = browser.new_page(java_script_enabled=False, offline=True)
    page.set_content(path.read_text(encoding="utf-8"))
    page.pdf(
        path=path.with_suffix(".pdf"),
        format="A4",
        margin={"top": "15mm", "bottom": "15mm"},
    )
    browser.close()
