# Investigación — Sanción por extemporaneidad 2026

Task: `col-cola3-014` · Keyword: `sanción por extemporaneidad` (perenne) · Slug: `sancion-por-extemporaneidad`
Fecha: 2026-10-28 · País: Colombia · Tuteo.

## Cifras que el artículo usa (cada una con fuente y cita)

### 1. Regla general de la sanción (Art. 641 ET)
- **Dato:** 5 % del impuesto a cargo por cada mes o fracción de mes calendario de retardo, sin exceder el 100 % del impuesto a cargo.
- **Fuente:** `data/regulatory-facts.md` (fila «Sanción por extemporaneidad») → Estatuto Tributario, art. 641.
- **Cita:** «Sanción por extemporaneidad | 5 % del impuesto a cargo por cada mes o fracción de mes de retardo, sin exceder el 100 % del impuesto».
- **Verificación:** CONFIRMADA contra el texto del art. 641 ET (Secretaría del Senado, base doc estatuto_tributario_pr026.html) y concordante con Flipp Contable 2026.

### 2. UVT 2026
- **Dato:** UVT 2026 = **$52.374**.
- **Fuente:** `data/regulatory-facts.md` (fila UVT) → DIAN, Comunicado de Prensa 128 del 26-12-2025 (calendario tributario 2026).
- **Cita:** «UVT | $52.374 | DIAN, Comunicado de Prensa 128 del 26-12-2025».

### 3. Sanción mínima (Art. 639 ET)
- **Dato:** Ninguna sanción (incluidas las reducidas) puede ser inferior a **10 UVT = $523.740**, aproximado a **$524.000** (art. 868 ET, aproximación al múltiplo de mil).
- **Fuente:** Estatuto Tributario, art. 639; DIAN, Comunicado de Prensa 040 de 2026.
- **Cita:** «la sanción mínima es de $524.000 (10 × $52.374 = $523.740, aproximado al múltiplo de mil según el art. 868)».
- **Verificación:** CONFIRMADA (DIAN Comunicado 040/2026).

### 4. Sin impuesto a cargo (Art. 641 ET, casos especiales)
- **Dato:** Si la declaración no arroja impuesto a cargo:
  - Con ingresos brutos en el periodo: **0,5 % de los ingresos brutos por mes o fracción**, con tope (el menor entre 5 % de los ingresos, el doble del saldo a favor si lo hay, o 2.500 UVT si no hay saldo a favor).
  - Sin ingresos en el periodo: **1 % del patrimonio líquido del año anterior por mes o fracción**, con tope análogo.
- **Fuente:** Estatuto Tributario, art. 641 (parágrafos). Confirmado vía Flipp Contable (secundaria) — pendiente de confirmación literal contra normograma DIAN.
- **Nota de verificación:** estas dos cifras (0,5 % y 1 %) vienen de fuente secundaria; se citan como «según el art. 641» y NO se redondean ni se exageran.

### 5. Tras emplazamiento previo por no declarar (Art. 642 ET)
- **Dato:** Las tarifas se **duplican**: 10 % por mes (máx 200 %) con impuesto a cargo; 1 % de ingresos brutos (o 2 % del patrimonio) por mes en los casos sin impuesto.
- **Fuente:** Estatuto Tributario, art. 642. (secundaria: Flipp).

### 6. Reducción de la sanción (Art. 640 ET)
- **Dato:** Si el propio contribuyente liquida la sanción:
  - **50 %** si no cometió la misma falta en los dos años anteriores.
  - **75 %** si no la cometió en el año anterior.
  - Requisito: la DIAN no haya proferido pliego de cargos, requerimiento especial ni emplazamiento previo por no declarar. En el escenario del art. 642 no aplican.
- **Fuente:** Estatuto Tributario, art. 640.

### 7. Intereses de mora (se cobran aparte)
- **Dato:** La sanción por extemporaneidad no reemplaza los intereses moratorios; se causan por el pago tardío del impuesto/anticipo/retención y se liquidan aparte por día calendario de retardo.
- **Fuente:** Art. 641 ET, inciso final.

### 8. Contraste con otras sanciones (para el bloque de contexto)
- Sanción por no declarar: **20 %** de consignaciones o ingresos brutos (renta) · **10 %** (IVA y retención) — Art. 643 ET.
- Sanción por corrección: **10 %** del mayor valor a pagar o del menor saldo a favor — Art. 644 ET.
- Sanción por inexactitud: **100 %** de la diferencia (200 % omisión de activos; 160 % abuso) — Art. 648 ET.
- **Fuente:** `data/regulatory-facts.md` (bloque 4-bis).

## Datos que NO se publican (no verificados o frágiles)
- El valor exacto del tope de 2.500 UVT convertido a pesos se calcula con la UVT 2026: 2.500 × 52.374 = $130.935.000 (se publica como «2.500 UVT», no como pesos, para no encadenar aproximaciones).
- No se publica una tabla de vencimientos específicos por NIT (el artículo remite al calendario tributario oficial, que cambia cada año).

## Reglas editoriales aplicadas
- Tuteo; sin «usted».
- Formularios DIAN: 110, 210, 300, 350, 490; portal MUISCA.
- Slug perenne SIN año: `sancion-por-extemporaneidad`; el año «2026» vive en H1, meta title y cuerpo.
- 2 enlaces a producto de Alegra en los dos primeros apartados, ancla no de marca.
- Tabla HTML de resumen (no más de 13 H2).

## Referencias de artículo citadas (respaldo hechos.py)

- **artículo 641** del Estatuto Tributario: regla general de la sanción por extemporaneidad (5 % por mes o fracción, tope 100 %). Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr026.html
- **artículo 639** del Estatuto Tributario: sanción mínima de 10 UVT. Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr026.html
- **artículo 640** del Estatuto Tributario: reducción de sanción (50 % sin la falta en 2 años; 75 % sin la falta en 1 año). Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr026.html
- **artículo 642** del Estatuto Tributario: extemporaneidad posterior al emplazamiento previo por no declarar — **10 %** por cada mes o fracción de retardo, con tope del **200 %** del impuesto o retención. No es «el doble de la sanción»: es otra tarifa con otro techo. Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr026.html
- **artículo 868** del Estatuto Tributario: UVT y aproximación al múltiplo de mil. Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr035.html
- **artículo 648** del Estatuto Tributario: sanción por inexactitud, equivalente al 100 % de la diferencia entre el saldo a pagar (o a favor) oficial y el declarado; 15 % de los valores inexactos en declaraciones de ingresos y patrimonio. Fuente: http://www.secretariasenado.gov.co/senado/basedoc/estatuto_tributario_pr026.html
