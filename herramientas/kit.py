"""Genera los SVG del kit de marca Gofio Design (pintadera de dientes de sierra)."""
import io, re, sys, os
repo, S = sys.argv[1], sys.argv[2]
OUT = os.path.join(repo, "assets", "marca")
BRAND = os.path.join(repo, "assets", "brand")
BARRO, HONDO, CREMA, MARRON, AMBAR = "#8b421e", "#59220d", "#efe4cf", "#554242", "#e6b458"

# Pintadera del sol (logo_sol.py): en tinta plena en todas partes desde el 7 dic 2026
LOGO = io.open(os.path.join(S, "logo-sol.txt"), encoding="utf-8").read().strip().replace("@ID@", "k-")   # 120x120, currentColor
LOGO16 = io.open(os.path.join(S, "logo-sol-plano.txt"), encoding="utf-8").read().strip()
# «GOFIO DESIGN» en Latin Tifinagh (nombre_tifinagh.py): mayúscula 100, base en y=100, empieza en x=0
_nm = io.open(os.path.join(S, "nombre-tifinagh.txt"), encoding="utf-8").read().split("\n", 1)
NOMBRE_W = float(_nm[0].split()[1]); NOMBRE = _nm[1].strip()


def nombre(x, y_cap, cap):
    """El nombre con la mayúscula de alto `cap`, empezando en x y con la mayúscula arriba en y_cap."""
    k = cap / 100.0
    return '<g transform="translate(%.2f %.2f) scale(%.4f)">%s</g>' % (x, y_cap, k, NOMBRE), NOMBRE_W * k


def nombre_en_caja(x, y, w, h):
    """El nombre centrado en la caja (x, y, w, h), lo más grande que quepa."""
    cap = min(h * 0.62, w / NOMBRE_W * 100)
    g, nw = nombre(x + (w - NOMBRE_W * cap / 100) / 2, y + (h - cap) / 2, cap)
    return g


# Sistema del logotipo (7 dic 2026), medido con el propio sol (diámetro D = 120):
#   horizontal (A): mayúscula = diámetro del círculo interior (56/120 = 47 %); separación = su radio (28)
#   vertical (C):   mayúscula = 30 % de D; separación = 28
#   espacio de respeto = 28 (radio del círculo interior) alrededor; por debajo de 120 px / 30 mm, solo el sol
CAP_H, CAP_V, AIRE = 56.0, 36.0, 28.0
FRISO = io.open(os.path.join(repo, "assets", "pintaderas", "friso.svg"), encoding="utf-8").read()

# Silueta plana de «GOFIO DESIGN» (Poiret One con la G y la D propias), tomada del título del kit anterior
src = io.open(os.path.join(OUT, "titulo-crema.svg"), encoding="utf-8").read()
src = re.sub(r"<metadata>.*?</metadata>", "", src, flags=re.S)
TITLE_D = re.findall(r'<path d="([^"]+)"', src)[0]
TITLE = '<g transform="translate(20 96)"><path d="%s"/></g>' % TITLE_D   # en caja 682x120


def svg(vb, body, label, color=None, extra=""):
    c = ' color="%s"' % color if color else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="%s" role="img" aria-label="%s"%s>%s%s</svg>\n'
            % (vb, label, c, extra, body))


def write(path, text):
    io.open(path, "w", encoding="utf-8", newline="\n").write(text)


files = {}
# Logotipo (pintadera) en tres tintas planas
for tone, col in (("crema", CREMA), ("marron", MARRON), ("ambar", AMBAR)):
    files["logotipo-%s.svg" % tone] = svg("0 0 120 120", LOGO, "Gofio Design", col)
# La pintadera en tinta plena, para 16 px
for tone, col in (("crema", CREMA), ("marron", MARRON)):
    files["sol-plano-%s.svg" % tone] = svg("0 0 120 120", LOGO16, "Gofio Design", col)
# Título plano
for tone, col in (("crema", CREMA), ("marron", MARRON)):
    files["titulo-%s.svg" % tone] = svg("0 0 682 120", nombre_en_caja(20, 0, 642, 120), "GOFIO DESIGN", col)
# Las piezas que antes llevaban el título rayado (redes.py, tarjeta.py, og.py) leen titulo-boli-*.svg con la
# caja 22 19 636 82: desde el 7 dic 2026 llevan el nombre en Latin Tifinagh (titulo_boli.py queda como archivo).
for tone, col in (("crema", CREMA), ("marron", MARRON), ("bic", "#17327e")):
    files["titulo-boli-%s.svg" % tone] = svg("22 19 636 82", nombre_en_caja(22, 19, 636, 82), "GOFIO DESIGN", col)
# Logotipo horizontal: pintadera y título en línea
for tone, col in (("crema", CREMA), ("marron", MARRON)):
    g, nw = nombre(120 + AIRE, (120 - CAP_H) / 2, CAP_H)
    body = '<svg width="120" height="120" viewBox="0 0 120 120">%s</svg>%s' % (LOGO, g)
    files["horizontal-%s.svg" % tone] = svg("0 0 %.1f 120" % (120 + AIRE + nw), body, "Gofio Design", col)
# Logotipo vertical: pintadera encima, título debajo
for tone, col in (("crema", CREMA), ("marron", MARRON)):
    nw = NOMBRE_W * CAP_V / 100; W = max(120, nw)
    g, _ = nombre((W - nw) / 2, 120 + AIRE, CAP_V)
    body = '<svg x="%.2f" y="0" width="120" height="120" viewBox="0 0 120 120">%s</svg>%s' % ((W - 120) / 2, LOGO, g)
    files["vertical-%s.svg" % tone] = svg("0 0 %.1f %.1f" % (W, 120 + AIRE + CAP_V), body, "Gofio Design", col)
# Icono de app: barro a sangre con la pintadera en crema
files["icono-app.svg"] = svg("0 0 512 512",
    '<rect width="512" height="512" fill="%s"/><svg x="76" y="76" width="360" height="360" viewBox="0 0 120 120">%s</svg>' % (BARRO, LOGO),
    "Gofio Design", CREMA)
# Favicon: la pintadera del sol en tinta plena, crema a sangre sobre barro.
# El mismo dibujo sirve para favicon.ico, apple-touch-icon e icon-192/512.
FAVICON = ('<rect width="120" height="120" fill="%s"/>'
           '<svg x="-1.5" y="-1.5" width="123" height="123" viewBox="0 0 120 120">%s</svg>' % (BARRO, LOGO16))
# Favicon de la pestaña: la pintadera sola, sin cuadrado (fondo transparente). Barro sobre pestañas claras,
# crema sobre pestañas oscuras. Los iconos de app (apple-touch-icon, icon-192/512) siguen con el barro a sangre.
FAVICON_TAB = ('<style>svg{color:%s}@media (prefers-color-scheme:dark){svg{color:%s}}</style>'
               '<svg width="120" height="120" viewBox="0 0 120 120">%s</svg>' % (BARRO, CREMA, LOGO16))
files["favicon.svg"] = svg("0 0 120 120", FAVICON_TAB, "Gofio Design")
# Imagen para redes 1200x630: barro, frisos arriba y abajo, pintadera y título
tile = re.sub(r'^<svg[^>]*>|</svg>\s*$', "", FRISO.strip())
og = ('<defs><pattern id="friso" width="192" height="44" patternUnits="userSpaceOnUse">%s</pattern></defs>'
      '<rect width="1200" height="630" fill="%s"/>'
      '<svg y="40" width="1200" height="44"><rect width="1200" height="44" fill="url(#friso)"/></svg>'
      '<svg y="546" width="1200" height="44"><rect width="1200" height="44" fill="url(#friso)"/></svg>'
      '%s'
      % (tile, BARRO, (lambda k, x0: '<g transform="translate(%.1f %.1f) scale(%.4f)"><svg width="120" height="120" viewBox="0 0 120 120">%s</svg>%s</g>'
                       % (x0, 315 - 60 * k, k, LOGO, nombre(120 + AIRE, (120 - CAP_H) / 2, CAP_H)[0]))(
          960 / (120 + AIRE + NOMBRE_W * CAP_H / 100), 120)))
files["og-image.svg"] = svg("0 0 1200 630", og, "Gofio Design, cultivamos soluciones", CREMA)

for name, text in files.items():
    write(os.path.join(OUT, name), text)

# Archivos que usan las otras páginas del sitio
write(os.path.join(BRAND, "logo-sello.svg"), files["logotipo-marron.svg"])
write(os.path.join(BRAND, "logo-sello-oscuro.svg"), files["logotipo-crema.svg"])
write(os.path.join(BRAND, "favicon.svg"), files["favicon.svg"])

# Fuentes para rasterizar (se renderizan con Chrome sin ventana)
R = os.path.join(S, "raster"); os.makedirs(R, exist_ok=True)
page = lambda w, h, body: ('<!doctype html><html><head><style>html,body{margin:0;width:%dpx;height:%dpx;overflow:hidden;background:transparent}'
                           'svg{display:block;width:%dpx;height:%dpx}</style></head><body>%s</body></html>' % (w, h, w, h, body))
inline = lambda vb, body, col, bg="": '<svg viewBox="%s" style="color:%s">%s%s</svg>' % (vb, col, bg, body)
write(os.path.join(R, "og.html"), page(1200, 630, inline("0 0 1200 630", og, CREMA)))
for size in (180, 192, 512):
    write(os.path.join(R, "icon-%d.html" % size), page(size, size, inline("0 0 120 120", FAVICON, CREMA)))
for size in (16, 32, 48):
    write(os.path.join(R, "fav-%d.html" % size), page(size, size, inline("0 0 120 120",
          '<svg width="120" height="120" viewBox="0 0 120 120">%s</svg>' % LOGO16, BARRO)))
print("ok", len(files))
