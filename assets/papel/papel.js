/* Papel arrugado nuevo en cada carga (port de herramientas/papel.py). Genera una malla de pliegues al azar
   en un mosaico de 1440 × 2400 px (más ancho que casi cualquier pantalla y casi tres pantallas de alto, así
   que la repetición no se ve) y escribe con la misma malla el mapa del filtro #papel-pliegue y las tres
   capas de CSS (fondo, luces y sombras). menu.py lo mete en línea al principio del <body> de cada página;
   si falla, quedan los mosaicos fijos de assets/papel/. */
(function () {
  var TW = 1440, TH = 2400, c = 900 / 13, NX = Math.round(TW / c), NY = Math.round(TH / c), cx = TW / NX, cy = TH / NY;
  var J = 0.42 * c, R = Math.random, off = [], alt = [], diag = [], i, j, k;
  for (i = 0; i < NX; i++) for (j = 0; j < NY; j++) {
    k = i * NY + j; off[k] = [(R() * 2 - 1) * J, (R() * 2 - 1) * J]; alt[k] = (R() * 2 - 1) * 45; diag[k] = R() < 0.5;
  }
  function m(a, n) { return ((a % n) + n) % n; }
  function V(i, j) { var k = m(i, NX) * NY + m(j, NY); return [i * cx + off[k][0], j * cy + off[k][1], alt[k]]; }
  var L = [-0.55, -0.65, 0.52], n = Math.hypot(L[0], L[1], L[2]); L = [L[0] / n, L[1] / n, L[2] / n];
  function normal(p, q, r) {
    var u = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], v = [r[0] - p[0], r[1] - p[1], r[2] - p[2]];
    var x = u[1] * v[2] - u[2] * v[1], y = u[2] * v[0] - u[0] * v[2], z = u[0] * v[1] - u[1] * v[0];
    if (z < 0) { x = -x; y = -y; z = -z; }
    var h = Math.hypot(x, y, z); return [x / h, y / h, z / h];
  }
  function gris(v) { v = Math.max(0, Math.min(255, v | 0)).toString(16); if (v.length < 2) v = "0" + v; return "#" + v + v + v; }
  function hex(v) { v = (v | 0).toString(16); return v.length < 2 ? "0" + v : v; }
  var caras = [], a, b, cc, d, tris, t, nr;
  for (i = -2; i < NX + 2; i++) for (j = -2; j < NY + 2; j++) {
    a = V(i, j); b = V(i + 1, j); cc = V(i + 1, j + 1); d = V(i, j + 1);
    tris = diag[m(i, NX) * NY + m(j, NY)] ? [[a, b, cc], [a, cc, d]] : [[a, b, d], [b, cc, d]];
    for (k = 0; k < 2; k++) {
      t = tris[k]; nr = normal(t[0], t[1], t[2]);
      caras.push([t.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" "),
                  nr[0] * L[0] + nr[1] * L[1] + nr[2] * L[2], nr]);
    }
  }
  function svg(color, extra) {
    var s = "", f, x;
    for (x = 0; x < caras.length; x++) { f = color(caras[x]); s += '<polygon points="' + caras[x][0] + '" fill="' + f + '" stroke="' + f + '" stroke-width="0.8"/>'; }
    return '<svg xmlns="http://www.w3.org/2000/svg" width="' + TW + '" height="' + TH + '" viewBox="0 0 ' + TW + " " + TH + '">' +
      '<filter id="s" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="5"/></filter>' +
      '<g filter="url(#s)">' + s + "</g>" + (extra || "") + "</svg>";
  }
  function url(s) { return "data:image/svg+xml," + encodeURIComponent(s); }
  var luz = svg(function (f) { return gris(255 * 0.13 * Math.max(0, f[1] - 0.55) / 0.45); });
  var sombra = svg(function (f) { return gris(255 - 26 * Math.max(0, 0.55 - f[1])); });
  var relieve = svg(function (f) {
    var c2 = function (v) { return hex(128 + 160 * Math.max(-0.79, Math.min(0.79, v))); };
    return "#" + c2(f[2][0]) + c2(f[2][1]) + "80";
  });
  var grano = '<svg xmlns="http://www.w3.org/2000/svg" width="' + TW + '" height="' + TH + '">' +
    '<filter id="g" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="3" stitchTiles="stitch"/>' +
    '<feColorMatrix values="0 0 0 0 0.45  0 0 0 0 0.43  0 0 0 0 0.4  0 0 0 0.09 0"/></filter><rect width="100%" height="100%" filter="url(#g)"/></svg>';
  var e = document.documentElement.style, img = document.querySelector("#papel-pliegue feImage");
  img.setAttribute("href", url(relieve)); img.setAttribute("width", TW); img.setAttribute("height", TH);
  e.setProperty("--papel-fondo", 'url("' + url(grano) + '")');
  e.setProperty("--papel-luz", 'url("' + url(luz) + '")');
  e.setProperty("--papel-sombra", 'url("' + url(sombra) + '")');
  e.setProperty("--papel-tam", TW + "px " + TH + "px");
})();
