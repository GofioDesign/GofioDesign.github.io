"""«GOFIO DESIGN» rayado a bolígrafo (versión A1, 6 dic 2026).

Misma silueta del título (Poiret One con la G y la D propias, de assets/marca/titulo-crema.svg),
engordada con un trazo, rellena con rayas de bolígrafo algo irregulares y con un contorno fino
dibujado encima del borde del rayado (no por fuera, así no engorda la letra).

Escribe:
  herramientas/datos/titulo-boli.txt         cuerpo del SVG en currentColor, para meterlo en línea
  assets/marca/titulo-boli-{crema,marron,bic}.svg   piezas sueltas del kit

  python -I herramientas/titulo_boli.py "$PWD"
"""
import io, math, os, random, re, sys

repo = sys.argv[1]
MARCA = os.path.join(repo, "assets", "marca")
f = lambda v: ("%.2f" % v).rstrip("0").rstrip(".")

src = io.open(os.path.join(MARCA, "titulo-crema.svg"), encoding="utf-8").read()
src = re.sub(r"<metadata>.*?</metadata>", "", src, flags=re.S)
TITLE_D = re.findall(r'<path d="([^"]+)"', src)[0]

# Medidas en unidades del título (mayúscula ≈ 72). Equivalen a la prueba A1 a 68 px × 1,4.
GROSOR = 6.3      # trazo que se suma a la letra
CONTORNO = 1.05   # línea del contorno, por dentro del borde
PASO = 3.36       # separación entre rayas
RAYA = 1.33       # grosor de cada raya
ANG = -55         # inclinación del rayado
VB = (22, 19, 636, 82)   # caja ajustada a la letra engordada


def rayas(seed=1):
    rnd = random.Random(seed)
    x0b, y0b, w, h = VB
    cxb, cyb = x0b + w / 2, y0b + h / 2
    a = math.radians(ANG); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    L = math.hypot(w, h); out = []
    k = -L / 2
    while k < L / 2:
        off = k + rnd.uniform(-0.35, 0.35) * PASO
        cx, cy = cxb + nx * off, cyb + ny * off
        x0, y0 = cx - dx * L / 2, cy - dy * L / 2
        x1, y1 = cx + dx * L / 2, cy + dy * L / 2
        mx = (x0 + x1) / 2 + nx * rnd.uniform(-1.7, 1.7)
        my = (y0 + y1) / 2 + ny * rnd.uniform(-1.7, 1.7)
        out.append('<path d="M%s %sQ%s %s %s %s" stroke-width="%s" opacity="%s"/>'
                   % (f(x0), f(y0), f(mx), f(my), f(x1), f(y1), f(RAYA * rnd.uniform(.8, 1.15)), f(rnd.uniform(.72, 1))))
        k += PASO
    return '<g fill="none" stroke="currentColor" stroke-linecap="round">%s</g>' % "".join(out)


def cuerpo(p):
    """p: prefijo de los id, para que no choquen si hay varios en la misma página."""
    x, y, w, h = VB
    caja = 'maskUnits="userSpaceOnUse" x="%s" y="%s" width="%s" height="%s"' % (x, y, w, h)
    letra = '<path id="%sl" transform="translate(20 96)" d="%s"/>' % (p, TITLE_D)
    return ('<defs>%s'
            '<mask id="%sr" %s><use href="#%sl" fill="#fff" stroke="#fff" stroke-width="%s" stroke-linejoin="round"/></mask>'
            '<mask id="%sc" %s><use href="#%sl" fill="#fff" stroke="#fff" stroke-width="%s" stroke-linejoin="round"/>'
            '<use href="#%sl" fill="#000" stroke="#000" stroke-width="%s" stroke-linejoin="round"/></mask></defs>'
            '<g mask="url(#%sr)">%s</g>'
            '<rect x="%s" y="%s" width="%s" height="%s" fill="currentColor" mask="url(#%sc)"/>'
            % (letra, p, caja, p, f(GROSOR), p, caja, p, f(GROSOR), p, f(GROSOR - 2 * CONTORNO),
               p, rayas(), x, y, w, h, p))


io.open(os.path.join(repo, "herramientas", "datos", "titulo-boli.txt"), "w", encoding="utf-8", newline="\n").write(cuerpo("tb-"))
for tono, col in (("crema", "#efe4cf"), ("marron", "#554242"), ("bic", "#17327e")):
    io.open(os.path.join(MARCA, "titulo-boli-%s.svg" % tono), "w", encoding="utf-8", newline="\n").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" role="img" aria-label="GOFIO DESIGN" color="%s">%s</svg>\n'
        % (" ".join(map(str, VB)), col, cuerpo("t-")))
print("ok")
