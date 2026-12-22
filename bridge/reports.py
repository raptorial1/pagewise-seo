"""Shared file handling for the command-line reports."""

import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def destination(parser, requested):
    folder = requested or Path("output") / datetime.now(timezone.utc).strftime(
        "%Y%m%d-%H%M%S-%f"
    )
    if folder.exists():
        parser.error(f"Choose a new output directory. {folder} already exists.")
    return folder


def write_report(folder, name, data, html, pdf):
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    (folder / f"{name}.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    path = folder / f"{name}.html"
    path.write_text(html, encoding="utf-8")
    print(f"Report saved to {path}", flush=True)
    if pdf:
        runtime = Path(os.environ.get("CLAUDE_SEO_DATA_DIR", ROOT))
        env = dict(os.environ, PLAYWRIGHT_BROWSERS_PATH=str(runtime / "ms-playwright"))
        result = subprocess.run(
            [runtime / ".venv/bin/python", ROOT / "bridge/pdf_export.py", path], env=env
        )
        if result.returncode:
            raise SystemExit(
                "PDF export failed. HTML and JSON were saved. Run ./seo doctor to check Chromium."
            )
