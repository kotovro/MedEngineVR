"""REPORT.md -> self-contained HTML (для чтения в браузере без VS Code).

Картинки остаются относительными ссылками на figures/, поэтому HTML надо
держать рядом с каталогом figures/ (он и лежит в research/).
"""

from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
src = (ROOT / "REPORT.md").read_text(encoding="utf-8")

body = markdown.markdown(
    src,
    extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"],
)

CSS = """
:root { --fg:#1b1f24; --muted:#57606a; --line:#d0d7de; --accent:#0b5cad; --bg:#ffffff; }
* { box-sizing: border-box; }
body { margin:0; background:#f6f8fa; color:var(--fg);
       font: 16px/1.62 -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif; }
main { max-width: 1080px; margin: 0 auto; padding: 40px 28px 80px; background:var(--bg);
       box-shadow: 0 0 0 1px var(--line); }
h1 { font-size: 30px; line-height: 1.25; margin: 0 0 18px; }
h2 { font-size: 23px; margin: 42px 0 12px; padding-bottom: 6px; border-bottom: 1px solid var(--line); }
h3 { font-size: 18px; margin: 26px 0 8px; }
p, li { color: var(--fg); }
strong { font-weight: 650; }
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
table { border-collapse: collapse; width: 100%; margin: 16px 0 22px; font-size: 14px; display: block; overflow-x: auto; }
th, td { border: 1px solid var(--line); padding: 7px 9px; vertical-align: top; text-align: left; }
th { background: #f0f3f6; font-weight: 600; }
tr:nth-child(even) td { background: #fbfcfd; }
code { background:#eef1f4; padding: 1px 5px; border-radius: 4px; font-size: 13px; }
pre { background:#0d1117; color:#e6edf3; padding:14px 16px; border-radius:8px; overflow-x:auto; }
pre code { background:none; color:inherit; padding:0; }
blockquote { margin: 14px 0; padding: 8px 16px; border-left: 4px solid var(--line); color: var(--muted); }
img { max-width: 100%; border: 1px solid var(--line); border-radius: 6px; margin: 10px 0; }
hr { border:0; border-top:1px solid var(--line); margin: 32px 0; }
"""

html = f"""<!doctype html>
<html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MedEngineVR — исследование симуляции тела в реальном времени</title>
<style>{CSS}</style></head>
<body><main>
{body}
</main></body></html>
"""

out = ROOT / "REPORT.html"
out.write_text(html, encoding="utf-8")
print("written:", out, len(html) // 1024, "KB")
