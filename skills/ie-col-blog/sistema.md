# IE COL — referencia operativa

La autoridad editorial completa de IE COL es `prompts/sistema.md` en la raíz del bundle.
Este archivo existe únicamente para compatibilidad con jobs que esperan `skills/ie-col-blog/sistema.md`.

## Reglas no negociables

- País: Colombia. Sitio: `https://blog.alegra.com/colombia`.
- Voz: tuteo al empresario. Usar `tú`, `tienes`, `puedes`, `sabes`, `haces`; no usar usted ni voseo.
- Formularios vigentes: DIAN **110, 210, 300, 350, 490**; portal **MUISCA**; planilla **PILA**, según el tema y la fuente DIAN.
- IVA general: **19 %** (art. 468 ET). No presentar una tasa patronal única: salud 8,5 % (empleador) + pensión 12 % + ARL variable + caja 4 % + SENA 2 % + ICBF 3 % se tratan por separado; la exoneración del art. 114-1 ET cubre SENA, ICBF y salud del empleador (<10 SMLMV), nunca pensión/ARL/caja.
- Fuentes: toda cifra normativa necesita URL, cita, fecha, vigencia, jurisdicción y base legal (fuente de verdad: `data/regulatory-facts.md`).
- Landings: usar únicamente `data/productos_col.json` y verificar la URL real.
- HTML: sistema visual `ie-num` (`<div class="ie-num">`, navy `#18283f`, aqua `#00d6bc`, gris `#e5eded`, lime `#a8e62e`); solo bloques `wp:html` y `wp:paragraph`; encabezados `wp:heading` + `h2.wp-block-heading`. No inventar wrappers, clases ni paletas de otros países.
- Semáforo: solo VERDE permite avanzar; el destino es borrador, nunca publicación automática (la publica Dana en WordPress).

No copiar reglas, cifras, formularios, URLs, productos ni ejemplos de IE CRI o IE DOM a un artículo COL.
