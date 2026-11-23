# Investigación — Aportes parafiscales en Colombia (refresh 2026)

Fuente de verdad complementaria para `scripts/hechos.py`. Cada cifra con su norma y su frase
textual. Corte: 2026-10-26.

## 1. Qué son y cuánto suman

- Los aportes parafiscales en Colombia son **tres**: SENA, ICBF y Caja de Compensación Familiar.
- Tarifas (Ley 21 de 1982): **SENA 2 %**, **ICBF 3 %**, **Caja de Compensación Familiar 4 %**.
- **Total parafiscales: 9 %** de la nómina (suma de 2 % + 3 % + 4 %), 100 % a cargo del empleador.
  - Fuente: Ley 21 de 1982 · https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=3693
  - El total del 9 % es aritmética de las tres tarifas de la Ley 21 de 1982; no hay una tarifa
    parafiscal única distinta de las tres.

## 2. Exoneración (artículo 114-1 del Estatuto Tributario)

- Texto oficial (Secretaría del Senado, Estatuto Tributario):
  «Estarán exoneradas del pago de los aportes parafiscales a favor del Servicio Nacional del
  Aprendizaje (SENA), del Instituto Colombiano de Bienestar Familiar (ICBF) y las cotizaciones al
  Régimen Contributivo de Salud, las sociedades y personas jurídicas y asimiladas contribuyentes
  declarantes del impuesto sobre la renta y complementarios, correspondientes a los trabajadores
  que devenguen, individualmente considerados, menos de diez (10) salarios mínimos mensuales
  legales vigentes.»
  - Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr004.html
- **Personas naturales empleadoras**: «Así mismo las personas naturales empleadoras estarán
  exoneradas de la obligación de pago de los aportes parafiscales al SENA, al ICBF y al Sistema
  de Seguridad Social en Salud por los empleados que devenguen menos de diez (10) salarios
  mínimos mensuales legales vigentes.» Pero «Lo anterior no aplicará para personas naturales que
  empleen menos de dos trabajadores, los cuales seguirán obligados a efectuar los aportes».
  - Fuente: Oficio DIAN 7163 de 2019 ·
    https://normograma.dian.gov.co/dian/compilacion/docs/oficio_dian_7163_2019.htm
- La exoneración **NO cubre** pensión, ARL ni caja de compensación (4 %). Cubre SENA (2 %),
  ICBF (3 %) y la cotización a salud del empleador (8,5 %).
  - Fuente: data/regulatory-facts.md (nota §2.2).

## 3. Umbral en pesos (10 SMLMV 2026)

- Salario mínimo 2026: **$1.750.905** (Decreto 159 de 2026, transitorio). 10 SMLMV =
  **$17.509.050**.
  - Fuente: data/regulatory-facts.md §2.1 (Decreto 159 del 19 de febrero de 2026, transitorio;
    Decreto 1469 de 2025 suspendido y la suspensión revocada por auto del 9-jul-2026; sentencia
    de fondo pendiente).
  - Cálculo: 1.750.905 × 10 = 17.509.050.

## 4. Base de cálculo

- Base: el salario (pagos salariales: sueldo, horas extra, comisiones). El **auxilio de transporte
  no es salario** y no entra en la base (CST art. 128; Ley 15 de 1959).
  - Fuente: data/regulatory-facts.md §2.2 (nota).

## 5. Seguridad social (para diferenciar)

- Ley 100 de 1993: salud 8,5 % empleador + 4 % trabajador = 12,5 %; pensión 12 % + 4 % = 16 %.
- ARL: 0,522 % a 6,96 % según clase de riesgo (Decreto 1072 de 2015), 100 % empleador.
  - Fuente: data/regulatory-facts.md §2.2.

## 6. Sanciones UGPP (artículo 179 de la Ley 1607 de 2012)

- Omisión: **5 %** del valor dejado de liquidar por mes o fracción (máx **100 %**); **10 %** en
  liquidación oficial (máx **200 %**).
- Inexactitud: **35 %** de la diferencia si corrige tras requerimiento; **60 %** en liquidación
  oficial.
- No enviar información: **hasta 15.000 UVT**, liquidada por el número de meses o fracción de mes de
  incumplimiento, con reducciones si se entrega en los primeros cuatrimestres y sin reducción pasados
  12 meses (con UVT 2026: tope $785.610.000). La tabla mes a mes (30, 90, 240 … UVT) **no** se pudo
  contrastar en el texto compilado: no se publica.
- Fuente: http://www.secretariasenado.gov.co/senado/basedoc/ley_1607_2012_pr004.html y
  data/regulatory-facts.md §4-bis.1.

## 7. Pago

- Se paga por la **PILA** (Planilla Integrada de Liquidación de Aportes), junto con salud, pensión
  y ARL. Fuente: data/regulatory-facts.md §4 (Decreto 1625 de 2016).

## Datos que NO se publican

- No se publica una «tarifa patronal única» (suma de salud + pensión + ARL + parafiscales): la
  carga se desglosa por rubro. (regulatory-facts.md §2.2).
- No se presentan las tarifas de la reforma tributaria 2026 (P.L. 004 de 2026) como vigentes: es
  un proyecto en trámite.

## Refresh del 23-11-2026 — afirmaciones confirmadas con cita literal

Cada una comprobada contra la fuente primaria con `citas.py --verificar` (12/12 CITA_LITERAL).

- **Caja 4 %** — «1. El cuatro por ciento (4%) para proveer el pago del subsidio familiar.»
  https://normograma.sena.edu.co/compilacion/docs/ley_0021_1982.htm (Ley 21 de 1982)
- **Exoneración 114-1** — «estarán exonerados del pago de los aportes parafiscales a favor del Sena y
  el ICBF y al Sistema de Seguridad Social en Salud correspondientes a los trabajadores que devenguen,
  individualmente considerados, menos de diez (10) salarios mínimos mensuales legales vigentes.»
  https://estatuto.co/114-1
- **10 SMLMV o más sigue obligado** — «Los empleadores de trabajadores que devenguen diez (10)
  salarios mínimos legales mensuales vigentes o más, sean o no sujetos pasivos del Impuesto sobre la
  Renta y Complementarios seguirán obligados a realizar los aportes parafiscales» https://estatuto.co/114-1
- **Inexactitud 35 % / 60 %** — «deberá liquidar y pagar una sanción equivalente al 35% de la
  diferencia entre el valor a pagar y el inicialmente declarado.»
  http://www.secretariasenado.gov.co/senado/basedoc/ley_1607_2012_pr004.html
- **Caducidad 5 años** — «dentro de los cinco (5) años siguientes contados a partir de la fecha en que
  el aportante debió declarar» (par. 2 art. 178, Ley 1607 de 2012)
- **Sin sanción si declara antes del requerimiento** — «Si la declaración se presenta antes de que se
  profiera el requerimiento para declarar y/o corregir no habrá lugar a sanción.» (art. 179 num. 1)
- **Tope 15.000 UVT** — «se harán acreedores a una sanción hasta de 15.000 UVT, a favor del Tesoro
  Nacional, que se liquidará de acuerdo con el número de meses o fracción de mes de incumplimiento»
- **Interés moratorio** — «el interés moratorio se liquidará diariamente a la tasa de interés diario
  que sea equivalente a la tasa de usura vigente determinada por la Superintendencia Financiera de
  Colombia para las modalidades de crédito de consumo, menos dos (2) puntos.» https://estatuto.co/635
  (inciso del art. 279 de la Ley 1819 de 2016; en estatuto.co aparece después de las versiones de
  «Legislación Anterior» — no citar la primera coincidencia)
- **Contrato de aprendizaje** — «El contrato de aprendizaje es un contrato laboral especial y a
  término fijo, que se rige por las normas sustantivas del Código Sustantivo del Trabajo»
  http://secretariasenado.gov.co/senado/basedoc/ley_2466_2025.html (art. 81 CST, art. 21 Ley 2466/2025;
  el mismo artículo fija «no superior a tres (3) años»)
- **Salario integral 70/30** — «En ningún caso el salario integral podrá ser inferior al monto del
  diez (10) salarios mínimos legales mensuales, más el factor prestacional correspondiente a la
  empresa que no podrá ser inferior al treinta por ciento (30%) de dicha cuantía .»
  https://cancilleria.gov.co/normograma/compilacion/docs/ley_0050_1990.htm
