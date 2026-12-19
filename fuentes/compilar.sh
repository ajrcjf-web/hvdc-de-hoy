#!/bin/bash
# Compila los capítulos del libro. uso: ./compilar.sh [N ...]   (sin argumentos: todos)
cd "$(dirname "$0")"
pdf(){ (cd "$1" && google-chrome --headless --no-sandbox --disable-gpu --no-pdf-header-footer --print-to-pdf="$2" libro.html 2>/dev/null); }
lista=${@:-"1 2 3 4 5 6 7 8 9 10 11 12 g10"}
for n in $lista; do
  case $n in
    1) python3 build.py cap1 "Capítulo 1 · Así llegamos a los sistemas HVDC de hoy" "Así llegamos a los sistemas HVDC de hoy" mapas/map1.txt && pdf cap1 ../../docs/capitulo-1-asi-llegamos-a-los-sistemas-hvdc-de-hoy.pdf ;;
    2) python3 build.py cap2 "Capítulo 2 · Tecnologías y topologías actuales" "Tecnologías y topologías actuales" mapas/map2.txt && pdf cap2 ../../docs/capitulo-2-tecnologias-y-topologias-actuales.pdf ;;
    3) python3 build.py cap3 "Capítulo 3 · El VSC por dentro" "El VSC por dentro" mapas/map3.txt && pdf cap3 ../../docs/capitulo-3-el-vsc-por-dentro.pdf ;;
    4) python3 build.py cap4 "Capítulo 4 · Los equipos de la estación VSC" "Los equipos de la estación VSC" mapas/map4.txt && pdf cap4 ../../docs/capitulo-4-los-equipos-de-la-estacion-vsc.pdf ;;
    5) python3 build.py cap5 "Capítulo 5 · El sistema de control y protección" "El sistema de control y protección" mapas/map5.txt && pdf cap5 ../../docs/capitulo-5-el-sistema-de-control-y-proteccion.pdf ;;
    6) python3 build.py cap6 "Capítulo 6 · Funciones de control" "Funciones de control y modos de operación del VSC" mapas/map6.txt && pdf cap6 ../../docs/capitulo-6-funciones-de-control.pdf ;;
    7) python3 build.py cap7 "Capítulo 7 · Fallas y protecciones" "Fallas y protecciones en HVDC" mapas/map7.txt && pdf cap7 ../../docs/capitulo-7-fallas-y-protecciones.pdf ;;
    8) python3 build.py cap8 "Capítulo 8 · El proceso de commissioning" "El proceso de commissioning" mapas/map8.txt && pdf cap8 ../../docs/capitulo-8-proceso-de-commissioning.pdf ;;
    9) python3 build.py cap9 "Capítulo 9 · Pruebas de fábrica de equipos" "Pruebas de fábrica de equipos" mapas/map9.txt && pdf cap9 ../../docs/capitulo-9-pruebas-de-fabrica-de-equipos.pdf ;;
    10) python3 build.py cap10 "Capítulo 10 · Pruebas off-site: FPT y DPT" "Pruebas off-site: FPT y DPT" mapas/map10.txt && pdf cap10 ../../docs/capitulo-10-pruebas-off-site-fpt-dpt.pdf ;;
    11) python3 build.py cap11 "Capítulo 11 · Pruebas on-site" "Pruebas on-site" mapas/map11.txt && pdf cap11 ../../docs/capitulo-11-pruebas-on-site.pdf ;;
    12) python3 build.py cap12 "Capítulo 12 · Operación de prueba y pruebas de aceptación" "Operación de prueba y pruebas de aceptación" mapas/map12.txt && pdf cap12 ../../docs/capitulo-12-operacion-de-prueba-y-aceptacion.pdf ;;
    g10) python3 build.py guia10 "Capítulo 10 · Guía del banco FPT/DPT" "Guía del simulador · Banco FPT/DPT" mapas/mapg10.txt && pdf guia10 ../../docs/guia-simulador-fpt.pdf ;;
  esac
done
