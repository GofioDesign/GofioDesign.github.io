"""«GOFIO DESIGN» en Latin Tifinagh convertido a trazados (7 dic 2026).

Escribe herramientas/datos/nombre-tifinagh.txt: un <path> en currentColor con la mayúscula de
100 unidades de alto, la línea de base en y=100 y el nombre empezando en x=0. En la primera
línea va el ancho: «ANCHO 1234.5». Lo usan kit.py (logotipos) y titulo_magec() de este mismo
módulo para las piezas que antes llevaban el título rayado.

  python -I herramientas/nombre_tifinagh.py "$PWD"
"""
import io, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

TEXTO = "GOFIO DESIGN"
TRACKING = 0.06   # espaciado entre letras, en em (como .titulo de la web)


def nombre(fuente, texto=TEXTO, tracking=TRACKING):
    f = TTFont(fuente); cm = f.getBestCmap(); gs = f.getGlyphSet()
    upm = f["head"].unitsPerEm; cap = f["OS/2"].sCapHeight
    k = 100.0 / cap                     # mayúscula = 100
    pen = SVGPathPen(gs, ntos=lambda v: ("%.2f" % v).rstrip("0").rstrip("."))
    x = 0.0
    for i, ch in enumerate(texto):
        gn = cm[ord(ch)]
        gs[gn].draw(TransformPen(pen, (k, 0, 0, -k, x, 100)))
        x += gs[gn].width * k + (tracking * upm * k if i < len(texto) - 1 else 0)
    return x, pen.getCommands()


if __name__ == "__main__":
    repo = sys.argv[1]
    ancho, d = nombre(os.path.join(repo, "assets", "fonts", "latin-tifinagh.woff2"))
    io.open(os.path.join(repo, "herramientas", "datos", "nombre-tifinagh.txt"), "w", encoding="utf-8", newline="\n").write(
        "ANCHO %.1f\n<path d=\"%s\" fill=\"currentColor\"/>\n" % (ancho, d))
    print("ok", round(ancho, 1))
