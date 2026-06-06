#!/usr/bin/env python3
"""Convert the two legal markdown docs into clean, dependency-free static HTML.
No Jekyll, no build step on GitHub's side (.nojekyll) — what you see is what's served.
Reads source from ~/6fg-launch-prep/setup-guides/, writes HTML into this folder."""
import html
import os
import re

SRC = os.path.expanduser("~/6fg-launch-prep/setup-guides")
OUT = os.path.dirname(os.path.abspath(__file__))

PAGES = [
    ("privacy_policy.md", "privacy.html", "Privacy Policy — 6 Finger Ghosts"),
    ("terms_of_service.md", "terms.html", "Terms of Service — 6 Finger Ghosts"),
]

CSS = """
:root{color-scheme:light dark}
body{max-width:760px;margin:0 auto;padding:48px 22px 96px;
  font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
  color:#1a1a1a;background:#fff}
@media(prefers-color-scheme:dark){body{color:#e6e6e6;background:#111}a{color:#7cc4ff}}
h1{font-size:30px;margin:0 0 4px;line-height:1.2}
h2{font-size:20px;margin:34px 0 10px}
hr{border:0;border-top:1px solid #8884;margin:26px 0}
ul{padding-left:22px}li{margin:4px 0}
code{background:#8882;padding:1px 5px;border-radius:4px;font-size:90%}
em{color:#888}
a{color:#0a66c2}
.nav{margin-bottom:24px;font-size:14px}
.foot{margin-top:48px;font-size:13px;color:#888}
"""

def inline(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)
    # bare emails -> mailto
    t = re.sub(r"([\w.+-]+@[\w.-]+\.\w+)", r'<a href="mailto:\1">\1</a>', t)
    return t

def md_to_html(md):
    out, in_list = [], False
    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            if in_list: out.append("</ul>"); in_list = False
            continue
        if line.strip() == "---":
            if in_list: out.append("</ul>"); in_list = False
            out.append("<hr>"); continue
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            if in_list: out.append("</ul>"); in_list = False
            lvl = len(m.group(1)); out.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>"); continue
        if re.match(r"^[-*]\s+", line):
            if not in_list: out.append("<ul>"); in_list = True
            out.append(f"<li>{inline(re.sub(r'^[-*]\\s+','',line))}</li>"); continue
        if in_list: out.append("</ul>"); in_list = False
        out.append(f"<p>{inline(line)}</p>")
    if in_list: out.append("</ul>")
    return "\n".join(out)

def page(title, body):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{CSS}</style></head>
<body><div class="nav"><a href="./">← 6 Finger Ghosts</a></div>
{body}
<div class="foot"><a href="privacy.html">Privacy Policy</a> &middot; <a href="terms.html">Terms of Service</a></div>
</body></html>
"""

for src, out, title in PAGES:
    with open(os.path.join(SRC, src)) as f:
        body = md_to_html(f.read())
    with open(os.path.join(OUT, out), "w") as f:
        f.write(page(title, body))
    print(f"wrote {out}  ({os.path.getsize(os.path.join(OUT,out))} bytes)")

index = page("6 Finger Ghosts — Legal", """
<h1>6 Finger Ghosts</h1>
<p>Legal documents for the @6fingerghosts Instagram account and DM auto-responder service.</p>
<ul>
<li><a href="privacy.html">Privacy Policy</a></li>
<li><a href="terms.html">Terms of Service</a></li>
</ul>
<p>Contact: <a href="mailto:charles@6fingerghosts.com">charles@6fingerghosts.com</a></p>
""")
with open(os.path.join(OUT, "index.html"), "w") as f:
    f.write(index)
print(f"wrote index.html  ({os.path.getsize(os.path.join(OUT,'index.html'))} bytes)")
