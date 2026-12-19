#!/usr/bin/env python3
"""Génère le site statique : python3 build.py
Chaque livre = un fichier .md dans livres_src/ (avec un en-tête entre --- ).
Sortie : fichiers HTML à la racine du dossier."""
import re, html, json, pathlib, markdown
ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "livres_src"
SITE_NAME = "Ma bibliothèque de notes"

CSS = r"""
:root{--bg:#f3f4f7;--card:#fff;--ink:#14161c;--muted:#5b6070;--accent:#4f46e5;--line:#e4e6ee}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:var(--accent)}
.wrap{max-width:980px;margin:0 auto;padding:20px 16px 80px}
.top{display:flex;align-items:center;gap:12px;margin-bottom:18px}
.top a.home{text-decoration:none;font-size:22px}
.top .name{font-weight:700;color:var(--muted)}
/* accueil */
.tools{display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between;margin-bottom:20px}
.tools input{flex:1 1 260px;padding:11px 14px;border:1px solid var(--line);border-radius:10px;font:inherit;background:#fff}
.sort{display:flex;align-items:center;gap:8px;color:var(--muted);font-size:15px}
.sort button{border:1px solid var(--line);background:#fff;padding:8px 14px;border-radius:8px;font:inherit;cursor:pointer}
.sort button.on{background:#e8e7ff;border-color:#c7c4ff;color:#2d27a8}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}
.book{background:var(--card);border-radius:14px;box-shadow:0 2px 12px #1b1f3b14;overflow:hidden;text-decoration:none;color:inherit;display:flex;flex-direction:column;transition:transform .15s,box-shadow .15s}
.book:hover{transform:translateY(-3px);box-shadow:0 8px 22px #1b1f3b22}
.book .cv{background:#f7f7fa;display:flex;justify-content:center;padding:16px 16px 8px;height:240px}
.book .cv img{height:100%;width:auto;box-shadow:0 2px 8px #0003}
.book .meta{padding:12px 16px 16px}
.book h2{font-size:17px;line-height:1.3;margin:0 0 4px}
.book .au{color:var(--muted);font-size:15px}
.book .yr{color:var(--accent);font-size:13px;margin-top:2px}
.book .go{color:var(--accent);font-size:22px;margin-top:6px}
.empty{color:var(--muted);text-align:center;padding:30px;display:none}
/* livre */
.hero{background:var(--card);border-radius:14px;box-shadow:0 2px 12px #1b1f3b14;padding:22px;display:flex;gap:24px;align-items:flex-start;margin-bottom:20px}
.hero img{width:170px;height:auto;box-shadow:0 3px 12px #0003;flex:none}
.hero h1{margin:6px 0 4px;font-size:30px;line-height:1.2}
.hero .au{font-size:19px;color:var(--muted)}
.hero .yr{color:var(--accent);font-size:14px;margin:4px 0 14px}
.hero .actions{display:flex;gap:10px;flex-wrap:wrap}
.btn{border:1px solid var(--line);background:#fff;border-radius:10px;padding:8px 14px;font:inherit;font-size:15px;cursor:pointer;text-decoration:none;color:var(--ink)}
.btn:hover{background:#f0f0ff}
.toc{background:var(--card);border-radius:14px;box-shadow:0 2px 12px #1b1f3b14;padding:16px 22px;margin-bottom:20px}
.toc b{display:block;margin-bottom:6px}
.toc ol{margin:0;padding-left:0;list-style:none;columns:2;column-gap:30px}
.toc li{break-inside:avoid;margin:3px 0;font-size:15.5px}
article{background:var(--card);border-radius:14px;box-shadow:0 2px 12px #1b1f3b14;padding:10px 34px 34px}
article h2{font-size:25px;line-height:1.25;margin:2em 0 .5em;padding-top:.3em;border-top:1px solid var(--line)}
article h2:first-child{border-top:0;margin-top:1em}
article h3{font-size:20px;margin:1.5em 0 .3em}
article p{margin:.8em 0}
article ul,article ol{padding-left:24px}
article li{margin:.55em 0}
article table{border-collapse:collapse;width:100%;margin:1em 0;font-size:15.5px}
article th,article td{border:1px solid var(--line);padding:9px 12px;text-align:left;vertical-align:top}
article th{background:#f0f0fb}
article tr:nth-child(even) td{background:#fafafd}
article blockquote{border-left:4px solid var(--accent);margin:1em 0;padding:.2em 1em;color:#33384a;background:#f7f7ff;border-radius:0 8px 8px 0}
.intro{background:#f4f3ff;border:1px solid #dcd9ff;border-radius:12px;padding:6px 22px 14px;margin:.6em 0 1em}
.intro h2{border:0!important;margin:.7em 0 .2em!important}
.up{position:fixed;right:18px;bottom:18px;width:46px;height:46px;border-radius:50%;border:0;background:#fff;color:var(--accent);font-size:22px;box-shadow:0 3px 14px #0003;cursor:pointer;opacity:0;pointer-events:none;transition:opacity .2s}
.up.show{opacity:1;pointer-events:auto}
footer{color:var(--muted);font-size:13.5px;text-align:center;margin-top:30px}
@media (max-width:640px){
  body{font-size:16.5px}
  .hero{flex-direction:column;align-items:center;text-align:center}
  .hero img{width:140px}
  article{padding:4px 16px 24px}
  .toc ol{columns:1}
  article table{display:block;overflow-x:auto}
}
@media print{
  body{background:#fff;font-size:11.5pt}
  .wrap{padding:0;max-width:none}
  .top,.up,.actions,.toc,footer{display:none!important}
  .hero,article{box-shadow:none;border-radius:0;padding:0}
  .hero{margin-bottom:12pt}
  .hero img{width:90px}
  article h2{break-after:avoid;border-top:0}
  article tr,article li{break-inside:avoid}
  .intro{background:#fff;border-color:#999}
  a{color:inherit;text-decoration:none}
}
"""

HEAD = """<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<style>{css}</style></head><body><div class="wrap">"""

def parse(path):
    txt = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n(.*)", txt, re.S)
    meta = {}
    for l in m.group(1).split("\n"):
        k, _, v = l.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)

def slugify(s):
    s = re.sub(r"[^\w\s-]", "", s.lower()); return re.sub(r"[\s_]+", "-", s).strip("-")[:60]

def build_book(meta, md):
    html_body = markdown.markdown(md, extensions=["tables", "sane_lists"])
    # ids + sommaire
    heads = []
    def addid(m):
        text = re.sub(r"<[^>]+>", "", m.group(2)); i = "s%d" % (len(heads)+1)
        heads.append((i, text)); return '<h2 id="%s">%s</h2>' % (i, m.group(2))
    html_body = re.sub(r"<h2>(?P<x>)(.*?)</h2>".replace("(?P<x>)", ""), lambda m: addid(type("M", (), {"group": lambda s, n: m.group(1) if n == 2 else None})()), html_body)
    # encadré « En deux mots » : du premier h2 jusqu'au prochain h2
    html_body = re.sub(r'(<h2 id="s1">.*?</h2>.*?)(?=<h2 id="s2">)', r'<div class="intro">\1</div>', html_body, count=1, flags=re.S)
    toc = "".join('<li><a href="#%s">%s</a></li>' % (i, html.escape(t)) for i, t in heads)
    page = HEAD.format(title=html.escape(meta["titre"]) + " — " + SITE_NAME, desc=html.escape(meta.get("resume", "")), css=CSS)
    page += '<div class="top"><a class="home" href="index.html" title="Bibliothèque">📚</a><span class="name">%s</span></div>' % SITE_NAME
    page += '<section class="hero"><img src="%s" alt="Couverture"><div><h1>%s</h1><div class="au">%s</div><div class="yr">%s</div><div class="actions"><button class="btn" onclick="window.print()">🖨️ Imprimer / PDF</button><a class="btn" href="index.html">📚 Tous les livres</a></div></div></section>' % (meta["couverture"], html.escape(meta["titre"]), html.escape(meta["auteur"]), html.escape(meta["annee"]))
    page += '<nav class="toc"><b>Sommaire</b><ol>%s</ol></nav>' % toc
    page += "<article>%s</article>" % html_body
    page += '<footer>Notes personnelles rédigées avec Claude à partir du livre : ce sont des résumés, pas le texte du livre.</footer>'
    page += '</div><button class="up" id="up" aria-label="Haut de page">↑</button><script>var u=document.getElementById("up");addEventListener("scroll",function(){u.classList.toggle("show",scrollY>500)});u.onclick=function(){scrollTo({top:0})}</script></body></html>'
    return page

def build_index(books):
    cards = ""
    for m in books:
        cards += ('<a class="book" href="%s.html" data-t="%s" data-a="%s" data-y="%s"><div class="cv"><img src="%s" alt=""></div><div class="meta"><h2>%s</h2><div class="au">%s</div><div class="yr">%s</div><div class="go">→</div></div></a>'
                  % (m["slug"], html.escape(m["titre"].lower()), html.escape(m["auteur"].lower()), m["annee"], m["couverture"], html.escape(m["titre"]), html.escape(m["auteur"]), m["annee"]))
    page = HEAD.format(title=SITE_NAME, desc="Notes de lecture détaillées, en français.", css=CSS)
    page += '<div class="top"><span class="name" style="font-size:22px;color:var(--ink)">📚 %s</span></div>' % SITE_NAME
    page += '<div class="tools"><input id="q" placeholder="Chercher un titre ou un auteur…"><div class="sort">Trier par : <button id="st" class="on">Titre ↑</button><button id="sy">Année</button></div></div>'
    page += '<div class="grid" id="g">%s</div><div class="empty" id="e">Aucun livre trouvé.</div>' % cards
    page += '<footer>Notes de lecture en français — résumés personnels.</footer></div>'
    page += """<script>
var g=document.getElementById('g'),q=document.getElementById('q'),e=document.getElementById('e'),cs=[].slice.call(g.children);
function go(){var v=q.value.toLowerCase().trim(),n=0;cs.forEach(function(c){var ok=(c.dataset.t+' '+c.dataset.a).indexOf(v)>-1;c.style.display=ok?'':'none';if(ok)n++});e.style.display=n?'none':'block'}
q.oninput=go;
function sort(k,btn){cs.sort(function(a,b){return k=='y'?(+b.dataset.y)-(+a.dataset.y):a.dataset.t.localeCompare(b.dataset.t,'fr')}).forEach(function(c){g.appendChild(c)});st.className=sy.className='';btn.className='on'}
var st=document.getElementById('st'),sy=document.getElementById('sy');st.onclick=function(){sort('t',st)};sy.onclick=function(){sort('y',sy)};
</script></body></html>"""
    return page

if __name__ == "__main__":
    books = []
    for p in sorted(SRC.glob("*.md")):
        meta, md = parse(p)
        meta.setdefault("slug", slugify(meta["titre"]))
        (ROOT / (meta["slug"] + ".html")).write_text(build_book(meta, md), encoding="utf-8")
        books.append(meta)
    (ROOT / "index.html").write_text(build_index(books), encoding="utf-8")
    (ROOT / ".nojekyll").write_text("")
    print("OK :", len(books), "livre(s)")
