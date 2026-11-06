# Investigación — Cierre contable 2026 en Colombia (contable y fiscal)

Corte de verificación: 2026-11-05 · Post vivo: 22040 · URL: https://blog.alegra.com/colombia/cierre-contable-fiscal/
Tarea: col-temp-cierre-contable-del-ano (temporada: cierre contable del año). El blog ya tiene dueño del tema
en esa URL, así que la pieza es ACTUALIZAR, no CREAR.

## 1. Cifras que el artículo usa (todas con norma y cita)

| Dato | Valor | Norma | URL | Cita textual |
|---|---|---|---|---|
| UVT 2026 | $52.374 | DIAN, Comunicado de Prensa 128 del 26-12-2025 (calendario tributario 2026) | https://www.dian.gov.co | «UVT 2026 = $52.374» (ficha interna `data/regulatory-facts.md`, fila UVT, verificada 2026-10-22) |
| Sanción mínima | 10 UVT = $523.740 | artículo 639 del Estatuto Tributario | https://estatuto.co/639 | «El valor mínimo de cualquier sanción, incluidas las sanciones reducidas, ya sea que deba liquidarla la persona o entidad sometida a ella, o la Administración de Impuestos, será equivalente a la suma de 10 UVT.» |
| Conciliación fiscal obligatoria | Los obligados a llevar contabilidad deben llevar un sistema de control o conciliaciones entre NIIF y ET | artículo 772-1 del Estatuto Tributario (adicionado por Ley 1819 de 2016, art. 137) | https://estatuto.co/772-1 | «Sin perjuicio de lo previsto en el artículo 4o de la Ley 1314 de 2009, los contribuyentes obligados a llevar contabilidad deberán llevar un sistema de control o de conciliaciones de las diferencias que surjan entre la aplicación de los nuevos marcos técnicos normativos contables y las disposiciones de este Estatuto.» |
| Consecuencia del incumplimiento | Se considera irregularidad en la contabilidad para efectos sancionatorios | artículo 772-1 del Estatuto Tributario | https://estatuto.co/772-1 | «El incumplimiento de esta obligación se considera para efectos sancionatorios como una irregularidad en la contabilidad.» |
| Reporte de conciliación fiscal: qué es | Informe consolidado de saldos contables y fiscales con explicación de diferencias | Decreto 1625 de 2016 (DUR), Parte 7 del Libro 1, sustituida por el Decreto 1998 de 2017 | https://normograma.dian.gov.co/dian/compilacion/docs/decreto_1625_2016.htm | «2. Reporte de conciliación fiscal. Corresponde al informe consolidado de los saldos contables y fiscales, en donde se consolidan y explican las diferencias que surjan entre la aplicación de los marcos técnicos normativos contables y las disposiciones del Estatuto Tributario.» |
| Quién está eximido de transmitirlo | Ingresos brutos fiscales inferiores a 45.000 UVT | Decreto 1625 de 2016 (DUR), Parte 7 del Libro 1 | https://normograma.dian.gov.co/dian/compilacion/docs/decreto_1625_2016.htm | «No estarán obligados a presentar a través de los servicios informáticos electrónicos el reporte de conciliación fiscal, los contribuyentes que en el año gravable objeto de conciliación, hayan obtenido ingresos brutos fiscales inferiores a 45.000 Unidades de Valor (UVT).» |
| Umbral en pesos | 45.000 UVT × $52.374 = $2.356.830.000 | conversión con la UVT 2026 | cálculo propio | 45.000 × 52.374 = 2.356.830.000 (verificado con `tmp/build/calc_cierre.py`) |
| Formato del reporte | Formato 2516, «Reporte de Conciliación Fiscal Anexo Formulario 110», versión 5 | Resolución DIAN 000227 del 23-09-2025 (Única en Materia Tributaria, Aduanera y Cambiaria) | https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm | «a) "Reporte de Conciliación Fiscal Anexo Formulario 110", Formato modelo número 2516 – versión 5, que deberá ser diligenciado por los contribuyentes del impuesto sobre la renta y complementario que declaren en el formulario número 110» |
| Información exógena | El marco vigente para el año gravable 2025 es la Resolución 000227 de 2025 | Resolución DIAN 000227 del 23-09-2025 | https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm | «Resolución número 000227 del 23 de septiembre 2025, Única en Materia Tributaria, Aduanera y Cambiaria» + «TÍTULO 3. INFORMACIÓN EXÓGENA TRIBUTARIA» |
| Deterioro de cartera | Deducible solo la cantidad razonable que fije el reglamento, sobre cartera vencida de operaciones productoras de renta; no entre vinculados | artículo 145 del Estatuto Tributario | https://estatuto.co/145 | «Los contribuyentes obligados a llevar contabilidad, podrán deducir las cantidades razonables que fije el reglamento como deterioro de cartera de dudoso o difícil cobro, siempre que tales deudas se hayan originado en operaciones productoras de renta, correspondan a cartera vencida y se cumplan los demás requisitos legales.» |
| Deterioro entre vinculados | No se reconoce difícil cobro entre empresas o personas vinculadas, ni entre socios y sociedad | artículo 145 del Estatuto Tributario | https://estatuto.co/145 | «No se reconoce el carácter de difícil cobro a deudas contraídas entre sí por empresas o personas económicamente vinculadas, o por los socios para con la sociedad, o viceversa» |
| Depreciación fiscal | La tasa contable es deducible siempre que no exceda las tasas máximas del Gobierno | artículo 137 del Estatuto Tributario (parágrafo 1) | https://estatuto.co/137 | «Para efectos del impuesto sobre la renta y complementarios la tasa por depreciación a deducir anualmente será la establecida de conformidad con la técnica contable siempre que no exceda las tasas máximas determinadas por el Gobierno Nacional.» |
| Rango de tasas fiscales | Entre 2,22 % y 33 % anual; sin reglamento se aplica la tabla del artículo | artículo 137 del Estatuto Tributario (parágrafo 1) | https://estatuto.co/137 | «El gobierno nacional reglamentará las tasas máximas de depreciación, las cuales oscilarán entre el 2.22% y el 33%. En ausencia de dicho reglamento, se aplicarán las siguientes tasas anuales, sobre la base para calcular la depreciación» |
| Vida útil contable ≠ fiscal | La tasa fiscal no necesariamente coincide con la contable | artículo 137 del Estatuto Tributario (parágrafo 2) | https://estatuto.co/137 | «la vida útil es el período durante el cual se espera que el activo brinde beneficios económicos futuros al contribuyente; por lo cual la tasa de depreciación fiscal no necesariamente coincidirá con la tasa de depreciación contable» |
| Tarifa de renta personas jurídicas | 35 % | artículo 240 del Estatuto Tributario (mod. Ley 2277 de 2022, art. 10) | https://estatuto.co/240 | «La tarifa general del impuesto sobre la renta aplicable a las sociedades nacionales y sus asimiladas, los establecimientos permanentes de entidades del exterior y las personas jurídicas extranjeras con o sin residencia en el pais, obligadas a presentar la declaración anual del impuesto sobre la renta y complementarios, será del treinta y cinco por ciento (35%).» |
| Anticipo de renta | 75 % del impuesto de renta de la liquidación privada, a cuenta del año siguiente | artículo 807 del Estatuto Tributario | `data/regulatory-facts.md` (fila Anticipo de renta) | «75 % del impuesto de renta de la liquidación privada, a cuenta del año siguiente» |
| Sanción por libros de contabilidad | 0,5 % del mayor valor entre patrimonio líquido e ingresos netos del año anterior, sin exceder 20.000 UVT | artículo 655 del Estatuto Tributario | https://estatuto.co/655 | «la sanción por libros de contabilidad será del medio por ciento (0.5%) del mayor valor entre el patrimonio líquido y los ingresos netos del año anterior al de su imposición, sin exceder de 20.000 UVT.» |
| Extemporaneidad | 5 % del impuesto a cargo por cada mes o fracción de retardo, sin exceder el 100 % | artículo 641 del Estatuto Tributario | `data/regulatory-facts.md` (fila Sanción por extemporaneidad) | «5 % del impuesto a cargo por cada mes o fracción de mes de retardo, sin exceder el 100 % del impuesto» |
| Salario mínimo 2026 | $1.750.905, TRANSITORIO (Decreto 159 de 2026; Decreto 1469 de 2025 suspendido por el Consejo de Estado) | Decreto 159 de 2026 | `data/regulatory-facts.md` §2.1 | «Salario mínimo 2026 = $1.750.905, y es TRANSITORIO» |
| Auxilio de transporte 2026 | $249.095 | Decreto 1470 de 2025 | `data/regulatory-facts.md` | «Auxilio de transporte 2026 = $249.095 (Decreto 1470 de 2025)» |
| Cesantías | Consignación antes del 15 de febrero del año siguiente; el retardo genera un día de salario por cada día de atraso | Ley 50 de 1990, artículo 99 | `data/regulatory-facts.md` | «Antes del 15 de febrero del año siguiente, al fondo que elija el trabajador. El retardo genera un día de salario por cada día de atraso» |
| Prima de servicios | 30 días de salario por año, pagadera en dos cuotas | Código Sustantivo del Trabajo, artículo 306 | `data/regulatory-facts.md` | «Prima de servicios | 30 días de salario por año, pagadera en dos cuotas» |
| Matrícula mercantil | Renovación anual entre enero y marzo | Código de Comercio, artículo 33 (mod. Ley 1727 de 2014) | `data/regulatory-facts.md` | «Renovación de la matrícula mercantil | Anual, entre enero y marzo» |

## 2. Contexto del artículo vivo (para no recortar)

- Post 22040, «Cierre contable 2025 en Colombia: guía práctica (contable y fiscal)», publicado 2022-12-19,
  autor original Mariana Tamayo, categoría «Contabilidad e impuestos» (2929 ó 2920, se lee del REST al aplicar).
- 1.339 palabras visibles, 10 H2, 1 tabla, sin sistema `ie-num`, sin bloque de fuentes.
- GSC 28 días (2026-10-07→11-03): 191 impresiones, 3 clics, CTR 1,57 %, posición 9,4.
- GA4: 6 sesiones, 0 eventos clave.
- El vivo afirma «provisión individual 33 % / contable 50 %»: no se sostiene con una cita literal del
  artículo 145 (que remite a «las cantidades razonables que fije el reglamento»). Se reemplaza por la regla
  del artículo 145 sin porcentajes inventados.
- El vivo enlaza a una descarga de siemprealdia.co con campaña `col-descargable-sad-…`: se retira.

## 3. Datos que NO se publican

- **Tarifa del 0,5 % del artículo 655 aplicada a la conciliación fiscal**: la consecuencia que fija el
  artículo 772-1 es «irregularidad en la contabilidad»; no se atribuye una tarifa específica a la
  conciliación fiscal sin leer la resolución del año. Se publica solo la cita del 772-1 y la sanción mínima.
- **Plazo exacto de presentación del formato 2516**: depende del último dígito del NIT y del calendario del
  año. No se memoriza: se remite al calendario oficial de la DIAN.
- **Fecha de la asamblea de aprobación de estados financieros (3 meses)**: no se logró cita literal en una
  fuente que abra desde el VPS. No se afirma.
- **Porcentajes de provisión de cartera (33 % / 50 %)**: circulan en blogs; el texto vigente del artículo 145
  no los fija. No se publican.
- **Montos de la reforma tributaria 2026 (P.L. 004 de 2026)**: es un proyecto, no una ley. No se usa.
- **Renta presuntiva**: se omite por completo; el porcentaje vigente no se verificó en esta corrida.
