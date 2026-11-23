# Estación 1 — Radar y criterios de priorización

## Fuentes

Lee `data/fuentes.yaml`. Los pesos van 1-10: a mayor peso, más autoridad normativa.

- **oficiales** (peso 8-10): fuente de verdad. Un dato de estas fuentes se puede citar.
- **interpretativas** (peso 7): `siemprealdia.co/colombia` — se usa para **verificación cruzada**
  y detección de cambios, pero el dato final se ancla en la fuente oficial.
- **medios** (peso 4-6): señal de actualidad y de intención de búsqueda. **Nunca** fuente de un
  dato normativo.

## Proceso

1. Recorrer cada fuente. RSS si existe; si no, scraping del HTML.
2. Filtrar novedades de las últimas **48 h** (corrida del lunes) o **72 h** (corrida del jueves),
   para cubrir el fin de semana.
3. Registrar cada novedad con: `{fuente, titulo, url, fecha, contenido_corto, peso, es_normativa}`.
4. Descartar ruido: notas de opinión, notas de otro país, contenido no tributario/laboral/contable.
5. Salida: `data/radar_latest.json`.

## Señales que suben la prioridad

- Proyecto de ley o decreto con **fecha de entrada en vigencia**.
- Resolución de la DIAN que cambia un formulario, una tarifa o un plazo.
- Cambio de aportes (salud/pensión/parafiscales), salario mínimo, o plazos del Ministerio del Trabajo.
- Prórrogas: suelen generar tráfico alto y son urgente-contextual.

## Cuándo NO generar una tarea

- La novedad ya está cubierta por un artículo publicado hace menos de 30 días y sin cambios
  normativos → registrar y no duplicar.
- El tema cae fuera de Colombia o de las verticales de Alegra Colombia.
- **Actos administrativos de personal**: un decreto o resolución que nombra, encarga, acepta una
  renuncia, declara una insubsistencia, condecora, asciende o traslada a un funcionario **no cambia
  ninguna obligación del empresario**. Va con `conservada: false` y `motivo_descarte` escrito
  («acto de personal»), nunca como novedad con peso.
- **Adiciones y modificaciones presupuestales** que no tocan tributos, aportes ni plazos: mismo
  tratamiento, `conservada: false`. Que un decreto mueva partidas del presupuesto nacional no es
  noticia editorial para una pyme.
- El listado mensual del DAPRE trae decenas de decretos y **la mayoría son de este tipo**: se
  clasifican por el objeto, no por el número ni por el peso de la fuente. Publicarlos como
  novedades de peso 9 llena la Cola 1 de actos de personal y el productor abre el turno con la
  renuncia de un funcionario (pasó el 23-11-2026: 11 de los 14 títulos utilizables del plan).
