# Contributing to Pagewise SEO

If you found a false positive, include a small example of the HTML that triggered it, the exact command, the actual result and the expected result. Please redact customer data and private URLs before [opening an issue](https://github.com/raptorial1/pagewise-seo/issues).

For a change to the CLI or reports, add a regression test under `bridge/` and run the following on Linux with Python 3.12.

```sh
./seo setup --skip-browser
python3 -m unittest discover -s bridge
```

Use saved HTML fixtures for reproducible tests. Keep the dashboard optional. If you edit the upstream skill or agent definitions, run `python3 bridge/sync.py` and review the generated diff. Describe the user-visible change and the tests you ran in the pull request.
