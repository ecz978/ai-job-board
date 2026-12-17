# Genera il sito multipagina in dist/ (e dist.zip) da layout.html + pages/*.html.
import re, shutil, zipfile, pathlib, sys

R = pathlib.Path(__file__).parent
sys.path.insert(0, str(R))
import articoli

OUT = R / "dist"
rd = lambda f: (R / f).read_text(encoding="utf-8")

def verso_cartella(html, prefix="../"):
    # Dentro approfondimenti/ i link e gli asset relativi (style.css, ambiti.html, ...)
    # vanno risaliti di una cartella; non tocca http(s)/data/#/mailto, chi è già "../",
    # né un href scritto in JS per concatenazione (contiene un apice, es. "' + slug + '").
    def repl(m):
        attr, val = m.group(1), m.group(2)
        if val.startswith(("http://", "https://", "data:", "#", "mailto:", "../")):
            return m.group(0)
        return '%s="%s%s"' % (attr, prefix, val)
    return re.sub(r'''(href|src)="([^"']+)"''', repl, html)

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
                       "Cosa può fare l'intelligenza artificiale in un'impresa edile: gare, computi, listini dei fornitori, documenti di cantiere e segreteria. Le scelte tecniche e le responsabilità restano sempre all'impresa.",
                       ["imprese-edili"]),
    "distributori": ("AI per distributori e grossisti · " + SUFFIX,
                      "Ordini che arrivano per mail, listini dei fornitori, fatture e bolle, richieste di prezzo: come un software legge questi documenti e li porta nel gestionale, con le decisioni sempre alle persone.",
                      ["distributori"]),
    "calcolatore": ("In quanto tempo si ripaga un progetto di AI · " + SUFFIX,
                    "Calcolatore: ore recuperate, valore del tempo e mese di rientro dell'investimento in un progetto di AI per leggere i documenti d'ufficio. Una stima, da sostituire con i vostri dati.",
                    ["calcolatore"]),
    "latteria": ("Per la Latteria Ca' De' Stefani · " + SUFFIX,
                 "Software su misura e intelligenza artificiale per una latteria: conferimenti, lotti, qualità, ordini e documenti. Un incontro di un'ora, senza impegno.",
                 ["latteria"]),
}
# Pagine per azienda dal modello pages/_latteria.html: slug -> (nome, nome per oggetto mail)
AZIENDE = {
    "latteria": ("la Latteria Ca' De' Stefani", "Incontro con la Latteria Ca' De' Stefani"),
    "latteria-pizzighettonese": ("la Latteria Pizzighettonese", "Incontro con la Latteria Pizzighettonese"),
    "latteria-arcreman": ("A.R.CRE.MAN.", "Incontro con A.R.CRE.MAN."),
    "latteria-pandino": ("l'Antica Latteria Agricola di Pandino", "Incontro con l'Antica Latteria Agricola di Pandino"),
}
SITO_SI = "Abbiamo letto il vostro sito e pensato "
SITO_NO = "Conosciamo il mondo delle latterie cremonesi e abbiamo pensato "
# Varianti di testo per azienda: lista di (vecchio, nuovo) applicata al modello
VARIANTI = {
    "latteria-pizzighettonese": [
        ('["Caseificazione", ["02", "03"]],\n            ["Salatura", ["02"]], ["Stagionatura", ["02", "03"]], ["Spedizione", ["04", "06"]]',
         '["Filatura", ["02", "03"]],\n            ["Formatura", ["02", "06"]], ["Stagionatura", ["02", "03"]], ["Consegna GDO", ["04"]]'),
        ("Un registro unico dal conferimento alla spedizione: lotto, marchiatura, stagionatura, giacenze di magazzino e formati confezionati.",
         "Un registro unico dal conferimento alla consegna: lotto, filatura, stagionatura, giacenze e pezzature confezionate (forme grandi, mandarini, porzionati)."),
        ("Audit e controlli del Consorzio molto più rapidi.", "Audit dei clienti e del Consorzio molto più rapidi."),
        ("Ordini, spedizioni, estero", "Ordini GDO e consegne"),
        ("Ordini e listini per formato (pezzo, porzionato, grattugiato), DDT e fatture, schede tecniche e certificati anche in più lingue, richieste d'offerta.",
         "Ordini e listini per pezzatura, consegne programmate verso la grande distribuzione, DDT e fatture, schede tecniche e certificati richiesti dai clienti, richieste d'offerta."),
        ("Punto vendita", "Produzione"), ("Spaccio e riordini", "Programmi e confezionamento"),
        ("Giacenze, prodotti in scadenza e riordini ai fornitori dello spaccio, collegati al resto dei dati.",
         "Programmi di filatura e confezionamento, giacenze di imballi e semilavorati, resa per lotto, collegati al resto dei dati."),
        ("Anche le cose piccole contano.", "Meno fogli tra reparto e ufficio."),
    ],
}
for _s, (_n, _o) in AZIENDE.items():
    if _s not in PAGES:
        PAGES[_s] = ("Per %s · " % _n + SUFFIX, PAGES["latteria"][1], ["latteria"])
PAGE_FILE = {k: k + ".html" for k in PAGES}

# Pagine di outreach: fuori dal menu principale (non in NAV) e non indicizzate,
# con canonical verso la pagina generale più vicina.
NOINDEX_CANON = {
    "imprese-edili": "ambiti.html",
    "distributori": "ambiti.html",
    "calcolatore": "strumenti.html",
    "latteria": "index.html",
}
for _s in ("latteria-pizzighettonese", "latteria-arcreman", "latteria-pandino"):
    NOINDEX_CANON[_s] = "index.html"

def nav(cur, cls=""):
    return "\n".join('      <a href="%s.html"%s>%s</a>' % (s, ' class="active" aria-current="page"' if s == cur else "", t) for s, t in NAV)

layout = rd("layout.html")
if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir()
for slug, (title, desc, parts) in PAGES.items():
    body = "".join(rd("pages/_%s.html" % p) for p in parts)
    if slug in AZIENDE:
        from urllib.parse import quote
        body = body.replace("{{AZ_URL}}", quote(AZIENDE[slug][1], safe="'")).replace("{{AZ}}", AZIENDE[slug][0])
        for _old, _new in VARIANTI.get(slug, []):
            assert _old in body, (slug, _old[:40])
            body = body.replace(_old, _new)
        body = body.replace("{{CONOSCIAMO}}", SITO_SI if slug in ("latteria", "latteria-pizzighettonese") else SITO_NO)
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

# Approfondimenti: elenco con filtri (Tutti / Studi professionali / Imprese) +
# una pagina per articolo, tutte senza estensione (stesso schema di URL del
# sito vero: /approfondimenti e /approfondimenti/<slug>). La pubblicazione è
# automatica: ogni pagina confronta la data assegnata con la data del visitatore
# e si attiva da sola, senza bisogno di ricaricare nulla quando arriva il giorno.
MESI = ["", "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
        "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]

def data_it(q):
    y, m, d = q
    return "%d %s %d" % (d, MESI[m], y)

def data_iso(q):
    y, m, d = q
    return "%04d-%02d-%02d" % (y, m, d)

ART_OUT = OUT / "approfondimenti"
ART_OUT.mkdir(exist_ok=True)
foot_art = " · ".join('<a href="%s.html">%s</a>' % (s, t) for s, t in NAV + [("contatti", "Contatti")])
foot_art += " · " + " · ".join('<a href="%s.html">%s</a>' % (s, t) for s, t in [("privacy", "Privacy"), ("cookie", "Cookie")])

GATE_JS = """
<script>
(function(){
  var pub = %s; // YYYY-MM-DD
  var oggi = new Date().toISOString().slice(0,10);
  if (oggi < pub) {
    document.getElementById('corpo-articolo').hidden = true;
    document.getElementById('non-ancora').hidden = false;
  }
})();
</script>
"""

for art in articoli.ARTICOLI:
    data_pub = data_it(art["quando"])
    data_pub_iso = data_iso(art["quando"])
    corpo_html = "\n      ".join("<p>%s</p>" % p for p in art["corpo"])
    body = (
        '<section class="legal">\n'
        '  <div class="wrap">\n'
        '    <p class="eyebrow">%s</p>\n'
        '    <h2>%s</h2>\n'
        '    <p class="muted">%s</p>\n'
        '    <div id="corpo-articolo">\n'
        '    %s\n'
        '    </div>\n'
        '    <p id="non-ancora" hidden>Questo articolo sarà pubblicato il %s.</p>\n'
        '    <p><a class="more" href="approfondimenti">Tutti gli approfondimenti</a></p>\n'
        '  </div>\n'
        '</section>\n'
        '%s'
    ) % (art["categoria"], art["titolo"], data_pub, corpo_html, data_pub, GATE_JS % repr(data_pub_iso).replace("'", '"'))
    title = art["titolo"] + " · " + SUFFIX
    desc = art["corpo"][0][:200]
    html = (layout.replace("{{title}}", title).replace("{{desc}}", desc).replace("{{page}}", "approfondimenti")
            .replace("{{nav}}", nav("")).replace("{{footnav}}", foot_art).replace("{{body}}", body))
    html = verso_cartella(html)
    (ART_OUT / art["slug"]).write_text(html, encoding="utf-8")

# Dati per l'elenco: un piccolo array JS, filtrato e ordinato lato client.
AREE = {"pmi": "Imprese", "studi": "Studi professionali"}
righe_js = ",\n      ".join(
    '{slug:%s,titolo:%s,categoria:%s,area:%s,data:%s,dataIt:%s,riassunto:%s}' % (
        repr(a["slug"]), repr(a["titolo"]), repr(a["categoria"]), repr(a["area"]),
        repr(data_iso(a["quando"])), repr(data_it(a["quando"])), repr(a["corpo"][0][:140].rstrip() + "…")
    ) for a in articoli.ARTICOLI
)
elenco_body = """
<section id="approfondimenti-elenco">
  <div class="wrap">
    <p class="eyebrow">Approfondimenti</p>
    <h2>Approfondimenti</h2>
    <p class="lead" style="max-width:700px">Cosa può fare l'AI nel lavoro di studi e imprese, in concreto.</p>
    <p id="ae-tabs" style="margin-top:30px;display:flex;gap:22px;font:500 12px var(--sans);letter-spacing:.14em;text-transform:uppercase">
      <a data-area="" href="approfondimenti" style="color:var(--muted);text-decoration:none">Tutti</a>
      <a data-area="studi" href="approfondimenti?area=studi" style="color:var(--muted);text-decoration:none">Studi professionali</a>
      <a data-area="pmi" href="approfondimenti?area=pmi" style="color:var(--muted);text-decoration:none">Imprese</a>
    </p>
    <div class="grid" id="ae-grid" style="margin-top:36px"></div>
    <p class="muted" id="ae-vuoto" hidden>Nessun articolo pubblicato ancora in questa categoria.</p>
  </div>
</section>
<script>
(function(){
  var ARTICOLI = [
      %s
  ];
  var area = new URLSearchParams(location.search).get('area') || '';
  var oggi = new Date().toISOString().slice(0,10);
  var tabs = document.querySelectorAll('#ae-tabs a');
  tabs.forEach(function(a){ if ((a.dataset.area || '') === area) { a.style.color = 'var(--ink)'; a.style.borderBottom = '1px solid var(--ink)'; } });
  var pubblicati = ARTICOLI.filter(function(a){ return a.data <= oggi && (!area || a.area === area); });
  pubblicati.sort(function(a,b){ return a.data < b.data ? 1 : -1; });
  var grid = document.getElementById('ae-grid');
  pubblicati.forEach(function(a){
    var card = document.createElement('div');
    card.className = 'card';
    var link1 = a.slug, link2 = a.slug; // file gemello nella stessa cartella, nessun prefisso
    card.innerHTML = '<p style="font:500 11.5px var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:0 0 10px">' + a.categoria + ' · ' + a.dataIt + '</p>'
      + '<h3><a href="' + link1 + '" style="color:inherit;text-decoration:none">' + a.titolo + '</a></h3>'
      + '<p>' + a.riassunto + '</p>'
      + '<a class="more" href="' + link2 + '">Leggi l\\'articolo</a>';
    grid.appendChild(card);
  });
  document.getElementById('ae-vuoto').hidden = pubblicati.length > 0;
})();
</script>
""" % righe_js

title = "Approfondimenti · " + SUFFIX
desc = "Cosa può fare l'intelligenza artificiale nel lavoro di studi professionali e imprese, in concreto: un articolo pratico alla volta."
html = (layout.replace("{{title}}", title).replace("{{desc}}", desc).replace("{{page}}", "approfondimenti")
        .replace("{{nav}}", nav("")).replace("{{footnav}}", foot_art).replace("{{body}}", elenco_body))
html = verso_cartella(html)
(ART_OUT / "index.html").write_text(html, encoding="utf-8")

(ART_OUT / ".htaccess").write_text(
    "# Le pagine articolo non hanno estensione: forziamo il tipo corretto.\n"
    "<IfModule mod_mime.c>\n  ForceType text/html\n</IfModule>\n",
    encoding="utf-8",
)

with zipfile.ZipFile(R / "sito.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob("*")):
        if p.is_file():
            z.write(p, "sito/" + p.relative_to(OUT).as_posix())
print("ok:", ", ".join(sorted(str(p.relative_to(OUT)) for p in OUT.rglob("*") if p.is_file())))
