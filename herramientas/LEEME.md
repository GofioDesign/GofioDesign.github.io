# Herramientas de generación

El sitio no tiene paso de compilación. Estos scripts escriben los HTML y los recursos de marca, y el resultado se sube al repositorio tal cual. Hay que ejecutarlos desde la raíz del repositorio con Python 3.

`datos/` guarda las piezas intermedias: los símbolos de las tres pintaderas y el logotipo en sus versiones principal y de 16 px.

## Cambiar texto de las portadas (index, en, de, fr)

Los textos de los cuatro idiomas están en `PAGES`, dentro de `portadas.py`. No edites los HTML a mano: se sobrescriben.

Si cambias `portada.css` o los favicons, sube `V_CSS` o `V_FAVICON` al principio de `portadas.py` para que los navegadores no usen la copia antigua. Las demás páginas llevan el mismo `?v=` escrito a mano.

```sh
python -I herramientas/portadas.py "$PWD" herramientas/datos/symbols.txt herramientas/datos/logo-inner.txt
```

## Añadir o cambiar un proyecto

1. Edita la ficha en `proyectos.html`, que es la versión española y la fuente de las demás.
2. Añade la traducción de cada texto nuevo a la lista `T` de `proyectos_i18n.py`. Cada fila es `(es, en, de, fr)`.
3. Genera `projects.html`, `projekte.html` y `projets.html`:

```sh
python -I herramientas/proyectos_i18n.py "$PWD"
```

Si falta una traducción, el script se detiene y muestra qué texto falta.

## SEO y Open Graph

`seo_lib.py` escribe Open Graph, la tarjeta de X/Twitter y el JSON-LD. `poner_bloque()` sustituye el bloque entero de la página, así que los scripts se pueden ejecutar las veces que haga falta sin duplicarlo. La descripción del estudio para el JSON-LD es `DESC_ORG`. Lo usan `portadas.py` y `proyectos_i18n.py`. Para el kit y privacidad:

```sh
python -I herramientas/seo_interiores.py "$PWD"
```

Imágenes OG (`assets/og/`): `og.py` escribe un HTML por imagen, que luego se rasteriza con Chrome sin ventana a 1200 × 630.

```sh
python -I herramientas/og.py "$PWD" <carpeta-temporal>
# por cada <carpeta-temporal>/og/NOMBRE.html:
chrome --headless=new --hide-scrollbars --allow-file-access-from-files --window-size=1200,630 \
  --virtual-time-budget=3000 --screenshot=assets/og/NOMBRE.png file:///<carpeta-temporal>/og/NOMBRE.html
```

## Marca

- `latin_tifinagh.py` (7 dic 2026): genera la fuente de titulares `assets/fonts/latin-tifinagh.woff2` (Julius Sans One con diez letras en forma tifinagh, a partir de Noto Sans Tifinagh). Licencia en `assets/fonts/LEEME-latin-tifinagh.txt`; no se puede llamar «Julius» (nombre reservado).
  ```sh
  python -I herramientas/latin_tifinagh.py JuliusSansOne-Regular.ttf NotoSansTifinagh-Regular.ttf assets/fonts/latin-tifinagh.woff2
  ```
- `nombre_tifinagh.py`: «GOFIO DESIGN» en Latin Tifinagh a trazos (`datos/nombre-tifinagh.txt`), para kit.py y sello.py. Ejecútalo antes que ellos si cambia la fuente.
- Orden para rehacer el kit: `logo_sol.py` → `nombre_tifinagh.py` → `kit.py` → `sello.py` → `redes.py` → `tarjeta.py` → `og.py` (+ Chrome) → zip. `titulo_boli.py` queda como archivo: desde el 7 dic 2026 kit.py escribe `titulo-boli-*.svg` con el nombre en Latin Tifinagh.

- `logo_sistema.py`: geometría del logotipo pintadera. Escribe `datos/logo-prop.txt` (principal) y `datos/logo-16.txt` (solo el GD) y una página de vista previa. Si cambia el logotipo, copia `logo-prop.txt` sobre `logo-inner.txt`.
  ```sh
  python -I herramientas/logo_sistema.py vista.html herramientas/datos/logo-prop.txt herramientas/datos/logo-16.txt
  ```
- `pintaderas.py`: imprime los tres símbolos (`python -I herramientas/pintaderas.py > herramientas/datos/symbols.txt`).
- `kit.py`: escribe los SVG de `assets/marca/`, el favicon (`assets/brand/favicon.svg`, el sello completo a sangre sobre barro) y los HTML para rasterizar `favicon.ico`, `favicon-16/32`, `apple-touch-icon` e `icon-192/512` con ese mismo dibujo.
  ```sh
  python -I herramientas/kit.py "$PWD" herramientas/datos
  ```
- `redes.py`: escribe el vertical con lema (`assets/marca/vertical-lema-*.svg`), los PNG de todos los logotipos (`assets/marca/png/`) y el avatar y las portadas de redes (`assets/marca/redes/`). El lema y el descriptor están arriba del script. Necesita `fonttools` y `brotli`; los PNG se sacan con Chrome sin ventana (variable `CHROME`), porque cairosvg no pinta bien el rayado a bolígrafo. Después hay que rehacer el zip del kit.
  ```sh
  python -I herramientas/redes.py "$PWD"
  ```
- `tarjeta.py`: tarjeta de visita (SVG) en `assets/marca/tarjeta-visita/` y la ficha `juangonzalez.vcf`, que hay que copiar a `personal/`. Nombre, cargo, lema, descriptor y estilo del separador están arriba del script. Necesita `fonttools`, `brotli` y `segno`; el PNG y el PDF de imprenta (2 páginas, 91 × 61 mm) los saca el propio script con Chrome sin ventana. Escribe también `*-guias.svg` con el corte y el margen de seguridad, solo para revisar: no se suben.
  ```sh
  python -I herramientas/tarjeta.py "$PWD" assets/marca/tarjeta-visita && mv assets/marca/tarjeta-visita/juangonzalez.vcf personal/ && rm assets/marca/tarjeta-visita/*-guias.svg
  ```
- `sello.py`: escribe el sello «Un proyecto Gofio Design» en `assets/sello/`. Necesita `fonttools` y `brotli`; conviene instalarlos en un entorno virtual.
  ```sh
  python -I herramientas/sello.py "$PWD" herramientas/datos
  ```
  **No cambies las rutas de `assets/sello/`.** Otras webs enlazan esos archivos directamente, y es así como el sello se actualiza solo.

## Dónde estamos sembrando (novedades de las otras webs)

`sembrando.py` junta lo último de las otras webs y de los procesos abiertos y escribe `sembrando.html`, `sowing.html`, `aussaat.html`, `semailles.html` y el feed `sembrando.xml`. Toma la cabecera, el pie y el `<head>` de las páginas de proyectos de cada idioma, así que hay que ejecutarlo después de `proyectos_i18n.py` si cambian. No edites a mano las cuatro páginas ni el feed.

La Action `.github/workflows/sembrando.yml` lo ejecuta cada mañana y sube los cambios a `main`. También corre al cambiar los datos y se puede lanzar a mano desde la pestaña Actions.

- `datos/sembrando-fuentes.json`: webs que se leen solas. `"tipo": "feed"` para RSS o Atom; `"tipo": "sitemap"` para webs sin feed (Diez Claves), que toma las páginas con `lastmod` más reciente que pasen `filtro` y saca el título y la descripción de cada página.
- `datos/sembrando-manual.json`: entradas escritas a mano (procesos en el territorio, webs sin feed ni sitemap). Cada una lleva `fecha` (AAAA-MM-DD), `proyecto`, `web`, `url` (o `null`), `titulo` y `resumen` por idioma (`{"es": …, "en": …}`). Lo que no esté traducido se muestra en el idioma original con su etiqueta. Con `"publicado": false` la entrada se guarda pero no sale.
- `datos/sembrando-cache.json`: lo último que se leyó de cada fuente. Si una web no responde se usa esto, así que la página nunca se queda vacía.

```sh
python -I herramientas/sembrando.py "$PWD"            # descarga y escribe
python -I herramientas/sembrando.py "$PWD" --sin-red  # solo caché y entradas a mano
```

## Menú de secciones y menú «Accesibilidad»

`menu.py` escribe en todas las páginas el menú (Inicio, Proyectos, Qué hacemos, Dónde sembramos) y el menú «Accesibilidad» (color Oscuro/Claro, textura Arrugado/Liso y tamaño del texto; por defecto Claro y Arrugado; se guarda en localStorage «color», «textura» y «texto»; ?color= y ?textura= lo fuerzan), entre `<!-- menu -->` y `<!-- /menu -->`, más un script mínimo en `<head>` que aplica el tema guardado antes de pintar. `portadas.py`, `proyectos_i18n.py` y `sembrando.py` lo llaman solos; para las páginas hechas a mano (extensiones, kit, privacidad):

```sh
python -I herramientas/menu.py "$PWD"
```

Para añadir una sección al menú, edita `TEXTO` y `bloque()` en `menu.py` y vuelve a ejecutar todos los generadores. El tema claro son variables en `portada.css` (`[data-tema="claro"]`) y los frisos `assets/pintaderas/*-tinta.svg`. Se activa solo si el sistema pide más contraste y la persona no ha elegido nada.

Las fichas de las extensiones en Proyectos se copian de `extensiones.html` (y sus traducciones) al ejecutar `proyectos_i18n.py`: se editan allí.

## Fichas individuales de proyecto

`sembrando.py` escribe también `ficha-<proyecto>.html` (y `-en`, `-de`, `-fr`) por cada `<article class="ficha" id="…">` de la página de Proyectos: «Qué hemos hecho y por qué» sale de esa ficha (Problema · Idea · Concepto/Plan · Hecho) y «Cómo lo estamos mejorando», de las entradas de «Dónde sembramos» con el mismo `"ficha"` en `datos/sembrando-*.json`. En «Dónde sembramos», esas entradas llevan una «i» en un círculo que lleva a la ficha. Para dar ficha a un proyecto nuevo: ponle `id` a su artículo en `proyectos.html`, `"ficha": "<id>"` a su fuente o entradas, y añade las cuatro URL a `sitemap.xml`.
