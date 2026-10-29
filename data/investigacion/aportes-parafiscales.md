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
- No enviar información: **5 UVT por día** de retraso, tope **15.000 UVT** (con UVT 2026 $52.374:
  $261.870/día · tope $785.610.000).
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
