# Fuentes del libro "HVDC de hoy"

Esta carpeta tiene todo lo necesario para regenerar los PDF de los capítulos que están en `docs/`.

## Contenido

- `capN/p1.html`, `p2.html`, `p3.html`: el texto de cada capítulo, en HTML. Las figuras aparecen como marcadores `{{fig:nombre}}`.
- `guia10/`: la guía del simulador del capítulo 10 (banco FPT/DPT).
- `figuras/`: las figuras en SVG comprimido (`.svg.gz`), una carpeta por capítulo.
- `mapas/mapN.txt`: para cada marcador `{{fig:nombre}}`, el archivo de la figura y su ancho en la página.
- `libro.css`: la plantilla de diagramación (A4, tipografías, recuadros, tablas, ecuaciones).
- `build.py`: arma `capN/libro.html` con el texto, la plantilla y las figuras.
- `compilar.sh`: arma el HTML y lo imprime a PDF con Chrome sin interfaz, directamente en `docs/`.
- `herramientas/`: scripts de mantenimiento:
  - `convert.py` y `structtree.py`: reconstruyen el HTML a partir de un PDF etiquetado;
  - `extract.py`: extrae las figuras de un PDF como SVG;
  - `patchfig.py`: corrige un renglón de texto dentro de una figura extraída;
  - `figs_med.py` y `helpers.py`: dibujan las figuras nuevas del capítulo 12;
  - `fixes.py`: las correcciones de la revisión cruzada de diciembre de 2026;
  - `cmp5.py`: compara el texto del HTML con el de un PDF.

## Uso

Desde esta carpeta:

```
./compilar.sh            # todos los capítulos y la guía
./compilar.sh 4 9        # solo los capítulos 4 y 9
```

Hace falta Python 3 y Google Chrome con las tipografías Liberation Serif, Liberation Sans y DejaVu Serif.

## Cómo editar

1. Cambiar el texto en `capN/p*.html`.
2. Para una figura nueva, guardar el SVG en `figuras/` y agregar una línea en `mapas/mapN.txt`.
3. Compilar el capítulo y revisar el PDF.
4. Hacer commit de las fuentes junto con el PDF, para que nunca queden desfasados.
