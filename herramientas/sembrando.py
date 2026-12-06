"""«Dónde estamos sembrando»: novedades de las otras webs y de los procesos abiertos.

Lee las fuentes de datos/sembrando-fuentes.json (feeds RSS/Atom o sitemaps) y las
entradas escritas a mano de datos/sembrando-manual.json, las junta por fecha (la más
reciente arriba) y escribe:

  sembrando.html (es), sowing.html (en), aussaat.html (de), semailles.html (fr)
  sembrando.xml  un feed RSS con todo junto

Las páginas toman la cabecera, el pie y el <head> de las páginas de proyectos de cada
idioma, así que siguen igual que el resto del sitio. Si una fuente no responde se usan
las entradas guardadas en datos/sembrando-cache.json. Solo usa la biblioteca estándar.

    python -I herramientas/sembrando.py "$PWD"            # descarga y escribe
    python -I herramientas/sembrando.py "$PWD" --sin-red  # solo caché y entradas a mano
"""
import email.utils, html, io, json, os, re, sys, urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo_lib, menu

root = sys.argv[1]
SIN_RED = "--sin-red" in sys.argv
DATOS = os.path.join(root, "herramientas", "datos")
MAX_ENTRADAS = 30
AGENTE = "GofioDesign-sembrando/1.0 (+https://gofiodesign.eu/sembrando.html)"

ORDEN = ["es", "en", "de", "fr"]
PROYECTOS = {"es": "proyectos.html", "en": "projects.html", "de": "projekte.html", "fr": "projets.html"}
MESES = {
    "es": "ene feb mar abr may jun jul ago sep oct nov dic",
    "en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec",
    "de": "Jan. Feb. März Apr. Mai Juni Juli Aug. Sep. Okt. Nov. Dez.",
    "fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.",
}
TEXTOS = {
    "es": dict(file="sembrando.html", title="Dónde estamos sembrando",
               desc="Lo último de las webs y los procesos de Gofio Design: Macaronesico, Diez Claves, AYAREA, arte y trabajos en el territorio.",
               hook="Lo último de las webs y los procesos que tenemos en marcha. Lo más reciente, arriba.",
               h_lista="Últimas novedades", idioma="", vacio="Todavía no hay novedades.",
               h_seguir="Síguelo", seguir='Toda esta lista también está en un <a href="sembrando.xml" type="application/rss+xml">feed RSS</a> para tu lector de noticias.',
               nueva=" (se abre en otra pestaña)", rss="Dónde estamos sembrando (RSS)", ficha="Ficha del proyecto %s"),
    "en": dict(file="sowing.html", title="Where we are sowing",
               desc="The latest from Gofio Design’s websites and processes: Macaronesico, Diez Claves, AYAREA, art and work on the land.",
               hook="The latest from the websites and processes we have under way. Newest first.",
               h_lista="Latest news", idioma="Most entries are in Spanish, the language they were published in.",
               vacio="No news yet.",
               h_seguir="Follow along", seguir='This whole list is also available as an <a href="sembrando.xml" type="application/rss+xml">RSS feed</a> for your news reader.',
               nueva=" (opens in a new tab)", rss="Where we are sowing (RSS)", ficha="About the project %s"),
    "de": dict(file="aussaat.html", title="Wo wir gerade säen",
               desc="Neues aus den Websites und Prozessen von Gofio Design: Macaronesico, Diez Claves, AYAREA, Kunst und Arbeit vor Ort.",
               hook="Neues aus den Websites und Prozessen, die gerade laufen. Das Neueste zuerst.",
               h_lista="Neueste Einträge", idioma="Die meisten Einträge sind auf Spanisch, in der Sprache, in der sie erschienen sind.",
               vacio="Noch keine Einträge.",
               h_seguir="Dranbleiben", seguir='Die ganze Liste gibt es auch als <a href="sembrando.xml" type="application/rss+xml">RSS-Feed</a> für deinen Feedreader.',
               nueva=" (öffnet in neuem Tab)", rss="Wo wir gerade säen (RSS)", ficha="Projektsteckbrief %s"),
    "fr": dict(file="semailles.html", title="Là où nous semons",
               desc="Les nouveautés des sites et des processus de Gofio Design : Macaronesico, Diez Claves, AYAREA, l’art et le travail sur le terrain.",
               hook="Les nouveautés des sites et des processus en cours. Les plus récentes en premier.",
               h_lista="Dernières nouveautés", idioma="La plupart des entrées sont en espagnol, la langue dans laquelle elles ont été publiées.",
               vacio="Pas encore de nouveautés.",
               h_seguir="Suivre", seguir='Toute cette liste existe aussi en <a href="sembrando.xml" type="application/rss+xml">flux RSS</a> pour votre lecteur.',
               nueva=" (s’ouvre dans un nouvel onglet)", rss="Là où nous semons (RSS)", ficha="Fiche du projet %s"),
}
EN_IDIOMA = {  # etiqueta visible cuando la entrada no está en el idioma de la página
    "es": {"en": "en inglés", "pt": "en portugués", "de": "en alemán", "fr": "en francés"},
    "en": {"es": "in Spanish", "pt": "in Portuguese", "de": "in German", "fr": "in French"},
    "de": {"es": "auf Spanisch", "pt": "auf Portugiesisch", "en": "auf Englisch", "fr": "auf Französisch"},
    "fr": {"es": "en espagnol", "pt": "en portugais", "en": "en anglais", "de": "en allemand"},
}


def leer_json(nombre, defecto):
    ruta = os.path.join(DATOS, nombre)
    if not os.path.exists(ruta):
        return defecto
    with io.open(ruta, encoding="utf-8") as fh:
        return json.load(fh)


def escribir(ruta, texto):
    """Escribe solo si cambia, para que la Action no haga commits vacíos."""
    if os.path.exists(ruta) and io.open(ruta, encoding="utf-8").read() == texto:
        return False
    with io.open(ruta, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texto)
    return True


def bajar(url):
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def texto_plano(s, largo=220):
    s = html.unescape(re.sub(r"<[^>]+>", " ", s or ""))
    s = re.sub(r"\s+", " ", s).strip()
    return s if len(s) <= largo else s[: largo - 1].rsplit(" ", 1)[0] + "…"


def fecha_iso(s):
    """RFC 822 (RSS), ISO 8601 (Atom) o AAAA-MM-DD (sitemap) → AAAA-MM-DD."""
    s = (s or "").strip()
    if not s:
        return None
    try:
        return email.utils.parsedate_to_datetime(s).astimezone(timezone.utc).date().isoformat()
    except (TypeError, ValueError):
        pass
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).date().isoformat()
    except ValueError:
        return None


def local(tag):
    return tag.rsplit("}", 1)[-1]


def hijo(el, nombre):
    for h in el:
        if local(h.tag) == nombre:
            return h
    return None


def de_feed(f):
    arbol = ET.fromstring(bajar(f["url"]))
    canal = hijo(arbol, "channel")
    idioma_canal = (hijo(canal, "language").text if canal is not None and hijo(canal, "language") is not None else "") or f.get("idioma", "es")
    items = [e for e in arbol.iter() if local(e.tag) in ("item", "entry")]
    out = []
    for it in items[: f.get("max", 8)]:
        tit = hijo(it, "title")
        enl = hijo(it, "link")
        url = (enl.get("href") or enl.text) if enl is not None else None
        fec = next((hijo(it, n).text for n in ("pubDate", "published", "updated", "date") if hijo(it, n) is not None), None)
        res = next((hijo(it, n).text for n in ("description", "summary") if hijo(it, n) is not None), "")
        if tit is None or not url or not fecha_iso(fec):
            continue
        out.append({"fecha": fecha_iso(fec), "url": url.strip(), "titulo": {idioma_canal[:2]: texto_plano(tit.text, 160)},
                    "resumen": {idioma_canal[:2]: texto_plano(res)} if res else {}})
    return out


def de_sitemap(f, cache_previa):
    """Para webs sin feed: las páginas con lastmod más reciente que pasen el filtro.
    El título y el resumen salen de <title> y de la meta description de cada página."""
    arbol = ET.fromstring(bajar(f["url"]))
    filtro = re.compile(f.get("filtro", "."))
    urls = []
    for u in arbol:
        loc, mod = hijo(u, "loc"), hijo(u, "lastmod")
        if loc is not None and mod is not None and filtro.search(loc.text.strip()) and fecha_iso(mod.text):
            urls.append((fecha_iso(mod.text), loc.text.strip()))
    urls.sort(reverse=True)
    conocidas = {e["url"]: e for e in cache_previa}
    idioma = f.get("idioma", "es")
    out = []
    for fec, url in urls[: f.get("max", 6)]:
        prev = conocidas.get(url)
        if prev and prev["fecha"] == fec:  # no ha cambiado: no hace falta volver a pedir la página
            out.append(prev)
            continue
        pag = bajar(url).decode("utf-8", "replace")
        m = re.search(r"<title[^>]*>(.*?)</title>", pag, re.S | re.I)
        d = re.search(r'<meta\s+name="description"\s+content="([^"]*)"', pag, re.I)
        tit = texto_plano(m.group(1) if m else url, 160)
        for quitar in f.get("quitar_del_titulo", []):
            tit = tit.replace(quitar, "").strip()
        out.append({"fecha": fec, "url": url, "titulo": {idioma: tit},
                    "resumen": {idioma: texto_plano(d.group(1))} if d else {}})
    return out


def recoger():
    fuentes = leer_json("sembrando-fuentes.json", [])
    cache = leer_json("sembrando-cache.json", {})
    nueva_cache = {}
    for f in fuentes:
        previa = cache.get(f["id"], [])
        if SIN_RED:
            nueva_cache[f["id"]] = previa
            continue
        try:
            entradas = de_feed(f) if f["tipo"] == "feed" else de_sitemap(f, previa)
            nueva_cache[f["id"]] = entradas
            print("%s: %d entradas" % (f["id"], len(entradas)))
        except Exception as e:  # una web caída no debe tumbar la página: se usa lo último que se vio
            print("%s: sin respuesta (%s), uso la caché" % (f["id"], e), file=sys.stderr)
            nueva_cache[f["id"]] = previa
    escribir(os.path.join(DATOS, "sembrando-cache.json"),
             json.dumps(nueva_cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    todas = []
    for f in fuentes:
        for e in nueva_cache.get(f["id"], []):
            todas.append(dict(e, proyecto=f["proyecto"], web=f["web"], pintadera=f.get("pintadera", "cuadrado"), ficha=f.get("ficha")))
    for e in leer_json("sembrando-manual.json", []):
        if e.get("publicado", True):
            todas.append(e)
    todas.sort(key=lambda e: (e["fecha"], e["url"] or ""), reverse=True)
    return todas[:MAX_ENTRADAS]


def en_idioma(campo, lang):
    """Devuelve (texto, idioma) en el idioma de la página si existe; si no, el original."""
    if not campo:
        return "", lang
    if lang in campo:
        return campo[lang], lang
    orig = "es" if "es" in campo else next(iter(campo))
    return campo[orig], orig


def fecha_legible(iso, lang):
    a, m, d = (int(x) for x in iso.split("-"))
    mes = MESES[lang].split()[m - 1]
    if lang == "en":
        return "%d %s %d" % (d, mes, a)
    if lang == "de":
        return "%d. %s %d" % (d, mes, a)
    return "%d %s %d" % (d, mes, a)


def lista(entradas, lang, con_info=True):
    t = TEXTOS[lang]
    if not entradas:
        return ['        <p>%s</p>' % t["vacio"]]
    L = ['        <ol class="sembrado" reversed>']
    for e in entradas:
        tit, lt = en_idioma(e["titulo"], lang)
        res, lr = en_idioma(e.get("resumen"), lang)
        a_lang = ' lang="%s"' % lt if lt != lang else ""
        r_lang = ' lang="%s"' % lr if lr != lang else ""
        etiqueta = EN_IDIOMA[lang].get(lt, "") if lt != lang else ""
        meta = ('<svg class="sembrado-pintadera" aria-hidden="true" focusable="false"><use href="#p-%s" /></svg>'
                '<time datetime="%s">%s</time> · <span class="sembrado-proyecto">%s</span>') % (
            e.get("pintadera", "cuadrado"), e["fecha"], fecha_legible(e["fecha"], lang), html.escape(e["proyecto"]))
        if etiqueta:
            meta += ' · <span class="sembrado-idioma">%s</span>' % etiqueta
        if e.get("ficha") and con_info:
            # «i» en un círculo que lleva a la ficha del proyecto en la página de Proyectos
            meta += (' <a class="sembrado-info" href="%s" aria-label="%s" title="%s">'
                     '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/>'
                     '<path d="M12 11v6"/><circle cx="12" cy="7.5" r="1.2" class="punto"/></svg></a>') % (
                archivo_ficha(e["ficha"], lang), t["ficha"] % html.escape(e["proyecto"]), t["ficha"] % html.escape(e["proyecto"]))
        L.append('          <li class="sembrado-entrada">')
        L.append('            <p class="sembrado-meta">%s</p>' % meta)
        if e.get("url"):
            externo = not e["url"].startswith(seo_lib.SITE)
            extra = ' target="_blank" rel="noopener"' if externo else ""
            aviso = '<span class="solo-lector">%s</span> ↗' % t["nueva"] if externo else ""
            L.append('            <h3%s><a href="%s"%s>%s</a>%s</h3>' % (
                a_lang, html.escape(e["url"]), extra, html.escape(tit), aviso))
        else:
            L.append('            <h3%s>%s</h3>' % (a_lang, html.escape(tit)))
        if res:
            L.append('            <p%s>%s</p>' % (r_lang, html.escape(res)))
        L.append('          </li>')
    L.append('        </ol>')
    return L


def pagina(entradas, lang):
    t = TEXTOS[lang]
    s = io.open(os.path.join(root, PROYECTOS[lang]), encoding="utf-8").read()
    cab, resto = s.split("</head>", 1)
    # <head>: título, descripción, canónica, alternativas y Open Graph
    cab = re.sub(r"<title>.*?</title>", "<title>%s | Gofio Design</title>" % t["title"], cab)
    cab = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(t["desc"]), cab)
    for l in ORDEN:
        cab = cab.replace("https://gofiodesign.eu/%s\"" % PROYECTOS[l], "https://gofiodesign.eu/%s\"" % TEXTOS[l]["file"])
    blk = seo_lib.block(lang, t["file"], t["title"] + " | Gofio Design", t["desc"],
                        "assets/og/inicio-%s.png" % lang, seo_lib.ALT_HOME[lang], ldtype="CollectionPage")
    cab = seo_lib.poner_bloque(cab, blk)
    cab = cab.rstrip() + '\n    <link rel="alternate" type="application/rss+xml" title="%s" href="https://gofiodesign.eu/sembrando.xml" />\n  ' % t["rss"]
    # Cabecera: idiomas y portada
    nav_ini = resto.index('<nav class="nav-lenguas"')
    nav_fin = resto.index("</nav>", nav_ini)
    nav = resto[nav_ini:nav_fin]
    for l in ORDEN:
        nav = nav.replace('href="%s"' % PROYECTOS[l], 'href="%s"' % TEXTOS[l]["file"])
    resto = resto[:nav_ini] + nav + resto[nav_fin:]
    resto = resto.replace('<use href="#p-recinto" /></svg>\n        <h1 class="titulo">', '<use href="#p-espiral" /></svg>\n        <h1 class="titulo">', 1)
    resto = re.sub(r'<h1 class="titulo">.*?</h1>', '<h1 class="titulo">%s</h1>' % t["title"], resto, count=1)
    resto = re.sub(r'(<div class="frente frente-interior contenedor">.*?<p class="gancho">).*?(</p>)',
                   lambda m: m.group(1) + t["hook"] + m.group(2), resto, count=1, flags=re.S)
    # Contenido
    main = ['    <main id="principal">',
            '      <section class="contenedor" aria-labelledby="h-lista">',
            '        <h2 id="h-lista">%s</h2>' % t["h_lista"]]
    if t["idioma"]:
        main.append('        <p class="sembrado-aviso">%s</p>' % t["idioma"])
    main += lista(entradas, lang)
    main += ['      </section>', '',
             '      <div class="friso-fino" aria-hidden="true"></div>', '',
             '      <section class="contenedor" aria-labelledby="h-seguir">',
             '        <h2 id="h-seguir">%s</h2>' % t["h_seguir"],
             '        <p>%s</p>' % t["seguir"],
             '      </section>',
             '    </main>']
    resto = re.sub(r"    <main id=\"principal\">.*?</main>", lambda m: "\n".join(main), resto, count=1, flags=re.S)
    return menu.aplicar(cab + "</head>" + resto, t["file"])


# --- Fichas individuales de proyecto (una por cada <article class="ficha" id="…"> de Proyectos) ---
# Qué hemos hecho y por qué sale de la ficha de Proyectos (Problema · Idea · Concepto/Plan · Hecho);
# cómo lo estamos mejorando, de las entradas de «Dónde sembramos» de ese proyecto. Nada se escribe a mano aquí.
SLUG_FICHA = {"ext-1": "ia-a-pdf", "ext-2": "dezombify"}
SUFIJO = {"es": "", "en": "-en", "de": "-de", "fr": "-fr"}
TEXTOS_FICHA = {
    "es": dict(h_hecho="Qué hemos hecho y por qué", h_mejora="Cómo lo estamos mejorando",
               sin="Todavía no hay novedades publicadas de este proyecto.", volver="Volver a Proyectos",
               todas="Todas las novedades en Dónde sembramos"),
    "en": dict(h_hecho="What we did and why", h_mejora="How we are improving it",
               sin="No updates published for this project yet.", volver="Back to Projects",
               todas="All updates in Where we sow"),
    "de": dict(h_hecho="Was wir gemacht haben und warum", h_mejora="Wie wir es verbessern",
               sin="Zu diesem Projekt gibt es noch keine Neuigkeiten.", volver="Zurück zu den Projekten",
               todas="Alle Neuigkeiten unter Wo wir säen"),
    "fr": dict(h_hecho="Ce que nous avons fait et pourquoi", h_mejora="Comment nous l’améliorons",
               sin="Pas encore de nouveautés publiées pour ce projet.", volver="Retour aux projets",
               todas="Toutes les nouveautés dans Là où nous semons"),
}


def archivo_ficha(fid, lang):
    return "ficha-%s%s.html" % (SLUG_FICHA.get(fid, fid), SUFIJO[lang])


def fichas_de(lang):
    s = io.open(os.path.join(root, PROYECTOS[lang]), encoding="utf-8").read()
    return {m.group(1): m.group(0) for m in re.finditer(r'<article class="ficha" id="([^"]+)">.*?</article>', s, flags=re.S)}


def pagina_ficha(fid, art, entradas, lang):
    t, tf = TEXTOS[lang], TEXTOS_FICHA[lang]
    nombre = re.search(r"<h3>(.*?)</h3>", art).group(1)
    etiqueta = re.search(r'<span class="ficha-etiqueta">(.*?)</span>', art).group(1)
    dl = re.search(r"<dl>.*?</dl>", art, flags=re.S).group(0)
    enlace = re.search(r'<p class="ficha-enlace[^"]*">.*?</p>', art, flags=re.S).group(0)
    img = re.search(r"<img [^>]*/>", art).group(0).replace(' loading="lazy"', "")
    vista = re.search(r'<a class="ficha-vista".*?</a>', art, flags=re.S).group(0)
    vista = re.sub(r"<img [^>]*/>", img, vista)
    desc = html.unescape(re.sub(r"<[^>]+>", "", re.findall(r"<dd>(.*?)</dd>", dl, flags=re.S)[-1])).strip()
    archivo = archivo_ficha(fid, lang)
    s = io.open(os.path.join(root, PROYECTOS[lang]), encoding="utf-8").read()
    cab, resto = s.split("</head>", 1)
    cab = re.sub(r"<title>.*?</title>", "<title>%s | Gofio Design</title>" % nombre, cab)
    cab = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc), cab)
    for l in ORDEN:
        cab = cab.replace("https://gofiodesign.eu/%s\"" % PROYECTOS[l], "https://gofiodesign.eu/%s\"" % archivo_ficha(fid, l))
    blk = seo_lib.block(lang, archivo, nombre + " | Gofio Design", html.escape(desc),
                        "assets/og/inicio-%s.png" % lang, seo_lib.ALT_HOME[lang])
    cab = seo_lib.poner_bloque(cab, blk)
    nav_ini = resto.index('<nav class="nav-lenguas"')
    nav_fin = resto.index("</nav>", nav_ini)
    nav = resto[nav_ini:nav_fin]
    for l in ORDEN:
        nav = nav.replace('href="%s"' % PROYECTOS[l], 'href="%s"' % archivo_ficha(fid, l))
    resto = resto[:nav_ini] + nav + resto[nav_fin:]
    resto = re.sub(r'<h1 class="titulo">.*?</h1>', '<h1 class="titulo">%s</h1>' % nombre, resto, count=1)
    resto = re.sub(r'(<div class="frente frente-interior contenedor">.*?<p class="gancho">).*?(</p>)',
                   lambda m: m.group(1) + etiqueta + m.group(2), resto, count=1, flags=re.S)
    propias = [e for e in entradas if e.get("ficha") == fid]
    main = ['    <main id="principal">',
            '      <section class="contenedor ficha ficha-sola" aria-labelledby="h-hecho">',
            '        <h2 id="h-hecho">%s</h2>' % tf["h_hecho"],
            '        ' + vista,
            '        ' + dl,
            '        ' + enlace,
            '      </section>', '',
            '      <div class="friso-fino" aria-hidden="true"></div>', '',
            '      <section class="contenedor" aria-labelledby="h-mejora">',
            '        <h2 id="h-mejora">%s</h2>' % tf["h_mejora"]]
    main += lista(propias, lang, con_info=False) if propias else ['        <p>%s</p>' % tf["sin"]]
    main += ['        <p class="ficha-volver"><a href="%s">%s</a> · <a href="%s">%s</a></p>' % (
                 PROYECTOS[lang], tf["volver"], t["file"], tf["todas"]),
             '      </section>',
             '    </main>']
    resto = re.sub(r"    <main id=\"principal\">.*?</main>", lambda m: "\n".join(main), resto, count=1, flags=re.S)
    menu.PAGINAS[archivo] = (lang, "proyectos")
    return menu.aplicar(cab + "</head>" + resto, archivo)


def rss(entradas):
    t = TEXTOS["es"]
    def x(s):
        return html.escape(s or "", quote=False)
    def fecha_rss(iso):
        return email.utils.format_datetime(datetime.fromisoformat(iso).replace(tzinfo=timezone.utc))
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">',
         '<channel>',
         '<title>%s · Gofio Design</title>' % x(t["title"]),
         '<link>%s%s</link>' % (seo_lib.SITE, t["file"]),
         '<atom:link href="%ssembrando.xml" rel="self" type="application/rss+xml" />' % seo_lib.SITE,
         '<description>%s</description>' % x(t["desc"]),
         '<language>es</language>']
    if entradas:
        L.append('<lastBuildDate>%s</lastBuildDate>' % fecha_rss(entradas[0]["fecha"]))
    for e in entradas:
        tit, _ = en_idioma(e["titulo"], "es")
        res, _ = en_idioma(e.get("resumen"), "es")
        url = e.get("url") or seo_lib.SITE + t["file"]
        L += ['<item>',
              '<title>%s · %s</title>' % (x(e["proyecto"]), x(tit)),
              '<link>%s</link>' % x(url),
              '<guid isPermaLink="false">%s#%s</guid>' % (x(url), e["fecha"]),
              '<pubDate>%s</pubDate>' % fecha_rss(e["fecha"]),
              '<category>%s</category>' % x(e["proyecto"])]
        if res:
            L.append('<description>%s</description>' % x(res))
        L.append('</item>')
    L += ['</channel>', '</rss>']
    return "\n".join(L) + "\n"


entradas = recoger()
cambios = []
for l in ORDEN:
    if escribir(os.path.join(root, TEXTOS[l]["file"]), pagina(entradas, l)):
        cambios.append(TEXTOS[l]["file"])
for l in ORDEN:
    for fid, art in fichas_de(l).items():
        if escribir(os.path.join(root, archivo_ficha(fid, l)), pagina_ficha(fid, art, entradas, l)):
            cambios.append(archivo_ficha(fid, l))
if escribir(os.path.join(root, "sembrando.xml"), rss(entradas)):
    cambios.append("sembrando.xml")
print("%d entradas; cambian: %s" % (len(entradas), ", ".join(cambios) or "nada"))
