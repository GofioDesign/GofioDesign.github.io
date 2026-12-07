"""Web de la fuente Latin Tifinagh: gofiodesign.eu/latin-tifinagh/

Escribe latin-tifinagh/index.html (muestra, probador y navegador de caracteres) y
latin-tifinagh/latin-tifinagh.zip (TTF, WOFF2, licencia OFL y LEEME), leyendo la lista de
caracteres de la propia fuente. Se vuelve a ejecutar cada vez que cambie la fuente:

    python -I herramientas/latin_tifinagh_web.py "$PWD"
"""
import io, json, os, sys, unicodedata, zipfile
from fontTools.ttLib import TTFont

raiz = sys.argv[1]
os.chdir(raiz)
WOFF2 = "assets/fonts/latin-tifinagh.woff2"
SALIDA = "latin-tifinagh"
V = "20261207"

# Las diez letras: latina → (tifinagh, nombre de la letra tifinagh, sonido)
DIEZ = [("A", "ⴷ", "yad", "d"), ("C", "ⵎ", "yam", "m"), ("E", "ⵟ", "yaṭ", "ṭ (t enfática)"),
        ("H", "ⴼ", "yaf", "f"), ("I", "ⵊ", "yaj", "j (como la j francesa)"), ("K", "ⴽ", "yak", "k"),
        ("O", "ⵙ", "yas", "s"), ("Q", "ⵕ", "yaṛ", "ṛ (r enfática)"), ("U", "ⵡ", "yaw", "w"),
        ("X", "ⵅ", "yax", "x (como la j española)")]
TIF = {l: (t, n, s) for l, t, n, s in DIEZ}

fuente = TTFont(WOFF2)
cmap = fuente.getBestCmap()


def grupo(c):
    ch = chr(c)
    base = unicodedata.normalize("NFD", ch)[0]
    cat = unicodedata.category(ch)
    if cat == "Lu" and ch == base and ch.isascii():
        return "mayusculas"
    if cat == "Ll" and ch == base and ch.isascii():
        return "minusculas"
    if cat in ("Lu", "Ll", "Lo", "Lt"):
        return "otras"
    if cat == "Nd" or cat == "No":
        return "cifras"
    return "signos"


glifos = []
for c in sorted(cmap):
    if c <= 32 or unicodedata.category(chr(c)) in ("Cc", "Cf", "Zs"):
        continue
    ch = chr(c)
    base = unicodedata.normalize("NFD", ch)[0].upper()
    g = {"c": ch, "u": "%04X" % c, "n": unicodedata.name(ch, ""), "g": grupo(c)}
    if base in TIF and unicodedata.category(ch) in ("Lu", "Ll"):
        g["t"] = TIF[base][0]
    glifos.append(g)

# --- descarga ---------------------------------------------------------------
os.makedirs(SALIDA, exist_ok=True)
ttf = io.BytesIO()
f2 = TTFont(WOFF2)
f2.flavor = None
f2.save(ttf)
leeme = io.open("assets/fonts/LEEME-latin-tifinagh.txt", encoding="utf-8").read()
ofl = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "OFL-latin-tifinagh.txt"), encoding="utf-8").read()
zpath = os.path.join(SALIDA, "latin-tifinagh.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for nombre, datos in (("LatinTifinagh-Regular.ttf", ttf.getvalue()),
                          ("LatinTifinagh-Regular.woff2", open(WOFF2, "rb").read()),
                          ("OFL.txt", ofl.encode("utf-8")), ("LEEME.txt", leeme.encode("utf-8"))):
        info = zipfile.ZipInfo("latin-tifinagh/" + nombre, date_time=(2026, 12, 7, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, datos)
kb = os.path.getsize(zpath) // 1024

SOL = io.open("herramientas/datos/logo-sol.txt", encoding="utf-8").read().strip()

diez_html = "\n".join(
    '          <li><span class="par" aria-hidden="true"><span class="lat">%s</span><span class="flecha">→</span><span class="tif">%s</span></span>'
    '<span class="dato"><strong>%s</strong>: letra tifinagh <em>%s</em> (U+%04X), que suena %s</span></li>'
    % (l, l, l, n, ord(t), s) for l, t, n, s in DIEZ)

GRUPOS = [("todos", "Todos"), ("tifinagh", "Las diez tifinagh"), ("mayusculas", "Mayúsculas"), ("minusculas", "Minúsculas"),
          ("otras", "Con acento y otras"), ("cifras", "Cifras"), ("signos", "Signos")]
filtros = "\n".join('            <label><input type="radio" name="grupo" value="%s"%s><span>%s</span></label>'
                    % (v, " checked" if v == "todos" else "", t) for v, t in GRUPOS)

html = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "latin-tifinagh-plantilla.html"), encoding="utf-8").read()
html = (html.replace("{{V}}", V).replace("{{SOL}}", SOL).replace("{{DIEZ}}", diez_html)
        .replace("{{FILTROS}}", filtros).replace("{{N}}", str(len(glifos))).replace("{{KB}}", str(kb))
        .replace("{{GLIFOS}}", json.dumps(glifos, ensure_ascii=False, separators=(",", ":"))))
io.open(os.path.join(SALIDA, "index.html"), "w", encoding="utf-8", newline="\n").write(html)
print("latin-tifinagh/index.html:", len(glifos), "caracteres; zip", kb, "KB")
