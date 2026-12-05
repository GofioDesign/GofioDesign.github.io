import math
f = lambda v: f"{v:.1f}".rstrip('0').rstrip('.')
# Cuadrado dual: cuadrado, borde interior, doble diagonal, mitad inferior derecha con trama de puntos
dots = []
for y in range(40, 101, 8):
    for x in range(40, 101, 8):
        if x + y >= 144 and x <= 100 and y <= 100:  # primera fila pegada a la diagonal
            dots.append(f'<circle cx="{x}" cy="{y}" r="1.9"/>')
cuadrado = ('<symbol id="p-cuadrado" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round">'
  '<rect x="6" y="6" width="108" height="108" rx="5"/><rect x="16" y="16" width="88" height="88" rx="2"/>'
  '<path d="M16 104 104 16M28 104 104 28"/></g>'
  '<g fill="currentColor">' + ''.join(dots) + '</g></symbol>')
# Circulo de la unidad: anillos, corona de trazos oblicuos, centro
ticks = []
for i in range(28):
    a = 2 * math.pi * i / 28; b = a + math.radians(14)
    x1, y1 = 60 + 43 * math.cos(a), 60 + 43 * math.sin(a)
    x2, y2 = 60 + 51 * math.cos(b), 60 + 51 * math.sin(b)
    ticks.append(f'M{f(x1)} {f(y1)} {f(x2)} {f(y2)}')
circulo = ('<symbol id="p-circulo" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">'
  '<circle cx="60" cy="60" r="54"/><circle cx="60" cy="60" r="40"/>'
  f'<path d="{" ".join(ticks)}"/>'
  '<circle cx="60" cy="60" r="27"/><circle cx="60" cy="60" r="16"/></g>'
  '<circle cx="60" cy="60" r="5" fill="currentColor"/></symbol>')
# Triangulo divino: triangulo con bandas horizontales y triangulo invertido liso en el centro
segs = []
# Bandas a paso constante, alineadas con el borde superior del triángulo
# invertido (y=55) y con la base (y=101): 46/7 de separación en todo el dibujo.
paso_t = 46 / 7
for k in range(-7, 7):
    y = 55 + k * paso_t
    if k == 0: continue                       # ahí va el borde del triángulo invertido
    hw = (y - 8) / 93 * 53 - 3                # medio ancho del triángulo exterior, con margen
    if hw <= 2: continue
    L, R = 60 - hw, 60 + hw
    if y > 55:
        ihw = (101 - y) / 46 * 26 + 3         # medio ancho del triángulo invertido, con margen
        if L < 60 - ihw: segs.append(f'M{f(L)} {f(y)}H{f(60 - ihw)}')
        if 60 + ihw < R: segs.append(f'M{f(60 + ihw)} {f(y)}H{f(R)}')
    else:
        segs.append(f'M{f(L)} {f(y)}H{f(R)}')
triangulo = ('<symbol id="p-triangulo" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-linejoin="round">'
  '<path stroke-width="2.5" d="M60 8 113 101H7Z"/><path stroke-width="2.5" d="M34 55H86L60 101Z"/>'
  f'<path stroke-width="1.8" stroke-linecap="round" d="{"".join(segs)}"/></g></symbol>')

# --- Pintaderas añadidas el 5 dic 2026, para tener más variedad (mismo trazo de 2,5) ---
# Sol: círculo, estrella de ocho puntas y anillo con centro
puntas = []
for i in range(8):
    a = 2 * math.pi * i / 8 - math.pi / 2
    a1, a2 = a - math.pi / 8, a + math.pi / 8
    puntas.append(f'M{f(60 + 52 * math.cos(a))} {f(60 + 52 * math.sin(a))}L{f(60 + 28 * math.cos(a1))} {f(60 + 28 * math.sin(a1))}L{f(60 + 28 * math.cos(a2))} {f(60 + 28 * math.sin(a2))}Z')
sol = ('<symbol id="p-sol" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round">'
  '<circle cx="60" cy="60" r="56"/>'
  f'<path d="{"".join(puntas)}"/>'
  '<circle cx="60" cy="60" r="20"/><circle cx="60" cy="60" r="10"/></g>'
  '<circle cx="60" cy="60" r="3.5" fill="currentColor"/></symbol>')
# Ecos: triángulos concéntricos con punto central
def tri(c, r):
    pts = [(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a))) for a in (-90, 30, 150)]
    return "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
ecos = ('<symbol id="p-ecos" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round">'
  f'<path d="{"".join(tri((60, 70), r) for r in (60, 46, 32, 18))}"/></g>'
  '<circle cx="60" cy="70" r="3.5" fill="currentColor"/></symbol>')
# Mariposa: dos triángulos que se tocan en la punta, con bandas verticales
bandas = []
for x in range(16, 55, 7):
    h = (60 - x) / 50 * 38 - 4
    if h > 2:
        bandas.append(f'M{x} {f(60 - h)}V{f(60 + h)}M{120 - x} {f(60 - h)}V{f(60 + h)}')
mariposa = ('<symbol id="p-mariposa" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round">'
  '<path stroke-width="2.5" d="M8 18 60 60 8 102ZM112 18 60 60 112 102Z"/>'
  f'<path stroke-width="1.8" d="{"".join(bandas)}"/></g></symbol>')
# Espiral: crecimiento desde el centro
pts = []
for i in range(0, 361 * 3 + 1, 10):
    a = math.radians(i); r = 4 + 50 * i / 1080
    pts.append(f"{f(60 + r * math.cos(a))} {f(60 + r * math.sin(a))}")
espiral = ('<symbol id="p-espiral" viewBox="0 0 120 120">'
  f'<path d="M{"L".join(pts)}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
  '<circle cx="64" cy="60" r="3.5" fill="currentColor"/></symbol>')
# Recinto: cuadrado con borde de dientes de sierra y cuadrados concéntricos
dientes = []
paso = 12
for i in range(9):
    x0 = 6 + i * paso
    dientes.append(f'M{x0} 6L{x0 + paso / 2} 16L{x0 + paso} 6')
    dientes.append(f'M{x0} 114L{x0 + paso / 2} 104L{x0 + paso} 114')
    dientes.append(f'M6 {x0}L16 {x0 + paso / 2}L6 {x0 + paso}')
    dientes.append(f'M114 {x0}L104 {x0 + paso / 2}L114 {x0 + paso}')
recinto = ('<symbol id="p-recinto" viewBox="0 0 120 120">'
  '<g fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round">'
  '<rect x="6" y="6" width="108" height="108" rx="5"/>'
  f'<path stroke-width="1.8" d="{"".join(dientes)}"/>'
  '<rect x="26" y="26" width="68" height="68" rx="2"/><rect x="40" y="40" width="40" height="40" rx="2"/></g>'
  '<rect x="54" y="54" width="12" height="12" fill="currentColor"/></symbol>')
print(cuadrado); print(circulo); print(triangulo)
print(sol); print(ecos); print(mariposa); print(espiral); print(recinto)
