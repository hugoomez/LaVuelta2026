# sew
## Validación: mapa dinámico (etapa.html)

El mapa dinámico de etapa.html se hace con Leaflet 1.9.4 (última versión estable). Leaflet mete su propio html
dentro del `div` del mapa (controles de zoom, atribución, capas de teselas e iconos del marcador) y eso da
mensajes en el validador del W3C y en las herramientas de accesibilidad que no se pueden arreglar desde el
proyecto porque ese html no es mío:

- Imágenes de las teselas de OpenStreetMap con `alt=""` y atributos propios de Leaflet.
- Botones de zoom (`+` y `-`) hechos con enlaces `<a role="button">`.
- Icono del marcador y su sombra sin `alt` descriptivo.
- `style` en línea en casi todos los elementos que genera Leaflet (posiciones y transformaciones).
- Atributos `aria-*` y `role` que pone Leaflet en el contenedor del mapa.

Estos mensajes solo aparecen al validar el html generado después de cargar el mapa, no en el html estático
de etapa.html.
