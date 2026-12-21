# sew
## Validación: mapa dinámico (etapa.html)

El mapa dinámico de etapa.html se hace con Leaflet 1.9.4 (última versión estable). Leaflet mete su propio html
dentro del `div` del mapa (controles de zoom, atribución, capas de teselas e iconos del marcador). Ese html no
es mío y no se puede cambiar desde el proyecto.

El html generado de etapa.html con el mapa cargado pasa el validador del W3C con 0 errores y 0 advertencias,
pero las herramientas de accesibilidad (Lighthouse y WAVE) pueden marcar avisos en el html de Leaflet, por ejemplo:

- Imágenes de las teselas de OpenStreetMap con `alt=""`.
- Botones de zoom (`+` y `-`) hechos con enlaces `<a role="button">`.
- Icono del marcador y su sombra sin `alt` descriptivo.

Al depender de una aplicación externa estos avisos no se pueden corregir.
