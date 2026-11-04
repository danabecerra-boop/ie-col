# Pago de seguridad social 2026 — investigación y cifras publicables

Tarea: `col-perf-pago-de-seguridad-social-2026` (ACTUALIZAR post 231180,
`/colombia/pago-de-seguridad-social-2026/`).
Investigado el 2026-11-03. Cada cifra va con su fuente y su frase textual. Lo que no se pudo
verificar está al final, en «datos que NO se publican».

---

## 1. Calendario de pago: día hábil según los dos últimos dígitos del NIT

**Norma:** artículo 3.2.2.1 del Decreto 780 de 2016, sustituido por el **Decreto 1990 de 2016**
(6 de diciembre de 2016, Diario Oficial 50.079).

Cita textual (Decreto 1990 de 2016, art. 3.2.2.1):
> «Artículo 3.2.2.1 . Plazos para la autoliquidación y el pago de los aportes al Sistema de
> Seguridad Social Integral y Aportes Parafiscales. Todos los aportantes a los Sistemas de Salud,
> Pensiones y Riesgos Laborales del Sistema de Seguridad Social Integral, así como aquellos a favor
> del Servicio Nacional del Aprendizaje (SENA), del Instituto Colombiano de Bienestar Familiar (ICBF)
> y de las Cajas de Compensación Familiar, efectuarán sus aportes utilizando la Planilla Integrada de
> Liquidación de Aportes (PILA), bien sea en su modalidad electrónica o asistida, a más tardar en las
> fechas que se indican a continuación:»

Tabla oficial (misma fuente): día hábil de vencimiento y rango de los dos últimos dígitos.

| Día hábil | Últimos 2 dígitos del NIT o documento | Día hábil | Últimos 2 dígitos |
|---|---|---|---|
| 2.º | 00 al 07 | 10.º | 57 al 63 |
| 3.º | 08 al 14 | 11.º | 64 al 69 |
| 4.º | 15 al 21 | 12.º | 70 al 75 |
| 5.º | 22 al 28 | 13.º | 76 al 81 |
| 6.º | 29 al 35 | 14.º | 82 al 87 |
| 7.º | 36 al 42 | 15.º | 88 al 93 |
| 8.º | 43 al 49 | 16.º | 94 al 99 |
| 9.º | 50 al 56 | | |

URL: https://normativa.colpensiones.gov.co/colpens/docs/decreto_1990_2016.htm

- El plazo se cuenta en **días hábiles** del mes en que se paga la planilla (la cotización de un mes
  se paga dentro del mes siguiente: la planilla de octubre se paga en noviembre).
- La tabla no fija fechas de calendario: fija el **ordinal del día hábil**. Un festivo corre la fecha.
- La planilla es **PILA** (Planilla Integrada de Liquidación de Aportes), electrónica o asistida.

## 2. Reglas de aproximación de la planilla

Cita textual (Decreto 1990 de 2016, art. 1.º, que modifica el art. 3.2.1.5 del Decreto 780 de 2016):
> «2. El valor de los aportes liquidados por cada cotizante y el valor de los intereses, deberá
> aproximarse al múltiplo de 100 superior más cercano”.»

- El **IBC** de cada cotizante se aproxima **al peso superior más cercano**.
- Los **aportes y los intereses** se aproximan **al múltiplo de 100 superior**.
- Mezclar las dos reglas es la causa más común de rechazo de la planilla.
- URL: https://normativa.colpensiones.gov.co/colpens/docs/decreto_1990_2016.htm

## 3. Porcentajes de aporte (empleador / trabajador)

Fuente interna: `data/regulatory-facts.md` §2.2 (Sistema de Seguridad Social y parafiscales).

| Concepto | Empleador | Trabajador | Total | Norma |
|---|---|---|---|---|
| Salud | 8,5 % | 4 % | 12,5 % | Ley 100 de 1993, artículo 204 (modificado por el artículo 10 de la Ley 1122 de 2007) |
| Pensión | 12 % | 4 % | 16 % | Ley 100 de 1993, artículos 18 y 20 |
| ARL | 0,522 % a 6,96 % | 0 % | 0,522 %–6,96 % | Decreto 1072 de 2015 (tabla del Decreto 1607 de 2002) |
| Caja de compensación | 4 % | 0 % | 4 % | Ley 21 de 1982 |
| SENA | 2 % | 0 % | 2 % | Ley 21 de 1982 |
| ICBF | 3 % | 0 % | 3 % | Ley 21 de 1982 |

ARL por clase de riesgo (Decreto 1072 de 2015): I 0,522 % · II 1,044 % · III 2,436 % ·
IV 4,350 % · V 6,960 %.

**Exoneración (art. 114-1 del Estatuto Tributario, mod. art. 4 de la Ley 2010 de 2019):** SENA,
ICBF y la cotización a salud del empleador están exonerados para sociedades y personas jurídicas
contribuyentes de renta, por trabajadores que devenguen **menos de 10 SMLMV**. No cubre pensión,
ARL ni caja. **Nunca se publica una tarifa patronal única.**

## 4. Base de cotización

- **Empleados:** el IBC es el salario devengado, con los topes de ley (mínimo 1 SMLMV, máximo 25
  SMLMV).
- **Auxilio de transporte:** no es salario y no entra en la base de cotización (CST art. 128 y
  Ley 15 de 1959), pero sí cuenta para cesantías y prima. Valor 2026: **$249.095** (Decreto 1470
  del 29 de diciembre de 2025).
- **Independientes por prestación de servicios personales:** IBC **mínimo 40 %** del valor
  mensualizado de cada contrato, **sin IVA**, y entre 1 y 25 SMLMV.

Cita textual (Decreto 1273 de 2018, que sustituye el art. 3.2.7.1 del Decreto 780 de 2016):
> «Artículo. 3.2.7.1 . Ingreso Base de Cotización (IBC), del trabajador independiente con contrato de
> prestación de servicios personales. […] El Ingreso Base de Cotización (IBC), al Sistema de
> Seguridad Social Integral del trabajador independiente con contrato de prestación de servicios
> personales relacionados con las funciones de la entidad contratante corresponde mínimo al cuarenta
> por ciento (40%) del valor mensualizado de cada contrato, sin incluir el valor total del Impuesto al
> Valor Agregado (IVA), cuando a ello haya lugar. En ningún caso el IBC podrá ser inferior al salario
> mínimo mensual legal vigente ni superior a 25 veces el salario mínimo mensual legal vigente.»

URL: https://normativa.colpensiones.gov.co/compilacion/docs/decreto_1273_2018.htm

- Ejemplo publicado: contrato mensualizado de $5.000.000 sin IVA → IBC = $2.000.000.

## 5. Presunción de costos para independientes (vigente en 2026)

Cita textual (UGPP, Esquema de presunción de costos):
> «El Esquema de Presunción de Costos es un instrumento que permite deducir de los ingresos totales un
> porcentaje fijo asociado con la actividad económica que desarrolla el trabajador independiente, para
> calcular los ingresos netos sobre los cuales debe realizar sus aportes al Sistema de Seguridad Social
> Integral, facilitando el cálculo de los costos en que incurren los trabajadores en el desarrollo de
> su actividad económica sin necesidad de presentar soportes o documentos.»

URL: https://www.ugpp.gov.co/parafiscales/esquema-presuncion-de-costos/

Cita textual (Decreto 379 de 2026, art. 2.º):
> «ARTÍCULO 2o. VIGENCIA Y DEROGATORIAS. El presente decreto rige a partir de su publicación en el
> Diario Oficial , modifica el artículo 3.2.7.5 del Título 7 de la Parte 2 del Libro 3 del Decreto
> número 780 de 2016, Único Reglamentario del Sector Salud y Protección Social, y deroga su anexo
> técnico.»

URL: https://normativa.colpensiones.gov.co/compilacion/docs/decreto_0379_2026.htm

- Aplica a **independientes por cuenta propia** y a contratos **distintos** de prestación de
  servicios personales (los que implican subcontratación o compra de insumos).
- No aplica al independiente por prestación de servicios personales, que cotiza sobre el 40 %.
- El porcentaje depende de la actividad económica: no se publica una tabla sin leer el anexo.

## 6. Fondo de Solidaridad Pensional

`data/regulatory-facts.md` §2.2.2 (art. 27 de la Ley 100 de 1993, modificado por la Ley 797 de 2003):
- IBC **≥ 4 SMLMV**: aporte adicional de **1 %**.
- IBC **≥ 16 SMLMV**: escalonado — 0,2 % (16–17), 0,4 % (17–18), 0,6 % (18–19), 0,8 % (19–20),
  1 % (más de 20 SMLMV).
- Total sobre el IBC en los tramos altos (1 % base + incremento): **1 %**, **1,2 %**, **1,4 %**,
  **1,6 %**, **1,8 %** y **2 %**.
- Aporte adicional sobre el 1 % base: 0,2 %, 0,4 %, 0,6 %, 0,8 % y 1 %.

## 7. Sanciones e intereses por pagar tarde o mal

`data/regulatory-facts.md` §4-bis.1 (Ley 1607 de 2012, art. 179):

| Conducta | Sanción |
|---|---|
| Omisión (no declaró ni pagó) | **5 %** del valor dejado de liquidar por mes o fracción, **máximo 100 %**; **10 %** en liquidación oficial, máximo 200 % |
| Inexactitud (declaró por debajo) | **35 %** de la diferencia si corrige tras requerimiento; **60 %** en liquidación oficial |
| No enviar información pedida por la UGPP | **5 UVT por día** de retraso, tope 15.000 UVT ($261.870/día con UVT 2026 = $52.374) |

- A la sanción se suman **intereses** que la propia planilla liquida: el Decreto 1990 de 2016 habla
  del «valor de los intereses» dentro de los valores que se aproximan al múltiplo de 100 superior.
- **No se publica una tasa de interés** porque no se verificó en acto oficial para esta corrida.

## 8. Reforma pensional (Ley 2381 de 2024): no está operando

Cita textual (Corte Constitucional, Sentencia C-264 de 2026, 25 de agosto de 2026):
> «las disposiciones declaradas exequibles en el resolutivo primero entrarán en vigencia a partir del
> 1º de abril de 2027»

URL: https://www.corteconstitucional.gov.co/Relatoria/2026/C-264-26.htm

- La Corte avaló la mayor parte de la Ley 2381 de 2024 y **devolvió** algunos artículos a la Cámara
  de Representantes para subsanar el trámite.
- La entrada en operación del sistema de pilares quedó fijada para el **1 de abril de 2027**.
- Hasta esa fecha, la mecánica que se aplica es la vigente: PILA, IBC y plazos por NIT.
- No se afirma nada sobre el estado del trámite de subsanación posterior: no se verificó en acto
  oficial.

## 9. Anclas laborales 2026

- **SMLMV 2026 = $1.750.905** (Decreto 159 del 19 de febrero de 2026, **transitorio**; el Decreto
  1469 de 2025 fue suspendido y la suspensión se revocó con el auto de súplica del 9 de julio de
  2026; la sentencia de fondo sigue pendiente).
- **Auxilio de transporte 2026 = $249.095** (Decreto 1470 de 2025).
- **UVT 2026 = $52.374** (Resolución DIAN 000238 de 2025).

## 10. Datos que NO se publican

- **Tasa de interés moratorio de los aportes.** No se verificó el acto vigente en esta corrida. Se
  publica que hay intereses y cómo se aproximan, sin tasa.
- **Indemnización de un día de salario por día de retraso por no pagar aportes.** La regla de un día
  por día es de cesantías (Ley 50 de 1990, art. 99), no de aportes. Se retira del artículo.
- **«UGPP cobra 5 % mensual de intereses».** El 5 % mensual es la **sanción por omisión** (Ley 1607
  de 2012, art. 179), no un interés. Se corrige.
- **Fecha exacta de publicación del Decreto 379 de 2026** (circula el 9 de mayo de 2026, no
  confirmado en el Diario Oficial). Se escribe «vigente desde su publicación».
- **Estado del trámite de subsanación en el Congreso** y **solicitudes de aplazamiento de la
  vigencia**: sin acto oficial verificado.
- **Umbral de 2,3 SMLMV para el pilar contributivo**: no se localizó en el texto de la sentencia
  C-264 de 2026 que se consultó. Se omite.
