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
    "es": dict(nav="Secciones", inicio="Inicio", proyectos="Proyectos", servicios="Qué hacemos", sembrando="Dónde sembramos", tema="Fondo blanco"),
    "en": dict(nav="Sections", inicio="Home", proyectos="Projects", servicios="What we do", sembrando="Where we sow", tema="White background"),
    "de": dict(nav="Bereiche", inicio="Start", proyectos="Projekte", servicios="Was wir tun", sembrando="Wo wir säen", tema="Weißer Hintergrund"),
    "fr": dict(nav="Rubriques", inicio="Accueil", proyectos="Projets", servicios="Nos services", sembrando="Où nous semons", tema="Fond blanc"),
}
V_JS = "20261205"
# Las pintaderas (símbolos SVG) salen de datos/symbols.txt, que escribe pintaderas.py
SIMBOLOS = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "symbols.txt"), encoding="utf-8").read().strip()
# Tema guardado, o fondo blanco si el sistema pide más contraste y no se ha elegido nada
CABEZA = ("<script>/*tema*/try{var t=localStorage.getItem(\"tema\");"
          "if(t===\"claro\"||(!t&&matchMedia(\"(prefers-contrast: more)\").matches))"
          "document.documentElement.dataset.tema=\"claro\"}catch(e){}</script>")


def bloque(lang, actual, sangria="        "):
    t = TEXTO[lang]
    items = [("inicio", INICIO[lang], t["inicio"]), ("proyectos", PROY[lang], t["proyectos"]),
             ("servicios", INICIO[lang] + "#h-servicios", t["servicios"]), ("sembrando", SEMB[lang], t["sembrando"])]
    L = ["<!-- menu -->", '<nav class="nav-secciones" aria-label="%s">' % t["nav"], "  <ul>"]
    for clave, href, txt in items:
        cur = ' aria-current="page"' if clave == actual else ""
        L.append('    <li><a href="%s"%s>%s</a></li>' % (href, cur, txt))
    L += ["  </ul>", "</nav>",
          '<button type="button" class="boton-tema" aria-pressed="false" hidden>%s</button>' % t["tema"],
          "<!-- /menu -->"]
    return "\n".join(sangria + x for x in L) + "\n"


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
    i = s.rindex("\n", 0, i) + 1
    s = s[:i] + bloque(lang, actual) + s[i:]
    # sprite de pintaderas al día en todas las páginas
    sprite = '<svg class="sprite" aria-hidden="true" focusable="false">\n      ' + SIMBOLOS.replace("\n", "\n      ") + "\n    </svg>"
    s = re.sub(r'<svg class="sprite" aria-hidden="true" focusable="false">.*?\n    </svg>', lambda m: sprite, s, count=1, flags=re.S)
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
