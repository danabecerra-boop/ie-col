# Estándar HTML y UX `ie-num`

## Principio

El HTML debe resolver una necesidad de comprensión o decisión. No agregues color, tarjetas o iconos solo para decorar.

## Reglas obligatorias

- Envuelve los componentes en un único `<div class="ie-num">`.
- Incluye una sola hoja `<style>` acotada al namespace `.ie-num`.
- Usa paleta de marca: azul marino, teal/turquesa, verde lima, blancos y neutros; reserva amarillo y rojo para advertencias.
- Mantén párrafos normales fuera de los componentes cuando mejore la edición en Gutenberg.
- Coloca una entradilla antes de cada bloque visual asociado a un H2.
- Envuelve tablas en `.table-wrap` con desplazamiento horizontal.
- Colapsa grids a una columna en pantallas de máximo 780 px.
- Usa contraste, foco visible, anchors descriptivos y HTML semántico.

## Componentes disponibles

- `.box`, `.head`, `.body` para bloques explicativos.
- `.grid-2`, `.grid-3`, `.grid-4` y `.card` para comparaciones reales.
- `.alert`, `.warning`, `.danger` para riesgos con significado.
- `.step`, `.num` para procedimientos.
- `.flow`, `.flow-card`, `.arrow` para secuencias o decisiones.
- `.check` para listas de control.
- `.table-wrap` para tablas.
- `.cta` para una acción contextual.
- `.related` para contenidos relacionados verificados.

Usa solo los componentes necesarios para la intención. No combines todas las variantes por defecto.

## QA

- Un único namespace y un único bloque de estilos.
- Sin `<br>` insertados dentro de `<style>`.
- Sin enlaces en headings.
- Tablas legibles en móvil y grids colapsados.
- Sin URLs inventadas ni placeholders en la versión final.
- CTA verificable, útil y no exagerado.
- Bloque `.related` al final cuando existan enlaces reales pertinentes.

