# sew
## Validación: mapa dinámico (etapa.html)

El mapa dinámico de etapa.html se genera con Leaflet 1.9.4 (última versión estable). El marcado que Leaflet
inserta dentro del `div` del mapa (controles de zoom, atribución, capas de teselas e iconos de marcador) es
generado por el proveedor externo y puede producir errores y advertencias en el validador HTML del W3C y en las
herramientas de accesibilidad (por ejemplo, imágenes de teselas sin `alt` significativo o enlaces con `role`
no estándar). Al tratarse de un servicio externo, estos mensajes no se pueden corregir y se documentan aquí.
