"""Turns README.md into a standalone README.html for the release zip.

    python readme_to_html.py README.md dist\\README.html

Why an HTML copy at all: the README is the manual, and a screen reader
reads a .md file in Notepad as one long run of text. In a browser the same
document has real headings (H / 1-6 in NVDA and JAWS jump between them),
real tables and working in-page links - which is how a manual this long is
actually navigated without sight.

Needs the `markdown` package (pip install markdown). Exits with 2 when it is
missing, so the build can say so and still ship the .md.
"""

import html
import re
import sys

try:
    import markdown
except ImportError:
    print("readme_to_html: the 'markdown' package is not installed")
    sys.exit(2)


def slugify(value, separator):
    """GitHub's heading anchors, so the README's own [links](#...) work:
    lower case, punctuation dropped, spaces to hyphens."""
    value = re.sub(r"[^\w\- ]", "", value.strip().lower())
    return value.replace(" ", separator)


def main(src, dst):
    with open(src, encoding="utf-8") as f:
        text = f.read()

    # Screenshots are linked as github.com/.../blob/... - a page, not an
    # image. raw/ serves the file itself. The alt text is read either way.
    text = re.sub(r"(https://github\.com/[^/\s]+/[^/\s]+)/blob/", r"\1/raw/", text)

    body = markdown.markdown(
        text, extensions=["tables", "fenced_code", "toc", "sane_lists"],
        extension_configs={"toc": {"slugify": slugify}})

    title_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    title = title_match.group(1).strip() if title_match else "README"

    page = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<style>
  :root { color-scheme: light dark; }
  body { font: 16px/1.55 system-ui, "Segoe UI", sans-serif; max-width: 52rem;
         margin: 0 auto; padding: 1.5rem 1rem 4rem; }
  img { max-width: 100%%; height: auto; }
  pre, code { font-family: Consolas, "Cascadia Mono", monospace; }
  pre { overflow-x: auto; padding: .75rem; border: 1px solid #8884; }
  table { border-collapse: collapse; }
  th, td { border: 1px solid #8886; padding: .3rem .6rem; text-align: left;
           vertical-align: top; }
  blockquote { margin-left: 0; padding-left: 1rem; border-left: 4px solid #8886; }
  :focus { outline: 3px solid #FFC400; outline-offset: 2px; }
</style>
</head>
<body>
<main>
%s
</main>
</body>
</html>
""" % (html.escape(title), body)

    with open(dst, "w", encoding="utf-8") as f:
        f.write(page)
    print("readme_to_html: wrote %s" % dst)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])
