"""Menú de secciones y selector de «fondo blanco», comunes a todas las páginas.

Lo usan portadas.py, proyectos_i18n.py y sembrando.py al escribir sus páginas. Las páginas
hechas a mano (extensiones, kit de marca, privacidad) se ponen al día ejecutándolo solo:

    python -I herramientas/menu.py "$PWD"

Escribe dos bloques que se sustituyen enteros en cada ejecución:
- en <head>, un script mínimo que aplica el tema guardado antes de pintar (sin parpadeo);
- en la cabecera, antes de los idiomas, el menú y el botón del tema, entre <!-- menu --> y <!-- /menu -->.
"""
import io, os, re, sys

# Archivo → (idioma, clave de la sección actual o None)
PAGINAS = {
    "index.html": ("es", "inicio"), "en.html": ("en", "inicio"), "de.html": ("de", "inicio"), "fr.html": ("fr", "inicio"),
    "proyectos.html": ("es", "proyectos"), "projects.html": ("en", "proyectos"), "projekte.html": ("de", "proyectos"), "projets.html": ("fr", "proyectos"),
    "extensiones.html": ("es", "proyectos"), "extensions.html": ("en", "proyectos"), "erweiterungen.html": ("de", "proyectos"), "extensions-fr.html": ("fr", "proyectos"),
    "sembrando.html": ("es", "sembrando"), "sowing.html": ("en", "sembrando"), "aussaat.html": ("de", "sembrando"), "semailles.html": ("fr", "sembrando"),
    "marca.html": ("es", None), "privacy.html": ("es", None),
}
INICIO = {"es": "index.html", "en": "en.html", "de": "de.html", "fr": "fr.html"}
PROY = {"es": "proyectos.html", "en": "projects.html", "de": "projekte.html", "fr": "projets.html"}
SEMB = {"es": "sembrando.html", "en": "sowing.html", "de": "aussaat.html", "fr": "semailles.html"}
TEXTO = {
    "es": dict(nav="Secciones", inicio="Inicio", proyectos="Proyectos", servicios="Qué hacemos", sembrando="Dónde sembramos", contacto="Contacto", tema="Accesibilidad", texto=("Tamaño del texto", "Estándar", "Más grande", "Extra"), color=("Color", "Claro", "Oscuro"), textura=("Textura", "Arrugado", "Liso"),
               lead="Cuéntame qué necesitas. Te respondo en persona, desde Tenerife.", wa="Escríbeme por WhatsApp",
               tel="Teléfono", correo="Correo", lugar="Tenerife, Canarias. Hablo español, inglés, alemán y francés."),
    "en": dict(nav="Sections", inicio="Home", proyectos="Projects", servicios="What we do", sembrando="Where we sow", contacto="Contact", tema="Accessibility", texto=("Text size", "Standard", "Larger", "Extra large"), color=("Tone", "Light", "Dark"), textura=("Texture", "Crumpled", "Plain"),
               lead="Tell me what you need. I reply in person, from Tenerife.", wa="Message me on WhatsApp",
               tel="Phone", correo="Email", lugar="Tenerife, Canary Islands. I speak Spanish, English, German and French."),
    "de": dict(nav="Bereiche", inicio="Start", proyectos="Projekte", servicios="Was wir tun", sembrando="Wo wir säen", contacto="Kontakt", tema="Barrierefreiheit", texto=("Schriftgröße", "Standard", "Größer", "Extra groß"), color=("Ton", "Hell", "Dunkel"), textura=("Textur", "Zerknittert", "Glatt"),
               lead="Erzählen Sie mir, was Sie brauchen. Ich antworte persönlich, von Teneriffa aus.", wa="Schreiben Sie mir auf WhatsApp",
               tel="Telefon", correo="E-Mail", lugar="Teneriffa, Kanarische Inseln. Ich spreche Spanisch, Englisch, Deutsch und Französisch."),
    "fr": dict(nav="Rubriques", inicio="Accueil", proyectos="Projets", servicios="Nos services", sembrando="Où nous semons", contacto="Contact", tema="Accessibilité", texto=("Taille du texte", "Standard", "Plus grande", "Très grande"), color=("Ton", "Clair", "Sombre"), textura=("Texture", "Froissé", "Lisse"),
               lead="Dites-moi ce dont vous avez besoin. Je réponds en personne, depuis Tenerife.", wa="Écrivez-moi sur WhatsApp",
               tel="Téléphone", correo="E-mail", lugar="Tenerife, îles Canaries. Je parle espagnol, anglais, allemand et français."),
}
V_JS = "20261206a"
# Prueba «papel y bic»: desplaza un poco lo que hay en la página según la inclinación de cada faceta
# del papel (assets/papel/papel-relieve.svg, de papel.py). Solo se usa con [data-tema="papel"].
FILTRO_PAPEL = ('<filter id="papel-pliegue" filterUnits="userSpaceOnUse" primitiveUnits="userSpaceOnUse" '
                'x="0" y="0" width="4000" height="20000" color-interpolation-filters="sRGB">'
                '<feImage href="assets/papel/papel-relieve.svg" x="0" y="0" width="900" height="900" preserveAspectRatio="none" result="m"/>'
                '<feTile in="m" result="t"/>'
                # Mapa difuminado: el desplazamiento cambia suave entre facetas, sin saltos en las letras
                '<feGaussianBlur in="t" stdDeviation="6" result="ts"/>'
                '<feDisplacementMap in="SourceGraphic" in2="ts" scale="3" xChannelSelector="R" yChannelSelector="G" result="d"/>'
                # Gaussiano muy leve a la salida: suaviza el pixelado donde el navegador pinta el filtro a 1x
                '<feGaussianBlur in="d" stdDeviation="0.35"/></filter>')
# Papel nuevo en cada carga: assets/papel/papel.js genera la malla de pliegues al azar y escribe con ella
# el mapa del filtro y las capas de CSS. Va en línea justo después del sprite (que tiene el filtro), al
# principio del <body>, para que se aplique antes de pintar. Fuera del <svg>: dentro, el HTML no lo
# leería como texto.
_js = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "papel", "papel.js"), encoding="utf-8").read()
_js = re.sub(r"/\*.*?\*/", "", _js, flags=re.S)
PAPEL_AZAR = "<script>/*papel*/try{" + "".join(l.strip() for l in _js.splitlines()) + "}catch(e){}</script>"
WA = "M12 2a9.9 9.9 0 0 0-8.5 15.1L2 22l5-1.4A10 10 0 1 0 12 2Zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .9.9-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2Zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.6.8-.8 1-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 0 0-.7.3 3 3 0 0 0-.9 2.2 5.2 5.2 0 0 0 1.1 2.8 12 12 0 0 0 4.6 4c1.7.7 2.4.8 3.2.7a2.7 2.7 0 0 0 1.8-1.3 2.2 2.2 0 0 0 .2-1.3c-.1-.1-.3-.2-.5-.3Z"
NOMBRE_LENGUA = {"es": "Español", "en": "English", "de": "Deutsch", "fr": "Français"}
# Las pintaderas (símbolos SVG) salen de datos/symbols.txt, que escribe pintaderas.py
SIMBOLOS = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "symbols.txt"), encoding="utf-8").read().strip()
# Fondo en dos ejes, guardados en localStorage: «color» (oscuro | claro) y «textura» (arrugado | liso).
# Por defecto, claro y arrugado; si el sistema pide más contraste y no se ha elegido nada, liso.
# Claro = data-tema="papel" (marfil, bic azul y rojo); liso = data-liso. ?color= y ?textura= en la URL
# mandan sobre lo guardado, sin guardarlo. «texto» (normal | grande | muy-grande) escala la letra.
CABEZA = ("<script>/*tema*/try{var r=document.documentElement,q=location.search,"
          "c=(/[?&]color=(oscuro|claro)/.exec(q)||[])[1]||localStorage.getItem(\"color\")||\"claro\","
          "x=(/[?&]textura=(arrugado|liso)/.exec(q)||[])[1]||localStorage.getItem(\"textura\")||"
          "(matchMedia(\"(prefers-contrast: more)\").matches?\"liso\":\"arrugado\");"
          "if(c===\"claro\")r.dataset.tema=\"papel\";if(x===\"liso\")r.dataset.liso=\"\";"
          "var z=localStorage.getItem(\"texto\");if(z&&z!==\"normal\")r.dataset.texto=z}catch(e){}</script>")


IDIOMA = {"es": "Idioma", "en": "Language", "de": "Sprache", "fr": "Langue"}


def lenguas_movil(lang, enlaces):
    """Desplegable de idiomas para el móvil, con los mismos enlaces que .nav-lenguas (que en el móvil se oculta).
    enlaces: [(código, href, es_actual)]. Sin banderas: un idioma no es un país."""
    L = ['<details class="lenguas-movil">',
         '  <summary><span class="solo-lector">%s: </span>%s</summary>' % (IDIOMA[lang], lang.upper()),
         '  <ul class="lenguas-movil-panel">']
    for cod, href, actual in enlaces:
        cur = ' aria-current="page"' if actual else ""
        L.append('    <li><a href="%s" hreflang="%s" lang="%s"%s><b>%s</b> %s</a></li>' % (href, cod, cod, cur, cod.upper(), NOMBRE_LENGUA[cod]))
    L += ["  </ul>", "</details>"]
    return L


def bloque(lang, actual, sangria="        ", enlaces=()):
    t = TEXTO[lang]
    items = [("inicio", INICIO[lang], t["inicio"]), ("proyectos", PROY[lang], t["proyectos"]),
             ("servicios", INICIO[lang] + "#h-servicios", t["servicios"]), ("sembrando", SEMB[lang], t["sembrando"]),
             ("contacto", "#contacto", t["contacto"])]
    L = ["<!-- menu -->", '<nav class="nav-secciones" aria-label="%s">' % t["nav"], "  <ul>"]
    for clave, href, txt in items:
        cur = ' aria-current="page"' if clave == actual else ""
        L.append('    <li><a href="%s"%s>%s</a></li>' % (href, cur, txt))
    L += ["  </ul>", "</nav>",
          '<details class="selector-fondo" hidden>',
          '  <summary>%s</summary>' % t["tema"],
          '  <div class="selector-fondo-panel">']
    for nombre, valores in (("color", ("claro", "oscuro")), ("textura", ("arrugado", "liso")),
                            ("texto", ("normal", "grande", "muy-grande"))):
        titulo, *textos = t[nombre]
        L.append('    <fieldset class="segmentos"><legend>%s</legend>' % titulo)
        for valor, txt in zip(valores, textos):
            L.append('      <label><input type="radio" name="%s" value="%s"><span>%s</span></label>' % (nombre, valor, txt))
        L.append('    </fieldset>')
    L += ["  </div>", "</details>"]
    if enlaces:
        L += lenguas_movil(lang, enlaces)
    L += ["<!-- /menu -->"]
    return "\n".join(sangria + x for x in L) + "\n"


def contacto(lang):
    t = TEXTO[lang]
    L = ['<!-- contacto -->',
         '<section class="contacto" id="contacto" aria-labelledby="h-contacto">',
         '  <h2 id="h-contacto">%s</h2>' % t["contacto"],
         '  <p>%s</p>' % t["lead"],
         '  <a class="boton-whatsapp" href="https://wa.me/34623760960">',
         '    <svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="%s"/></svg>' % WA,
         '    %s' % t["wa"],
         '  </a>',
         '  <ul class="contacto-datos">',
         '    <li>%s: <a href="tel:+34623760960">+34 623 760 960</a></li>' % t["tel"],
         '    <li>%s: <span id="email-placeholder">hola [arroba] gofiodesign.eu</span></li>' % t["correo"],
         '    <li>%s</li>' % t["lugar"],
         '  </ul>',
         '</section>',
         '<!-- /contacto -->']
    return "\n".join("      " + x for x in L) + "\n"


def aplicar(s, archivo):
    lang, actual = PAGINAS[archivo]
    # <head>: script del tema
    s = re.sub(r"[ \t]*<script>/\*tema\*/.*?</script>\n", "", s)
    assert "\n  </head>" in s, archivo
    s = s.replace("\n  </head>", "\n    " + CABEZA + "\n  </head>", 1)
    # cabecera: menú antes de los idiomas; fuera el «← Inicio», que ya está en el menú
    s = re.sub(r"[ \t]*<!-- menu -->.*?<!-- /menu -->\n", "", s, flags=re.S)
    s = re.sub(r'[ \t]*<a class="volver"[^\n]*</a>\n', "", s)
    i = s.index('<nav class="nav-lenguas"')
    nav = s[i:s.index("</nav>", i)]
    enlaces = [(m.group(2), m.group(1), "aria-current" in m.group(0))
               for m in re.finditer(r'<a href="([^"]*)" hreflang="(es|en|de|fr)"[^>]*>', nav)]
    i = s.rindex("\n", 0, i) + 1
    s = s[:i] + bloque(lang, actual, enlaces=enlaces) + s[i:]
    # contacto al principio del pie (el correo lo escribe script.js)
    s = re.sub(r"[ \t]*<!-- contacto -->.*?<!-- /contacto -->\n", "", s, flags=re.S)
    s = re.sub(r'[ \t]*<div id="email-placeholder"></div>\n', "", s)
    s = s.replace('<footer class="pie">\n', '<footer class="pie">\n' + contacto(lang), 1)
    # idiomas: «ES, Español» para lectores de pantalla, sin perder el texto visible en el nombre
    for l, nombre in NOMBRE_LENGUA.items():
        s = re.sub(r'(<a href="[^"]*" hreflang="%s"[^>]*?)(?: aria-label="[^"]*")?>%s</a>' % (l, l.upper()),
                   lambda m: '%s aria-label="%s, %s">%s</a>' % (m.group(1), l.upper(), nombre, l.upper()), s)
    # flechas decorativas fuera de los lectores de pantalla
    s = re.sub(r'(?<!<span aria-hidden="true">) (↗|→)</a>', r'<span aria-hidden="true"> \1</span></a>', s)
    s = re.sub(r'(</span>) ↗</a>', r'\1<span aria-hidden="true"> ↗</span></a>', s)
    # sprite de pintaderas al día en todas las páginas
    sprite = ('<svg class="sprite" aria-hidden="true" focusable="false">\n      ' + SIMBOLOS.replace("\n", "\n      ")
              + "\n      " + FILTRO_PAPEL + "\n    </svg>\n    " + PAPEL_AZAR)
    s = re.sub(r'<svg class="sprite" aria-hidden="true" focusable="false">.*?\n    </svg>(?:\n    <script>/\*papel\*/.*?</script>)?', lambda m: sprite, s, count=1, flags=re.S)
    # script.js con versión, para que el botón nuevo no dependa de la caché
    s = re.sub(r'<script src="script\.js(\?v=[^"]*)?"></script>', '<script src="script.js?v=%s"></script>' % V_JS, s)
    return s


if __name__ == "__main__":
    raiz = sys.argv[1]
    for archivo in PAGINAS:
        ruta = os.path.join(raiz, archivo)
        s = io.open(ruta, encoding="utf-8").read()
        n = aplicar(s, archivo)
        if n != s:
            io.open(ruta, "w", encoding="utf-8", newline="\n").write(n)
            print("menú:", archivo)
