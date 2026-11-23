# Genera il sito multipagina in dist/ (e dist.zip) da layout.html + pages/*.html.
import re, shutil, zipfile, pathlib

R = pathlib.Path(__file__).parent
OUT = R / "dist"
rd = lambda f: (R / f).read_text(encoding="utf-8")

NAV = [("ambiti", "Ambiti"), ("approccio", "Approccio"), ("strumenti", "Strumenti"),
       ("infrastruttura", "Infrastruttura"), ("chi-siamo", "Chi siamo")]
SUFFIX = "Stadera · Consulenza AI per PMI"
PAGES = {
    "index": ("Stadera · Consulenza AI per PMI: si parte dai vostri dati",
              "Consulenza sull'intelligenza artificiale per PMI, segreterie, uffici acquisti e studi professionali: analizziamo la qualità dei dati esistenti e proponiamo l'approccio più adatto, che non è sempre un agente.",
              ["hero", "perche", "home-ambiti", "home-cta"]),
    "ambiti": ("Ambiti di intervento · " + SUFFIX,
               "Uffici acquisti, segreterie e studi professionali: per ogni ambito cosa guardiamo nei dati e quale approccio proponiamo, con un flusso passo per passo.",
               ["soluzioni"]),
    "approccio": ("Approccio · " + SUFFIX,
                  "Analisi dei dati, valutazione, realizzazione e presidio: come lavoriamo e come si misura l'esito.",
                  ["metodo"]),
    "strumenti": ("Strumenti · " + SUFFIX,
                  "Check-up dei dati, mappa delle attività, verifica a campione, memoria dei modelli e dimensionamento dell'hardware.",
                  ["strumenti"]),
    "infrastruttura": ("Dati e infrastruttura · " + SUFFIX,
                       "Modello in cloud, archivio in sede o elaborazione interamente in sede: come scegliere, e fornitura dell'hardware.",
                       ["dati"]),
    "chi-siamo": ("Chi siamo · " + SUFFIX, "I due cofounder di Stadera: un percorso informatico e filosofico, uno ingegneristico aerospaziale.", ["chisiamo"]),
    "privacy": ("Informativa sulla privacy · " + SUFFIX, "Come trattiamo i dati personali.", ["privacy"]),
    "cookie": ("Cookie policy · " + SUFFIX, "Il sito non utilizza cookie né strumenti di tracciamento.", ["cookie"]),
    "404": ("Pagina non trovata · " + SUFFIX, "La pagina cercata non esiste.", ["404"]),
    "contatti": ("Contatti · " + SUFFIX, "Richiedi un primo incontro per capire il processo.", ["contatti"]),
    "imprese-edili": ("AI per imprese edili · " + SUFFIX,
                       "Cosa può fare l'intelligenza artificiale in un'impresa edile: gare, computi, documenti di cantiere e segreteria. Le scelte tecniche e le responsabilità restano sempre all'impresa.",
                       ["imprese-edili"]),
}
PAGE_FILE = {k: k + ".html" for k in PAGES}

# Pagine di outreach: fuori dal menu principale (non in NAV) e non indicizzate,
# con canonical verso la pagina generale più vicina.
NOINDEX_CANON = {
    "imprese-edili": "ambiti.html",
}

def nav(cur, cls=""):
    return "\n".join('      <a href="%s.html"%s>%s</a>' % (s, ' class="active" aria-current="page"' if s == cur else "", t) for s, t in NAV)

layout = rd("layout.html")
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
for slug, (title, desc, parts) in PAGES.items():
    body = "".join(rd("pages/_%s.html" % p) for p in parts)
    foot = " · ".join('<a href="%s.html">%s</a>' % (s, t) for s, t in NAV + [("contatti", "Contatti")])
    foot += " · " + " · ".join('<a href="%s.html">%s</a>' % (s, t) for s, t in [("privacy", "Privacy"), ("cookie", "Cookie")])
    html = (layout.replace("{{title}}", title).replace("{{desc}}", desc).replace("{{page}}", slug)
            .replace("{{nav}}", nav(slug)).replace("{{footnav}}", foot).replace("{{body}}", body))
    if slug in NOINDEX_CANON:
        extra = ('<meta name="robots" content="noindex">\n<link rel="canonical" href="https://www.stadera.tech/%s">'
                  % NOINDEX_CANON[slug])
        html = html.replace('<meta name="description" content="%s">' % desc,
                             '<meta name="description" content="%s">\n%s' % (desc, extra))
    (OUT / (slug + ".html")).write_text(html, encoding="utf-8")
for f in ("style.css", "fonts.css", "app.js"):
    shutil.copy(R / f, OUT / f)
for f in (R / "server").glob("*"):
    shutil.copy(f, OUT / f.name)
if (R / "img").exists():
    shutil.copytree(R / "img", OUT / "img")

with zipfile.ZipFile(R / "sito.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, "sito/" + p.relative_to(OUT).as_posix())
print("ok:", ", ".join(sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file())))
