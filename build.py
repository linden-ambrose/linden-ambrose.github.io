#!/usr/bin/env python3
"""Static site generator for this portfolio (stdlib only).

    python3 build.py

Reads content/site.json and writes index.html, projects/<slug>.html and
experience/<slug>.html. Commit the generated HTML: GitHub Pages serves it as-is.

To add a project or role, add an object to "projects" / "experience" in
content/site.json and re-run. Optional project fields:
  "images": [{"src": "assets/projects/x.png", "alt": "...", "caption": "..."}]
  "links":  [{"label": "Code", "href": "https://..."}]
The first image of a project is also shown beside its card on the home page.
Layout takes its structure and spacing from v4.brittanychiang.com (fixed top bar,
edge rails, numbered section headings, tabbed experience, alternating projects);
no code or assets were copied.
"""
import json
import os
import re
from datetime import date
from urllib.parse import quote
from html import escape as e

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "content", "site.json"), encoding="utf-8"))
NAME = SITE["name"]
L = SITE["links"]

HEAD_SCRIPT = ("(function(){var d=document.documentElement;d.classList.add('js');try{var t=localStorage.getItem('theme');"
               "if(!t)t=matchMedia('(prefers-color-scheme: dark)').matches?'dark':'light';"
               "d.dataset.theme=t}catch(e){}})()")

NAV = [("About", "about"), ("Experience", "experience"), ("Projects", "projects"), ("Contact", "contact")]


def svg(inner):
    return ('<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{inner}</svg>')


ICONS = {
    "github": svg('<path d="M9 19c-5 1.5-5-2.5-7-3m14 6v-3.87a3.37 3.37 0 0 0-.94-2.61c3.14-.35 6.44-1.54 6.44-7A5.44 5.44 0 0 0 20 4.77 5.07 5.07 0 0 0 19.91 1S18.73.65 16 2.48a13.38 13.38 0 0 0-7 0C6.27.65 5.09 1 5.09 1A5.07 5.07 0 0 0 5 4.77a5.44 5.44 0 0 0-1.5 3.78c0 5.42 3.3 6.61 6.44 7A3.37 3.37 0 0 0 9 18.13V22"/>'),
    "mail": svg('<path d="M4 4h16a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2z"/><path d="M22 6l-10 7L2 6"/>'),
    "file": svg('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>'),
}
SUN = ('<svg class="i-sun" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
       'stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/>'
       '<path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>')
MOON = ('<svg class="i-moon" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" '
        'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>')


def split_items(text):
    """Split 'a, b (c, d), e' on commas that are not inside parentheses."""
    out, depth, cur = [], 0, ""
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def monogram():
    initials = "".join(w[0] for w in NAME.split()[:2]).upper()
    return initials


def page(title, description, body, root, current=None):
    cur = ' aria-current="page"'
    menus = {
        "experience": [(f"experience/{x['slug']}.html", x["tab"]) for x in SITE["experience"]],
        "projects": [(f"projects/{p['slug']}.html", p["title"]) for p in SITE["projects"]],
    }
    lis = []
    for i, (label, sid) in enumerate(NAV, 1):
        link = (f'<a href="{root}index.html#{sid}"{cur if sid == current else ""}>'
                f'<span class="num">{i:02d}.</span> {label}</a>')
        if sid in menus:
            entries = "\n".join(f'            <li><a href="{root}{href}">{e(text)}</a></li>' for href, text in menus[sid])
            lis.append(f'''        <li class="has-menu">
          {link}<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="menu-{sid}" aria-label="{label}: show pages"><svg viewBox="0 0 10 6" width="10" height="6" aria-hidden="true"><path d="M1 1l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
          <ul class="menu" id="menu-{sid}">
{entries}
          </ul>
        </li>''')
        else:
            lis.append(f"        <li>{link}</li>")
    items = "\n".join(lis)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <meta name="color-scheme" content="light dark">
  <link rel="icon" type="image/svg+xml" href="{root}assets/favicon.svg">
  <script>{HEAD_SCRIPT}</script>
  <link rel="preload" href="{root}assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{root}style.css">
</head>
<body>
  <a class="skip" href="#content">Skip to content</a>
  <header class="site-header">
    <nav class="topbar" aria-label="Primary">
      <a class="logo" href="{root}index.html" aria-label="{e(NAME)}, home">{monogram()}</a>
      <ul class="topnav">
{items}
      </ul>
      <a class="btn btn-sm resume-link" href="{root}{e(L['resume'])}">Résumé</a>
      <button class="theme-toggle" type="button" aria-label="Toggle color theme">{SUN}{MOON}</button>
    </nav>
  </header>

  <aside class="rail rail-left" aria-label="Social links">
    <ul>
      <li><a href="{e(L['github'])}" aria-label="GitHub">{ICONS['github']}</a></li>
      <li><a href="mailto:{e(L['email'])}" aria-label="Email">{ICONS['mail']}</a></li>
      <li><a href="{root}{e(L['resume'])}" aria-label="Résumé (PDF)">{ICONS['file']}</a></li>
    </ul>
  </aside>
  <aside class="rail rail-right" aria-label="Email">
    <a href="mailto:{e(L['email'])}">{e(L['email'])}</a>
  </aside>

{body}
  <script src="{root}script.js"></script>
</body>
</html>
"""


def heading(num, text, tag="h2"):
    return f'<{tag} class="section-title"><span class="num">{num:02d}.</span> {e(text)}</{tag}>'


def footer(root):
    return f"""  <footer class="site-footer">
    <p>© {date.today().year} {e(NAME)}</p>
  </footer>"""


def about_block():
    ed = SITE["education"]
    intro = SITE["intro"]
    def rich(t):  # "\n" starts a new line and **text** is bold; everything else is escaped as usual
        parts = e(t).split("**")
        t = "".join(p if i % 2 == 0 else f"<strong>{p}</strong>" for i, p in enumerate(parts))
        return t.replace("\n", "<br>")
    recent = "".join(f'<p>{rich(t)}</p>' for t in intro[1:])
    ed_list = "\n".join(f"            <li>{e(d)}</li>" for d in ed["details"])
    groups = ""
    for label, text in SITE["skills"]:
        li = "\n".join(f"              <li>{e(x)}</li>" for x in split_items(text))
        groups += f'''          <div class="skill-group">
            <h3>{e(label)}</h3>
            <ul class="marker-list cols">
{li}
            </ul>
          </div>
'''
    photo = SITE.get("photo")
    fig = ""
    if photo and os.path.exists(os.path.join(ROOT, photo)):
        fig = f'''
        <figure class="photo"><div class="photo-frame"><img src="{e(photo)}" alt="Headshot of {e(NAME)}" width="300" height="375"></div></figure>'''
    return f"""    <section id="about" class="section about">
      {heading(1, "About")}
      <div class="about-grid{' has-photo' if fig else ''}">
        <div class="about-text">
          {recent}
          <div class="edu">
            <p class="edu-school">{e(ed['school'])}</p>
            <p class="mono-sm">{e(ed['degree'])}</p>
            <p class="mono-sm"><strong>{e(ed['gpa'])}</strong></p>
            <p class="mono-sm">{e(ed['dates'])} · {e(ed['location'])}</p>
            <ul class="marker-list">
{ed_list}
            </ul>
          </div>
        </div>{fig}
      </div>
      <div class="skills">
{groups}      </div>
    </section>
"""


def experience_block():
    tabs, panels = [], []
    for i, x in enumerate(SITE["experience"]):
        sel = i == 0
        tabs.append(f'          <button role="tab" id="tab-{x["slug"]}" aria-controls="panel-{x["slug"]}" '
                    f'aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" type="button">{e(x["tab"])}</button>')
        li = "\n".join(f"              <li>{e(b)}</li>" for b in x["bullets"])
        panels.append(f'''        <div role="tabpanel" id="panel-{x["slug"]}" aria-labelledby="tab-{x["slug"]}" class="panel">
          <h3>{e(x["title"])} <span class="at">@ {e(x["org"])}</span></h3>
          <p class="mono-sm">{e(x["dates"])} · {e(x["location"])}</p>
          <ul class="marker-list">
{li}
          </ul>
          <p class="more"><a href="experience/{x["slug"]}.html">Details <span aria-hidden="true">→</span></a></p>
        </div>''')
    return f"""    <section id="experience" class="section experience">
      {heading(2, "Experience")}
      <div class="tabs">
        <div class="tab-list" role="tablist" aria-label="Roles">
{chr(10).join(tabs)}
        </div>
        <div class="tab-panels">
{chr(10).join(panels)}
        </div>
      </div>
    </section>
"""


def projects_block():
    out = []
    for p in SITE["projects"]:
        stack = "\n".join(f"            <li>{e(s)}</li>" for s in p.get("stack", []))
        meta = " · ".join(x for x in (p["dates"], p.get("status")) if x)
        links = "".join(f'<a href="{e(l["href"])}">{e(l["label"])} ↗</a>' for l in p.get("links", []))
        links_html = f'\n          <p class="project-links">{links}</p>' if links else ""
        img = ""
        if p.get("images"):
            im = p["images"][0]
            img = f'\n        <div class="project-image"><img src="{e(im["src"])}" alt="{e(im.get("alt", ""))}" loading="lazy"></div>'
        out.append(f"""      <li class="project{' has-image' if img else ''}">
        <div class="project-content">
          <p class="overline">{e(p['kind'])}</p>
          <h3 class="project-title"><a href="projects/{p['slug']}.html">{e(p['title'])}<span class="arrow" aria-hidden="true">→</span></a></h3>
          <div class="project-card"><p>{e(p['summary'])}</p></div>
          <ul class="stack">
{stack}
          </ul>
          <p class="mono-sm project-meta">{e(meta)}</p>{links_html}
        </div>{img}
      </li>""")
    return f"""    <section id="projects" class="section projects">
      {heading(3, "Projects")}
      <ol class="project-list">
{chr(10).join(out)}
      </ol>
    </section>
"""


def home():
    h = SITE["hero"]
    c = SITE["contact"]
    body = f"""  <main id="content">
    <section class="hero">
      <p class="overline">{e(h['label'])}</p>
      <h1>{e(NAME)}.</h1>
      <p class="tagline">{e(h['tagline'])}</p>
      <p class="hero-text">{e(SITE['intro'][0])}</p>
      <a class="btn" href="#projects">{e(h['cta'])}</a>
    </section>

{about_block()}
{experience_block()}
{projects_block()}
    <section id="contact" class="section contact">
      <p class="overline"><span class="num">04.</span> Contact</p>
      <h2 class="contact-title">{e(c['title'])}</h2>
      <p>{e(c['text'])}</p>
      <p class="contact-actions"><a class="btn btn-lg" href="mailto:{e(L['email'])}">Email me</a> <a class="btn btn-lg" href="{e(L['resume'])}">Résumé (PDF)</a></p>
      <p class="mono-sm">{e(SITE['location'])}</p>
    </section>
  </main>
{footer("")}"""
    return page(NAME, SITE["description"], body, "", None)


def facts(rows):
    return "\n".join(f"          <div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>" for k, v in rows if v)


def figures(items):
    if not items:
        return ""
    out = []
    for im in items:
        cap = f"\n          <figcaption>{e(im['caption'])}</figcaption>" if im.get("caption") else ""
        out.append(f'        <figure>\n          <img src="../{e(im["src"])}" alt="{e(im.get("alt", ""))}" loading="lazy">{cap}\n        </figure>')
    return '\n        <section class="detail-block">\n          <h2>Figures</h2>\n' + "\n".join(out) + "\n        </section>"


def showcase(items, root):
    """Full-width rows that alternate media left/right, each with a text field opposite."""
    rows, media_rows = [], 0
    for it in items:
        if it["type"] == "text":  # full-width text row with no media; does not affect the left/right alternation
            label = f'<p class="overline">{e(it["label"])}</p>' if it.get("label") else ""
            body = "".join("<p>" + e(t.strip()) + "</p>" for t in it.get("text", "").split("\n\n") if t.strip())
            rows.append(f'''        <div class="show-row show-row-text">
          <div class="show-text">
            {label}
            <div class="show-cols">{body}</div>
          </div>
        </div>''')
            continue
        flip = media_rows % 2 == 1
        media_rows += 1
        src = root + quote(it["src"])
        w, h = it.get("width"), it.get("height")
        dims = f' width="{w}" height="{h}"' if w and h else ""
        if it["type"] == "video":
            poster = f' poster="{root + quote(it["poster"])}"' if it.get("poster") else ""
            media = (f'<video controls playsinline preload="metadata"{poster}{dims} aria-label="{e(it.get("alt", ""))}">'
                     f'<source src="{src}" type="video/mp4">'
                     f'Your browser cannot play this video. <a href="{src}">Download it</a>.</video>')
            cls = "media media-video"
        else:
            im = f'<img src="{src}" alt="{e(it.get("alt", ""))}"{dims} loading="lazy">'
            if it.get("zoom"):
                im = f'<a class="zoom" href="{src}" target="_blank" rel="noopener" title="Open full size">{im}</a>'
            media = f'<div class="surface">{im}</div>'
            cls = "media" + (" media-crop" if it.get("crop") else "")
        label = f'<p class="overline">{e(it["label"])}</p>' if it.get("label") else ""
        rows.append(f"""        <div class="show-row{' show-row-wide' if it.get('wide') else ''}{' flip' if flip else ''}">
          <figure class="{cls}">{media}</figure>
          <div class="show-text">
            {label}
            {"".join("<p>" + e(t.strip()) + "</p>" for t in it.get("text", "").split("\n\n") if t.strip())}
          </div>
        </div>""")
    return '\n      <div class="showcase">\n' + "\n".join(rows) + "\n      </div>"


def detail(item, kind):
    bullets = "\n".join(f"            <li>{e(b)}</li>" for b in item["bullets"])
    if kind == "projects":
        back, heading_text = "projects", "Highlights"
        lead = item["summary"]
        rows = [("Type", item["kind"]), ("Dates", item["dates"]), ("Status", item.get("status", "")),
                ("Stack", ", ".join(item.get("stack", [])))]
        extra = figures(item.get("images"))
        links = ""
        if item.get("links"):
            links = '\n          <p class="project-links">' + "".join(
                f'<a href="{e(l["href"])}">{e(l["label"])} ↗</a>' for l in item["links"]) + "</p>"
    else:
        back, heading_text = "experience", "Highlights"
        lead = item["org"]
        rows = [("Dates", item["dates"]), ("Location", item["location"])]
        extra, links = "", ""
    wide = bool(item.get("showcase"))
    show_html = showcase(item["showcase"], "../") if wide else ""
    label = "Project" if kind == "projects" else "Experience"
    if wide:
        # Showcase pages: no facts table or highlights; the date sits in the line above the title.
        eyebrow = f'{label} <span class="eyebrow-date">· {e(item["dates"])}</span>'
        info = ""
    else:
        eyebrow = label
        info = f"""
      <dl class="facts">
{facts(rows)}
      </dl>
      <section class="detail-block">
        <h2>{heading_text}</h2>
        <ul class="marker-list">
{bullets}
        </ul>
      </section>"""
    body = f"""  <main id="content" class="detail{' detail-wide' if wide else ''}">
    <a class="back" href="../index.html#{back}"><span aria-hidden="true">←</span> Back to {back}</a>
    <article>
      <header class="detail-head">
        <p class="overline">{eyebrow}</p>
        <h1 class="page-title">{e(item['title'])}</h1>
        <p class="lead">{e(lead)}</p>{links}
      </header>{info}{extra}{show_html}
    </article>
  </main>
{footer("../")}"""
    return page(f"{item['title']} — {NAME}", item["summary"], body, "../", back)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(text)
    print("wrote", rel)


def favicon():
    """Solid green rounded square with dark-grey monogram (bold, with a stroke to thicken the letters)."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
            '<rect width="32" height="32" rx="7" fill="#09b358"/>'
            '<text x="16" y="22.8" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="19.5" font-weight="900" fill="#2c2f2e" stroke="#2c2f2e" stroke-width="0.7" stroke-linejoin="round">{e(monogram())}</text></svg>\n')


if __name__ == "__main__":
    write("assets/favicon.svg", favicon())
    write("index.html", home())
    for kind in ("projects", "experience"):
        for item in SITE[kind]:
            write(f"{kind}/{item['slug']}.html", detail(item, kind))
