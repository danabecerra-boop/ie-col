# INC o IVA en restaurantes 2026 — investigación y cifras verificadas

Refresh de `/colombia/inc-o-iva-en-restaurantes-colombia` (post 233173). Tarea
`col-perf-inc-o-iva-en-restaurantes-colombia` · Cola 0 performance · 7.850 impresiones,
posición 5,5, CTR 0,29 % frente a 0,48 % del tramo; 14 clics/mes recuperables; última
edición 06-08-2026.

Consultas que traen la masa (GSC 21-10 → 17-11-2026), todas con 0 clics: «cuanto es el iva
del cafe en colombia» (19 impr, pos 9,3), «cuanto es el iva en restaurantes» (9, pos 5,4),
«cuánto es el iva en un restaurante» (8, pos 9,0), «cuanto es el iva de los restaurantes»,
«cual es el iva de un restaurante», «cuanto es el iva de la comida», «catering iva»,
«cafe iva», «cuenta puc impuesto al consumo restaurantes», «actividad economica restaurante».

Lectura: la masa pregunta **cuánto se cobra** (tarifa y valor en pesos), no «qué es». El
vivo respondía «qué es» y daba un solo ejemplo de cálculo sin tabla de precios. El refresh
abre con la cifra, agrega la tabla de precio → base → INC y responde el caso del café.

---

## 1. Hecho generador y tarifa del 8 %

> «El servicio de expendio de comidas y bebidas preparadas en restaurantes, cafeterías, autoservicios, heladerías, fruterías, pastelerías y panaderías para consumo en el lugar, para ser llevadas por el comprador o entregadas a domicilio, los servicios de alimentación bajo contrato, incluyendo el servicio de catering, y el servicio de expendio de comidas y bebidas alcohólicas para consumo dentro de bares, tabernas y discotecas, según lo dispuesto en los artículos 426, 512-8, 512-9, 512-10, 512-11, 512-12 y 512-13 de este Estatuto. Este impuesto no es aplicable a las actividades de expendio de bebidas y comidas bajo franquicias.»
> — artículo 512-1, numeral 3, del Estatuto Tributario · https://estatuto.co/512-1

Tarifa del 8 %: artículo 512-1 numeral 3 y artículo 512-9 del Estatuto Tributario (fila
vigente en `data/regulatory-facts.md`, verificada el 18-11-2026).

> «El impuesto nacional al consumo no genera impuestos descontables en el impuesto sobre las ventas (IVA).»
> — artículo 512-1 del Estatuto Tributario · https://estatuto.co/512-1

> «El impuesto nacional al consumo de que trata el presente artículo constituye para el comprador un costo deducible del impuesto sobre la renta como mayor valor del bien o servicio adquirido.»
> — artículo 512-1 del Estatuto Tributario · https://estatuto.co/512-1

## 2. Base gravable

> «La base gravable en el servicio prestado por los restaurantes está conformada por el precio total de consumo, incluidas las bebidas acompañantes de todo tipo y demás valores adicionales. En ningún caso la propina, por ser voluntaria, hará parte de la base del impuesto nacional al consumo.»
> — artículo 512-9 del Estatuto Tributario · https://estatuto.co/512-9

Cálculo propio (aritmética sobre la tarifa del 8 %, precio con impuesto incluido):

| Precio de la carta | Base gravable (÷ 1,08) | INC incluido |
|---|---|---|
| $10.000 | $9.259 | $741 |
| $15.000 | $13.889 | $1.111 |
| $20.000 | $18.519 | $1.481 |
| $28.000 | $25.926 | $2.074 |
| $35.000 | $32.407 | $2.593 |
| $50.000 | $46.296 | $3.704 |
| $100.000 | $92.593 | $7.407 |

Con IVA del 19 % (franquicia), para comparar: $28.000 ÷ 1,19 = $23.529 de base y $4.471 de IVA.

## 3. Quién NO es responsable (régimen simplificado de restaurantes y bares)

> «Al régimen simplificado del impuesto nacional al consumo de restaurantes y bares a que hace referencia el numeral 3 del artículo 512-1 de este Estatuto, pertenecen las personas naturales que cumplan la totalidad de las siguientes condiciones:»
> — artículo 512-13 del Estatuto Tributario · https://estatuto.co/512-13

> «a) Que en el año anterior hubieren obtenido ingresos brutos totales, provenientes de la actividad, inferiores a 3.500 UVT;»
> — artículo 512-13 del Estatuto Tributario · https://estatuto.co/512-13

> «b) Que tengan máximo un establecimiento de comercio, sede, local o negocio donde ejercen su actividad.»
> — artículo 512-13 del Estatuto Tributario · https://estatuto.co/512-13

Conversión del tope (aritmética propia): 3.500 UVT × $49.799 (UVT de 2025, Resolución DIAN
000193 de 2024) = **$174.296.500**, que la DIAN aproxima a $174.297.000. Con la UVT de 2026
($52.374) el mismo tope serían $183.309.000, pero el requisito se refiere a los ingresos del
año anterior, así que se convierte con la UVT de 2025.

> «Fijar en cuarenta y nueve mil setecientos noventa y nueve pesos ($49.799) el valor de la Unidad de Valor Tributario (UVT) que regirá durante el año 2025.»
> — Resolución DIAN 000193 de 2024 · https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0193_2024.htm

Excepción temporal del SIMPLE (no trasladable a 2026):

> «Por el año 2022, no serán responsables del Impuesto Nacional al Consumo de restaurantes y bares a que hace referencia el numeral 3 del artículo 512-1 de este Estatuto, los contribuyentes del impuesto unificado bajo el Régimen Simple de Tributación - SIMPLE cuando únicamente desarrollen actividades de expendio de comidas y bebidas de las que trata el numeral 4 del artículo 908 del Estatuto Tributario.»
> — artículo 512-13, parágrafo (adicionado por el artículo 57 de la Ley 2155 de 2021) · https://estatuto.co/512-13

## 4. Exclusión territorial

> «Excluir del Impuesto Nacional al Consumo al departamento del Amazonas y al Archipiélago de San Andrés, Providencia y Santa Catalina, con excepción de lo dispuesto en el artículo 512-7 del Estatuto Tributario.»
> — artículo 512-1, parágrafo 3, del Estatuto Tributario · https://estatuto.co/512-1

## 5. Declaración bimestral y formulario 310

> «El período gravable para la declaración y pago del impuesto nacional al consumo será bimestral. Los períodos bimestrales son: enero-febrero; marzo-abril; mayo-junio; julio-agosto; septiembre-octubre; noviembre-diciembre.»
> — artículo 512-1, parágrafo 1, del Estatuto Tributario · https://estatuto.co/512-1

> «Los responsables del impuesto nacional al consumo de que trata el artículo 512-1 y siguientes del Estatuto Tributario, deberán presentar y pagar la declaración del impuesto nacional al consumo de manera bimestral, utilizando el formulario prescrito por la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN).»
> — artículo 1.6.1.13.2.32 del Decreto 1625 de 2016 (sustituido por el Decreto 2229 de 2023) · https://normograma.dian.gov.co/dian/compilacion/docs/decreto_1625_2016.htm

El formulario prescrito es el **310 — Declaración Impuesto Nacional al Consumo**
(https://www.dian.gov.co/tramitesservicios/Paginas/Declaracion-sugerida-Impuesto-Nacional-al-Consumo.aspx).
No se publican fechas de vencimiento: dependen del último dígito del NIT y del decreto anual de plazos.

## 6. Régimen Simple: el 8 % se suma a la tarifa consolidada

> «Par. 1 Cuando se presten servicios de expendio de comidas y bebidas, se adicionará la tarifa del ocho por ciento (8%) por concepto del impuesto de consumo a la tarifa SIMPLE consolidada.»
> — artículo 908, parágrafo 1, del Estatuto Tributario · https://estatuto.co/908

> «En los recibos electrónicos de pago del anticipo bimestral SIMPLE se adicionará la tarifa correspondiente al impuesto nacional al consumo, a la tarifa del ocho por ciento (8%) por concepto de impuesto al consumo a la tarifa SIMPLE consolidada.»
> — artículo 908, parágrafo 1, del Estatuto Tributario · https://estatuto.co/908

## 7. Franquicias: el IVA del 19 %

La tarifa general del IVA en Colombia es del **19 %** (artículo 468 del Estatuto Tributario,
fila vigente en `data/regulatory-facts.md`). El numeral 3 del artículo 512-1 excluye
expresamente «las actividades de expendio de bebidas y comidas bajo franquicias» del INC,
y por eso esas operaciones se facturan con IVA.

## 8. Café: servicio preparado frente a bien empacado

El café que se prepara y se sirve en el establecimiento es expendio de bebidas del numeral 3
del artículo 512-1 y paga el INC del 8 % como cualquier otra bebida. El café empacado que se
vende para preparar en casa es la venta de un bien: su tratamiento no es el del INC de
restaurantes y depende de la clasificación del producto. No se publica una tarifa para el
café empacado porque en esta corrida no se verificó en el texto del Estatuto.

---

## Datos que NO se publican

- **Fechas de vencimiento del bimestre.** Dependen del NIT y del decreto anual de plazos.
- **Tarifa de IVA del café empacado.** No verificada en el texto del Estatuto en esta corrida.
- **Cuenta del PUC para el INC.** La consulta «cuenta puc impuesto al consumo restaurantes»
  existe (1 impresión), pero no se pudo contrastar la cuenta contable en una fuente oficial.
- **«Parágrafo del artículo 426» como fuente de la exclusión de franquicias.** La exclusión se
  cita por el numeral 3 del artículo 512-1, que sí se leyó literal; el artículo 426 del
  Estatuto no se cita para no atribuirle un texto no verificado.
- **Total único de carga tributaria del restaurante.** No existe: depende de si es franquicia,
  SIMPLE o responsable del INC.

---

## Verificación semántica (19-11-2026)

20 afirmaciones verificadas contra fuente primaria, todas `CONFIRMADO` y con cita literal
comprobada por `scripts/citas.py` (20/20 `CITA_LITERAL`). Citas nuevas que no estaban arriba y
quedaron incorporadas al corpus del tema:

> «Par. 1 Para la celebración de operaciones gravadas provenientes de la actividad por cuantía individual e igual o superior a 3.500 UVT, estas personas deberán inscribirse previamente como responsables del impuesto.»
> — artículo 512-13, parágrafo 1 · https://estatuto.co/512-13

> «Par. 2 Los responsables del impuesto, una vez registrados, sólo podrán solicitar su retiro del régimen cuando demuestren que en los tres (3) años fiscales anteriores se cumplieron, por cada año, las condiciones establecidas en la presente disposición para tener la condición de no responsables.»
> — artículo 512-13, parágrafo 2 · https://estatuto.co/512-13

> «La tarifa general del impuesto sobre las ventas es del diecinueve por ciento (19%) salvo las excepciones contempladas en este título.»
> — artículo 468 del Estatuto Tributario · https://estatuto.co/468

> «Tampoco harán parte de la base gravable los alimentos excluidos del impuesto sobre las ventas que se vendan sin transformaciones o preparaciones adicionales.»
> — artículo 512-9 · https://estatuto.co/512-9
