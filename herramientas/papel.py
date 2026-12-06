"""Papel arrugado para la prueba de tema «papel y bic».

Escribe dos mosaicos de 900 px sin costuras con la misma malla de pliegues:
- assets/papel/papel-fondo.svg: el papel completo (luces, sombras, pliegues y grano), DETRÁS del contenido;
- assets/papel/papel-relieve.svg: la inclinación de cada faceta (rojo = x, verde = y), que usa el
  filtro #papel-pliegue para desplazar un poco los glifos, como si la tinta siguiera el pliegue;
- assets/papel/papel-sombra.svg: solo las sombras, en blanco y gris, ENCIMA de todo con
  mix-blend-mode: multiply. El blanco no cambia nada; el gris oscurece el texto y las pintaderas
  en las facetas en sombra, como la tinta sobre el papel. No aclara ni lleva grano, para que la
  tinta siga viéndose opaca.

La malla son triángulos con relieve al azar, sombreados con una luz de arriba a la izquierda y difuminados.
En la web, assets/papel/papel.js hace lo mismo en el navegador en cada carga (mosaico de 1440 × 2400 px,
sin repetición visible); estos mosaicos fijos de 900 px solo quedan de respaldo si el script falla.
Si cambias los colores o la luz aquí, cámbialos también en papel.js.

    python -I herramientas/papel.py assets/papel [semilla]
"""
import math, os, random, sys

carpeta = sys.argv[1]
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 5)
T = 900; N = 13; c = T / N
J = 0.42 * c
# vértices con desplazamiento periódico (mosaico sin costuras)
off = {}; h = {}
for i in range(N):
    for j in range(N):
        off[i, j] = (random.uniform(-J, J), random.uniform(-J, J)); h[i, j] = random.uniform(-1, 1) * 45
diag = {(i, j): random.random() < 0.5 for i in range(N) for j in range(N)}


def V(i, j):
    a, b = i % N, j % N; dx, dy = off[a, b]
    return (i * c + dx, j * c + dy, h[a, b])


L = (-0.55, -0.65, 0.52); n = math.sqrt(sum(x * x for x in L)); L = tuple(x / n for x in L)


def normal(p, q, r):
    u = [q[k] - p[k] for k in range(3)]; v = [r[k] - p[k] for k in range(3)]
    nx = u[1] * v[2] - u[2] * v[1]; ny = u[2] * v[0] - u[0] * v[2]; nz = u[0] * v[1] - u[1] * v[0]
    if nz < 0: nx, ny, nz = -nx, -ny, -nz
    m = math.sqrt(nx * nx + ny * ny + nz * nz)
    return nx / m, ny / m, nz / m


def luz(p, q, r):
    """Coseno entre la normal de la faceta y la luz (≈ -0,2 a 1; una faceta plana da ≈ 0,55)."""
    nx, ny, nz = normal(p, q, r)
    return nx * L[0] + ny * L[1] + nz * L[2]


def color_fondo(d):
    # el fondo es liso: luces (papel-luz.svg, screen) y sombras (papel-sombra.svg, multiply) van
    # encima de todo, así iluminan igual el papel, el texto y las imágenes de los proyectos
    return "#f2f0ea"


def color_luz(d):
    # negro (no cambia nada en screen) en las facetas planas o en sombra; gris en las que miran a la luz
    v = int(255 * 0.13 * max(0.0, d - 0.55) / 0.45)
    return "#%02x%02x%02x" % (v, v, v)


def color_sombra(d):
    # blanco en las facetas iluminadas o planas; gris suave solo en las que miran lejos de la luz
    v = int(255 - 26 * max(0.0, 0.55 - d))
    return "#%02x%02x%02x" % (v, v, v)


F = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
caras = []; lineas = []
for i in range(-2, N + 2):
    for j in range(-2, N + 2):
        a, b, cc, d = V(i, j), V(i + 1, j), V(i + 1, j + 1), V(i, j + 1)
        tris = [(a, b, cc), (a, cc, d)] if diag[i % N, j % N] else [(a, b, d), (b, cc, d)]
        for t in tris:
            caras.append((" ".join(F(p[0]) + "," + F(p[1]) for p in t), luz(*t), normal(*t)))
        p, q = (a, cc) if diag[i % N, j % N] else (b, d)  # pliegue: la diagonal de cada celda
        lineas.append("M%s %sL%s %s" % (F(p[0]), F(p[1]), F(q[0]), F(q[1])))
pliegues = "".join(lineas)


def svg(colorear, extra, campo=1):
    polys = "".join('<polygon points="%s" fill="%s" stroke="%s" stroke-width="0.8"/>' % (pts, colorear(x[campo]), colorear(x[campo])) for x in caras for pts in [x[0]])
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900" viewBox="0 0 900 900">'
            '<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter>'
            '<g filter="url(#s)">' + polys + "</g>" + extra + "</svg>")


fondo = svg(color_fondo,
            # sin línea en las aristas: el pliegue se lee solo por el cambio de luz entre facetas
            '<filter id="g" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" stitchTiles="stitch"/>'
              '<feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.43  0 0 0 0 0.4  0 0 0 0.09 0"/></filter><rect width="900" height="900" filter="url(#g)"/>')
sombra = svg(color_sombra, "")
luz_svg = svg(color_luz, "")


def color_relieve(nrm):
    # mapa de desplazamiento: rojo = inclinación en x, verde = en y (128 = plano). Lo usa el filtro
    # #papel-pliegue (menu.py) para torcer un poco los glifos según la faceta sobre la que caen
    nx, ny, _ = nrm
    return "#%02x%02x80" % (int(128 + 160 * max(-0.79, min(0.79, nx))), int(128 + 160 * max(-0.79, min(0.79, ny))))


relieve = svg(color_relieve, "", campo=2)
for nombre, contenido in (("papel-fondo.svg", fondo), ("papel-luz.svg", luz_svg), ("papel-sombra.svg", sombra), ("papel-relieve.svg", relieve)):
    with open(os.path.join(carpeta, nombre), "w") as fh:
        fh.write(contenido)
    print(nombre, len(contenido))
