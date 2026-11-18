# Investigación — Recargo dominical y festivo (refresh del post 232696)

Fecha: 2026-11-18 · Tarea `col-perf-recargo-dominical-y-festivo-cuanto-cuesta-el-festivo` · Acción: ACTUALIZAR
URL viva: https://blog.alegra.com/colombia/recargo-dominical-y-festivo-cuanto-cuesta-el-festivo

## 0. Qué pedía la evidencia (GSC, 28 días al 2026-11-16)

9.519 impresiones, posición media 6,6, CTR 0,25 % frente a 0,48 % del tramo: 22 clics/mes recuperables.
Las consultas que traen la masa son **de valor en pesos de un festivo**, no del concepto de recargo:

- «cuanto vale un festivo en colombia 2026» — 2.640 impr., 3 clics, pos. 7,9
- «cuanto vale un dia festivo en colombia 2026» — 1.555 impr., 2 clics, pos. 6,5
- «cuanto cuesta un festivo laborado en colombia 2026» — 1.021 impr., 1 clic, pos. 7,4
- «cuanto vale un festivo en colombia 2026 salario minimo» — 420 impr., pos. 8,5
- «valor dia festivo en colombia 2026» — 401 impr., pos. 6,9
- «cuanto vale el festivo en colombia 2026» — 275 impr., pos. 7,7

Conclusión: el vivo está anclado en el «nuevo festivo del 13 de julio» (fecha ya pasada) y su única cifra
sale de un divisor viejo (÷220 con jornada de 44 h). No responde la pregunta que trae la masa: **cuánto
vale hoy un festivo trabajado, en pesos y por nivel de salario**. Eso es lo que se agrega.

Contexto de clúster: el post 232705 (horas extras y recargos) ya tiene la tabla de valores **por hora y
por tipo de hora**. Este artículo no la repite: da el valor **de la jornada festiva completa** y el
calendario. El H1 se validó con `canibalizacion.py`: 39,4 pts (umbral 45 → ACTUALIZAR).

## 1. Cifras verificadas

| # | Cifra / hecho | Valor | Norma | Fuente (URL) |
|---|---|---|---|---|
| 1 | Recargo por trabajo en día de descanso obligatorio | **100 %** sobre el salario ordinario, en proporción a las horas laboradas | artículo 179 (num. 1) del CST | http://secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr006.html |
| 2 | Implementación gradual | **90 % desde el 1 de julio de 2026**; 100 % desde el 1 de julio de 2027 | artículo 179, parágrafo transitorio, modificado por el artículo 14 de la Ley 2466 de 2025 | pr006 |
| 3 | Trabajo excepcional en descanso obligatorio | descanso compensatorio remunerado **o** retribución en dinero, **a elección del trabajador** | artículo 180 del CST (modificado por el art. 30 de la Ley 50 de 1990) | pr006 |
| 4 | Trabajo habitual en descanso obligatorio | descanso compensatorio remunerado, **sin perjuicio** de la retribución en dinero | artículo 181 del CST (modificado por el art. 31 de la Ley 50 de 1990) | pr006 |
| 5 | Festivo nacional del 9 de julio (Chiquinquirá) | 9 de julio de cada año, festivo de obligatorio cumplimiento; se aplica la Ley 51 de 1983 para fijar el día de descanso | artículo 6 de la Ley 2578 de 2026 (1 de junio de 2026) | https://www.alcaldiabogota.gov.co/sisjur/normas/Norma1.jsp?i=193309 |
| 6 | Traslado del festivo en 2026 | **lunes 13 de julio de 2026** | Ley 51 de 1983 aplicada al art. 6 de la Ley 2578 de 2026 | https://www.mininterior.gov.co/noticias/gobierno-sanciona-ley-que-convierte-el-9-de-julio-en-nuevo-festivo-nacional/ |
| 7 | Traslado del festivo en 2027 | 9 de julio de 2027 cae **viernes** → **lunes 12 de julio de 2027** | Ley 51 de 1983 | cálculo de calendario sobre el art. 6 de la Ley 2578 |
| 8 | Jornada máxima | 8 h al día y **42 h a la semana** | artículo 161 del CST, modificado por el artículo 11 de la Ley 2466 de 2025 | http://secretariasenado.gov.co/senado/basedoc/codigo_sustantivo_trabajo_pr005.html |
| 9 | Divisor del mes, jornada de 42 h | **210 horas** (42 ÷ 6 × 30) | Circular Externa 101 de 2025 del Ministerio del Trabajo | https://cancilleria.gov.co/normograma/compilacion/docs/circular_mintra_0101_2025.htm |
| 10 | SMLMV 2026 | **$1.750.905**, transitorio | Decreto 159 del 19 de febrero de 2026 | regulatory-facts §2.1 |
| 11 | Auxilio de transporte 2026 | **$249.095**; no es salario y no entra en la base de cotización | Decreto 1470 del 29 de diciembre de 2025 | regulatory-facts §2.1 |
| 12 | Recargo nocturno | **35 %**; el período nocturno va de 7:00 p. m. a 6:00 a. m. | artículos 160 y 168 (num. 1) del CST | pr005 |
| 13 | Recargos del art. 168 | **no se acumulan entre sí** | artículo 168 (num. 4) del CST | pr005 |

### Citas literales (copiadas de `citas.py --fuente`)

- artículo 179 num. 1 CST: «El trabajo en día de descanso obligatorio, o días de fiesta se remunera con un recargo del ciento por ciento (100%) sobre el salario ordinario en proporción a las horas laboradas, sin perjuicio del salario ordinario a que tenga derecho el trabajador por haber laborado la semana completa.»
- artículo 179, parágrafo transitorio: «A partir del primero de julio de 2026, se incrementará el recargo por laborar en día de descanso obligatorio a 90%.»
- artículo 180 CST: «El trabajador que labore excepcionalmente el día de descanso obligatorio tiene derecho a un descanso compensatorio remunerado, o a una retribución en dinero, a su elección, en la forma prevista en el artículo anterior.»
- artículo 181 CST: «El trabajador que labore habitualmente en día de descanso obligatorio tiene derecho a un descanso compensatorio remunerado, sin perjuicio de la retribución en dinero prevista en el artículo 180 del Código Sustantivo del Trabajo.»
- artículo 168 num. 1 CST: «El trabajo nocturno por el solo hecho de ser nocturno se remunera con un recargo del treinta y cinco por ciento (35%) sobre el valor del trabajo diurno»
- artículo 168 num. 4 CST: «Cada uno de los recargos antedichos se produce de manera exclusiva, es decir, sin acumularlo con algúno otro.»
- Ley 2578 de 2026, artículo 6: «Declárase el Día de Nuestra Señora del Rosario de Chiquinquirá, que se conmemora el 9 de julio de cada año, como día festivo de carácter nacional, de obligatorio cumplimiento en todo el territorio de la República de Colombia.»
- Ley 2578 de 2026, artículo 6 (cierre): «Se aplicarán las disposiciones de la ley 51 de 1983 para efectos de determinar el día en el cual se disfrute del descanso remunerado en el calendario.»

## 2. Valores en pesos (aritmética sobre SMLMV ÷ 210, jornada de 8 horas)

| Concepto | Cálculo | Valor |
|---|---|---|
| Hora ordinaria | 1.750.905 ÷ 210 | $8.337,64 → **$8.338** |
| Jornada ordinaria de 8 horas | × 8 | $66.700,95 → **$66.701** |
| Recargo del 90 % de una jornada | × 0,90 | $60.030,86 → **$60.031** |
| Total de la jornada festiva trabajada | × 1,90 | $126.731,81 → **$126.732** |

Tabla por nivel de salario (jornada de 8 horas, divisor 210):

| Salario mensual | Jornada ordinaria (8 h) | Recargo del 90 % | Total por el festivo trabajado |
|---|---|---|---|
| $1.750.905 | $66.701 | $60.031 | **$126.732** |
| $2.000.000 | $76.190 | $68.571 | **$144.762** |
| $2.500.000 | $95.238 | $85.714 | **$180.952** |
| $3.500.000 | $133.333 | $120.000 | **$253.333** |
| $5.000.000 | $190.476 | $171.429 | **$361.905** |

Cifras generadas con `tmp/build/festivos_calc.py`, no a mano.

## 3. Calendario: los festivos que quedan en 2026

Verificado por aritmética de calendario sobre las fechas fijas del calendario nacional y la Ley 51 de
1983 para los trasladables. 2026 tiene **19 festivos** contando el nuevo del 9 de julio (trasladado al
13 de julio). Después del 18 de noviembre quedan **dos**:

| Fecha | Festivo | Día de la semana |
|---|---|---|
| 8 de diciembre | Inmaculada Concepción | martes |
| 25 de diciembre | Navidad | viernes |

## 4. Correcciones al artículo vivo

1. **El divisor está viejo.** El vivo calcula la hora con «SMMLV ÷ 220, jornada de 44 h vigente en
   julio» y dice que la jornada baja a 42 h «desde el 15 de julio de 2026». Con la jornada de 42 horas
   el divisor es **210** y la hora ordinaria con el salario mínimo es **$8.338**, no $7.959. Todo el
   ejemplo del vivo queda corto.
2. **El gancho es una fecha pasada.** El artículo entero gira sobre el 13 de julio de 2026. Hoy es
   18 de noviembre: la masa de consultas pide el valor del festivo en general y, en diciembre, el del
   8 y el 25. El nuevo festivo se conserva como dato de calendario (y para 2027), no como noticia.
3. **La regla del compensatorio estaba incompleta.** El vivo decía «ocasional: pagas recargo, no
   compensatorio, puede elegir dinero». Lo que dicen los artículos 180 y 181 del CST es otra cosa: el
   trabajo **excepcional** da derecho a descanso compensatorio **o** dinero, a elección del trabajador;
   el **habitual** da descanso compensatorio **sin perjuicio** de la retribución en dinero. Es decir,
   el habitual recibe las dos cosas.
4. **Faltaba la respuesta directa al inicio.** El vivo abre con una alerta sobre el 13 de julio y no
   da el valor de un festivo hasta la mitad, dentro de un ejemplo con una cafetería inventada.
5. **Sin sistema visual `ie-num`**: el vivo usa estilos en línea sueltos, sin el wrapper de la línea
   IE COL.

## 5. Datos que NO se publican

- **Un «costo total del festivo» que sume prestaciones y aportes.** El recargo es salario y arrastra
  prima, cesantías y aportes, pero una cifra única de carga total sería inventada: se dice que arrastra
  y se remite al cálculo por concepto (regla de la skill: nunca una tarifa patronal única).
- **Un calendario completo de 2027.** Solo se publica el dato verificable: el festivo del 9 de julio
  se traslada al lunes 12 de julio de 2027 por la Ley 51 de 1983. El resto de 2027 no se tabula.
- **«El 13 de julio fue el festivo número 19»** como afirmación de conteo oficial: no hay acto
  administrativo consultado que numere los festivos. Se escribe que 2026 tiene 19 días festivos, que
  es lo que resulta del calendario y de la Ley 2578.
- **Sanciones o multas específicas del Ministerio del Trabajo por pagar mal el festivo.** No se cita
  una cifra ni un artículo sancionatorio: se habla de subpago reclamable y de reliquidación.

## 6. Afirmaciones confirmadas en la capa semántica (18-11-2026)

20/20 CONFIRMADO, todas con cita literal (`citas.py --verificar`). Añadidas al corpus:

| Afirmación | Norma | Fuente |
|---|---|---|
| El recargo por festivo es salario: el artículo 127 incluye el «valor del trabajo en días de descanso obligatorio» | artículo 127 del CST | pr004 |
| Los días de fiesta del calendario están enumerados y el 8 y el 25 de diciembre son de fecha fija | artículo 177 del CST | pr006 |
| El trabajo excepcional da descanso **o** dinero a elección; el habitual, descanso **sin perjuicio** del dinero | artículos 180 y 181 del CST | pr006 |
| El festivo del 9 de julio es permanente y su día se fija por la Ley 51 de 1983 | artículo 6 de la Ley 2578 de 2026 | secretariasenado `ley_2578_2026.html` |

Nota de fuente: `alcaldiabogota.gov.co` y `mininterior.gov.co` **no abren desde el VPS** (URLError /
RemoteDisconnected), y `sidn.ramajudicial.gov.co` responde 403. La Ley 2578 se citó por
`secretariasenado.gov.co/senado/basedoc/ley_2578_2026.html`, que sí abre y trae el artículo 6 completo.
La Ley 51 de 1983 **no** está en secretariasenado con ese nombre de archivo (404) ni en el normograma de
Cancillería: se retiró del bloque de fuentes y la regla de traslado se cita por remisión del propio
artículo 6 de la Ley 2578.
