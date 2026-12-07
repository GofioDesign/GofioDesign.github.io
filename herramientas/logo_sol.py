"""Logotipo: la pintadera del sol (Magec), sin letras (6 dic 2026, versión 1 «con marco»).
Desde el 7 dic 2026 va en TINTA PLENA en todas partes (logo-sol.txt = plano).

Marco en línea fina; estrella de ocho puntas con los círculos concéntricos calados,
rellena con rayado de bolígrafo y un contorno fino por dentro del borde (como el título,
ver titulo_boli.py). Para 16-48 px y favicons, el mismo dibujo en tinta plena.

Escribe en herramientas/datos/:
  logo-sol.txt         rayado, en currentColor; lleva @ID@ en los id (cámbialo por un prefijo único
                       en cada uso dentro de la misma página)
  logo-sol-plano.txt   tinta plena, para tamaños pequeños

  python -I herramientas/logo_sol.py "$PWD"
"""
import io, math, os, random, sys

repo = sys.argv[1]
DATOS = os.path.join(repo, "herramientas", "datos")
f = lambda v: ("%.3f" % v).rstrip("0").rstrip(".")

MARCO = 2.6          # línea del marco
CONTORNO = 1.5     # contorno por dentro del borde del rayado
PASO, RAYA, ANG = 3.3, 1.5, -55


def estrella(r_tip, r_val, n=8, curva=0.12, giro=-90):
    """Lados un poco cóncavos: rayos afilados como en la pintadera."""
    pts = []
    for i in range(2 * n):
        a = math.radians(giro + 180 * i / n)
        r = r_tip if i % 2 == 0 else r_val
        pts.append((60 + r * math.cos(a), 60 + r * math.sin(a)))
    d = "M%s %s" % (f(pts[0][0]), f(pts[0][1]))
    for i in range(1, 2 * n + 1):
        p0, p1 = pts[i - 1], pts[i % (2 * n)]
        mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
        d += "Q%s %s %s %s" % (f(mx + (60 - mx) * curva), f(my + (60 - my) * curva), f(p1[0]), f(p1[1]))
    return d + "Z"


circ = lambda r: "M%s 60A%s %s 0 1 0 %s 60A%s %s 0 1 0 %s 60Z" % (f(60 - r), f(r), f(r), f(60 + r), f(r), f(r), f(60 - r))
SOL = estrella(51, 31) + circ(28) + circ(15.5) + circ(7)      # zona de tinta (evenodd)
MARCO_SVG = '<circle cx="60" cy="60" r="56.5" fill="none" stroke="currentColor" stroke-width="%s"/>' % f(MARCO)


def rayas(seed=5):
    rnd = random.Random(seed)
    a = math.radians(ANG); dx, dy = math.cos(a), math.sin(a); nx, ny = -dy, dx
    out = []; k = -60
    while k < 60:
        off = k + rnd.uniform(-.35, .35) * PASO
        cx, cy = 60 + nx * off, 60 + ny * off
        x0, y0, x1, y1 = cx - dx * 60, cy - dy * 60, cx + dx * 60, cy + dy * 60
        mx = (x0 + x1) / 2 + nx * rnd.uniform(-1.4, 1.4); my = (y0 + y1) / 2 + ny * rnd.uniform(-1.4, 1.4)
        out.append('<path d="M%s %sQ%s %s %s %s" stroke-width="%s" opacity="%s"/>'
                   % (f(x0), f(y0), f(mx), f(my), f(x1), f(y1), f(RAYA * rnd.uniform(.8, 1.15)), f(rnd.uniform(.72, 1))))
        k += PASO
    return '<g fill="none" stroke="currentColor" stroke-linecap="round">%s</g>' % "".join(out)


rayado = (MARCO_SVG +
          '<defs><clipPath id="@ID@sol"><path d="%s" clip-rule="evenodd"/></clipPath></defs>'
          '<g clip-path="url(#@ID@sol)">%s<path d="%s" fill="none" stroke="currentColor" stroke-width="%s" stroke-linejoin="round"/></g>'
          % (SOL, rayas(), SOL, f(2 * CONTORNO)))
plano = MARCO_SVG.replace('stroke-width="%s"' % f(MARCO), 'stroke-width="3"') + '<path d="%s" fill="currentColor" fill-rule="evenodd"/>' % SOL

# 7 dic 2026: el logo pasa a tinta plena en todas partes; el rayado queda solo como referencia.
io.open(os.path.join(DATOS, "logo-sol.txt"), "w", encoding="utf-8", newline="\n").write(plano)
io.open(os.path.join(DATOS, "logo-sol-rayado.txt"), "w", encoding="utf-8", newline="\n").write(rayado)
io.open(os.path.join(DATOS, "logo-sol-plano.txt"), "w", encoding="utf-8", newline="\n").write(plano)
print("ok")
