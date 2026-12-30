"""Puts the PetsCoolStuff look on guides, blog posts, the author page and the company pages.

Run from the repo root: python3 .github/scripts/pet_look.py
Safe to run again: pages that already have the look are skipped. New posts from the blog bot get it automatically
(see .github/workflows/product-carousel.yml). Article text, links, search tags and web addresses are not changed.
The header and footer are copied from index.html. The blog list has its own template: templates/blog-index.html.tmpl.
"""
import pathlib
import re

V = "20261230b"
MARK = "/assets/css/pages.css"
SKIP = {"index.html", "blog/index.html"}
# Old page-layout styles that the new stylesheet replaces.
OLD_CSS = ('id="fs-footer-css"', 'id="brand-css"', 'id="hero-image-style"', 'id="gsx-visuals-style"', 'id="gsx-css"',
           'id="xg-css"', 'id="mp-style"', "{--text:#17211d", ".amz-post-picks", ".post{max-width", ".pt-hero{")
PHOTO = r'<figure class="[^"]*(?:hero-image|post-hero|gsx-hero)'


def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i) + len(b)]


home = pathlib.Path("index.html").read_text(encoding="utf-8")
FILTERS = cut(home, '<svg width="0"', "</svg>")
HEADER = cut(home, '<header class="top">', "</header>").replace('href="#', 'href="/#')
FOOTER = cut(home, "<footer>", "</footer>")
HOME_JS = re.search(r'<script src="/assets/js/home\.js[^>]*></script>', home).group(0)
HOME_CSS = re.search(r'<link rel="stylesheet" href="/assets/css/home\.css[^>]*>', home).group(0)
CSS = ('<link rel="preload" href="/assets/fonts/bagel-fat-one.woff2" as="font" type="font/woff2" crossorigin>'
       '<link rel="preload" href="/assets/fonts/figtree.woff2" as="font" type="font/woff2" crossorigin>'
       + HOME_CSS + '<link rel="stylesheet" href="/assets/css/pages.css?v=%s">' % V)
TOP = '<body class="pg"><a class="skip" href="#main">Skip to content</a>\n' + FILTERS + "\n" + HEADER + "\n"
FORM_JS = ('<script id="w3f-handler">document.querySelectorAll("form[data-w3f],form.fs-nl").forEach(function(f){f.addEventListener("submit",function(e){'
           'e.preventDefault();var b=f.querySelector("button"),m=f.querySelector(".w3f-msg")||f.appendChild(Object.assign(document.createElement("p"),{className:"w3f-msg"}));'
           'm.setAttribute("role","status");b.disabled=true;m.textContent="Sending";fetch(f.action,{method:"POST",headers:{Accept:"application/json"},body:new FormData(f)})'
           '.then(function(r){return r.json()}).then(function(d){if(!d||!d.success)throw 0;m.textContent="You are on the list.";f.reset()})'
           '.catch(function(){m.textContent="That did not send. Please try again or email agents@getservices.ai."}).then(function(){b.disabled=false})})});</script>')


def band(inner):
    """Puts the title (and what sits above it) in the yellow band, with the main photo overlapping its edge."""
    photo = re.search(PHOTO, inner)
    title = re.search(r"</h1>(?:\s*<p class=\"gv-meta\".*?</p>)?", inner, re.S).end()
    if photo and photo.start() > title:
        fig = cut(inner[photo.start():], "<figure", "</figure>")
        rest = inner[title:photo.start()] + inner[photo.start() + len(fig):]
        return '<div class="pg-head has-photo">%s</div>%s%s' % (inner[:title], fig, rest)
    return '<div class="pg-head">%s</div>%s' % (inner[:title], inner[title:])


def convert(path):
    s = path.read_text(encoding="utf-8")
    if MARK in s or 'http-equiv="refresh"' in s or "<main" not in s:
        return False
    a, z = s.index("<body"), s.index("</main>") + 7
    head, main, tail = s[:a], cut(s, "<main", "</main>"), s[z:]
    old_footer = re.search(r"<footer.*?</footer>", tail, re.S).group(0)
    if 'class="pt-hero"' in main:
        main = re.sub(r'<span class="kicker">.*?</span>', "", main)
    else:
        art = re.search(r"<article([^>]*)>(.*)</article>", main, re.S)
        extra = main[main.index("</article>", art.end() - 11) + 10:].replace("</div></main>", "").replace("</main>", "")
        kind = "" if ("hero-image" in main or 'class="toc"' in main or 'class="post"' in main) else ' class="simple"'
        main = '<main id="main"><article%s>%s</article>%s</main>' % (kind, band(art.group(2)), extra)
    head = re.sub(r"<style[^>]*>.*?</style>\s*", lambda m: "" if any(k in m.group(0) for k in OLD_CSS) else m.group(0), head, flags=re.S)
    main = re.sub(r"<style[^>]*>.*?</style>\s*", lambda m: "" if any(k in m.group(0) for k in OLD_CSS) else m.group(0), main, flags=re.S)
    head = re.sub(r'<link rel="stylesheet" href="/assets/css/styles\.css[^>]*>', "", head)
    head = head.replace("</head>", CSS + "\n</head>", 1)
    news = ""
    if "<form" in old_footer:
        news = '<section class="news" aria-label="Newsletter">' + cut(old_footer, '<div class="fs-nl-wrap">', "</form>") + "</div></section>\n"
    tail = tail.replace(old_footer, news + FOOTER, 1)
    tail = re.sub(r"(<!-- gs-powered-by -->\s*)?<div class=\"gs-powered-by\".*?</div>", "", tail.replace(FOOTER, "@@FOOTER@@", 1), flags=re.S).replace("@@FOOTER@@", FOOTER)
    tail = re.sub(r'<script id="w3f-handler">.*?</script>', "", tail, flags=re.S)
    tail = re.sub(r'<script src="/assets/js/site\.js[^>]*></script>', "", tail)
    tail = tail.replace("</footer>", "</footer>" + HOME_JS + (FORM_JS if news else ""), 1)
    path.write_text(head + TOP + main + tail, encoding="utf-8")
    return True


if __name__ == "__main__":
    done = 0
    for p in sorted(pathlib.Path(".").rglob("*.html")):
        if p.as_posix() in SKIP or any(part.startswith(".") for part in p.parts):
            continue
        try:
            done += convert(p)
        except Exception as e:  # leave a page it cannot read exactly as it was
            print("::warning::left as it was:", p, "-", repr(e))
    print("pages given the PetsCoolStuff look:", done)
