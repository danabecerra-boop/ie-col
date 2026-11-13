# Código CIIU en el RUT — investigación del refresh (IE COL)

Tarea: `col-perf-cambios-clasificacion-de-actividades-economicas-rut` · Cola 0 performance
Post vivo: **13692** · `https://blog.alegra.com/colombia/cambios-clasificacion-de-actividades-economicas-rut/`
Fecha de verificación: **2026-11-13**. UVT aplicada: **$52.374** (año 2026).
Vivo medido antes del refresh: **3.558 palabras** (piso que la versión nueva no puede bajar).

Evidencia GSC (28 días): 17.927 impresiones, posición 6,9, CTR 0,30 % frente a 0,49 % del tramo.
Consulta que trae la masa: «cual es el codigo ciiu en el rut» (820 impresiones, 0,2 % CTR, pos. 5,8),
más «ciiu dian», «codigo ciiu rut», «codigo ciiu donde lo encuentro en el rut».
Lectura: el artículo explica la estructura pero **no publica un solo código concreto ni dice cómo
ver el propio**, así que no responde la consulta ni gana el fragmento destacado.

## 1. Anclas normativas

| Dato | Valor | Norma | URL | Cita textual |
|---|---|---|---|---|
| Clasificación adoptada para el RUT | **CIIU Rev. 4 A.C. (2020)** y sus notas explicativas | Resolución 000227 de 2025, artículo 1.1.5.1 | https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm | «Adóptese la Clasificación Industrial Internacional Uniforme -CIIU Revisión 4 adaptada para Colombia (2020) y sus notas explicativas de que trata el parágrafo del artículo 1o de la Resolución 0549 de mayo 8 de 2020 del Departamento Administrativo Nacional de Estadística -DANE, para efectos del control y determinación de los impuestos y demás obligaciones a cargo de la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales -DIAN, así:» |
| Nivel de reporte | Las actividades se reportan **a cuatro dígitos** | Resolución 000227 de 2025, parágrafo 3 del artículo 1.1.5.1 | misma URL | «Las actividades económicas deberán ser reportadas a nivel de cuatro dígitos y corresponder a la Clasificación de Actividades Económicas CIIU Revisión 4 A.C., adoptada por la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN) mediante Resolución número 00 0139 del 21 de noviembre del 2012 (hoy derogada) y el CAPÍTULO 5 del TÍTULO 1 de la PARTE 1 de la presente resolución» |
| Notas explicativas | Para clasificar bien hay que leer las notas explicativas de cada sección | Resolución 000227 de 2025, artículo 1.1.5.4 | misma URL | «Para una correcta clasificación de las actividades económicas deben tenerse en cuenta las notas explicativas de cada una de las secciones contenidas en el documento denominado "Clasificación Industrial Internacional Uniforme de todas las actividades económicas - CIIU Rev. 4 A.C. (2020)"» |
| Sanción por desactualizar la actividad económica | **2 UVT por cada día de retraso = $104.748** con la UVT de 2026 (regla general: 1 UVT/día = $52.374) | artículo 658-3 del Estatuto Tributario, numeral 3 | https://estatuto.co/658-3 | «Se impondrá una multa equivalente a una (1) UVT por cada día de retraso en la actualización de la información. Cuando la desactualización del RUT se refiera a la dirección o a la actividad económica del obligado, la sanción será de dos (2) UVT por cada día de retraso en la actualización de la información.» |
| Plazo | **dentro del mes siguiente** al hecho que genera el cambio | artículo 658-3 del Estatuto Tributario | misma URL | «Sanción por no actualizar la información dentro del mes siguiente al hecho que genera la actualización, por parte de las personas o entidades inscritas en el Registro Unico Tributario, RUT.» |
| UVT 2026 | **$52.374** | Resolución DIAN 000238 de 2025 | data/regulatory-facts.md (ancla 1) | «Fijar en cincuenta y dos mil trescientos setenta y cuatro pesos ($52.374) el valor de la Unidad de Valor Tributario -UVT que regirá durante el año 2026» |
| CIIU Rev. 5 A.C. | Oficializada por la **Resolución 0992 del 6 de agosto de 2026** del DANE (deroga la Resolución 2306 de 2022); obligatoria **para fines estadísticos**, con plazo de implementación de hasta **2 años** | DANE, Resolución 0992 de 2026 | https://www.dane.gov.co/files/prensa/comunicados/cp-DANE-OficializaCIIURev5AC.pdf | «mediante la Resolución 0992 del 6 de agosto de 2026, se oficializó la Clasificación Industrial Internacional Uniforme de todas las Actividades Económicas Revisión 5 Adaptada para Colombia (CIIU Rev. 5 A.C.), derogando la Resolución 2306 de 2022 y estableciendo para todos los fines estadísticos el nuevo marco de referencia para la clasificación de actividades económicas del país» |
| Cambio estructural de la Rev. 5 | La antigua sección J «Información y comunicaciones» se parte en dos secciones | DANE, comunicado del 13-08-2026 | misma URL | «se destaca la desagregación de la antigua sección J «Información y comunicaciones» en dos secciones independientes» |

## 2. Secciones de la CIIU Rev. 4 A.C. (2020) — título y rango de divisiones

Todas copiadas del anexo de la Resolución 000227 de 2025 (capítulo 5). Estructura del documento:

| Sección | Título literal | Divisiones |
|---|---|---|
| A | AGRICULTURA, GANADERÍA, CAZA, SILVICULTURA Y PESCA | 01 a 03 |
| B | EXPLOTACIÓN DE MINAS Y CANTERAS | 05 a 09 |
| C | INDUSTRIAS MANUFACTURERAS | 10 a 33 |
| D | SUMINISTRO DE ELECTRICIDAD, GAS, VAPOR Y AIRE ACONDICIONADO | 35 |
| E | DISTRIBUCIÓN DE AGUA; EVACUACIÓN Y TRATAMIENTO DE AGUAS RESIDUALES, GESTIÓN DE DESECHOS Y ACTIVIDADES DE SANEAMIENTO AMBIENTAL | 36 a 39 |
| F | CONSTRUCCIÓN | 41 a 43 |
| G | COMERCIO AL POR MAYOR Y AL POR MENOR; REPARACIÓN DE VEHÍCULOS AUTOMOTORES Y MOTOCICLETAS | 45 a 47 |
| H | TRANSPORTE Y ALMACENAMIENTO | 49 a 53 |
| I | ALOJAMIENTO Y SERVICIOS DE COMIDA | 55 a 56 |
| J | INFORMACIÓN Y COMUNICACIONES | 58 a 63 |
| K | ACTIVIDADES FINANCIERAS Y DE SEGUROS | 64 a 66 |
| L | ACTIVIDADES INMOBILIARIAS | 68 |
| M | ACTIVIDADES PROFESIONALES, CIENTÍFICAS Y TÉCNICAS | 69 a 75 |
| N | ACTIVIDADES DE SERVICIOS ADMINISTRATIVOS Y DE APOYO | 77 a 82 |
| O | ADMINISTRACIÓN PÚBLICA Y DEFENSA; PLANES DE SEGURIDAD SOCIAL DE AFILIACIÓN OBLIGATORIA | 84 |
| P | EDUCACIÓN | 85 |
| Q | ACTIVIDADES DE ATENCIÓN DE LA SALUD HUMANA Y DE ASISTENCIA SOCIAL | 86 a 88 |
| R | ACTIVIDADES ARTÍSTICAS, DE ENTRETENIMIENTO Y RECREACIÓN | 90 a 93 |
| S | OTRAS ACTIVIDADES DE SERVICIOS | 94 a 96 |
| T | ACTIVIDADES DE LOS HOGARES INDIVIDUALES EN CALIDAD DE EMPLEADORES; ACTIVIDADES NO DIFERENCIADAS DE LOS HOGARES INDIVIDUALES COMO PRODUCTORES DE BIENES Y SERVICIOS PARA USO PROPIO | 97 a 98 |
| U | ACTIVIDADES DE ORGANIZACIONES Y ENTIDADES EXTRATERRITORIALES | 99 |

## 3. Clases (código de 4 dígitos) verificadas — título literal del anexo

| Código | Título literal |
|---|---|
| 0111 | Cultivo de cereales (excepto arroz), legumbres y semillas oleaginosas. |
| 4321 | Instalaciones eléctricas. |
| 4322 | Instalaciones de fontanería, calefacción y aire acondicionado. |
| 4520 | Mantenimiento y reparación de vehículos automotores. |
| 4711 | Comercio al por menor en establecimientos no especializados con surtido compuesto principalmente por alimentos, bebidas (alcohólicas y no alcohólicas) o tabaco. |
| 4719 | Comercio al por menor en establecimientos no especializados, con surtido compuesto principalmente por productos diferentes de alimentos (víveres en general), bebidas (alcohólicas y no alcohólicas) y tabaco. |
| 4791 | Comercio al por menor realizado a través de Internet. |
| 4921 | Transporte de pasajeros. |
| 4923 | Transporte de carga por carretera. |
| 5611 | Expendio a la mesa de comidas preparadas. |
| 5613 | Expendio de comidas preparadas en cafeterías. |
| 6201 | Actividades de desarrollo de sistemas informáticos (planificación, análisis, diseño, programación, pruebas). |
| 6202 | Actividades de consultoría informática y actividades de administración de instalaciones informáticas. |
| 6810 | Actividades inmobiliarias realizadas con bienes propios o arrendados. |
| 6820 | Actividades inmobiliarias realizadas a cambio de una retribución o por contrata. |
| 6920 | Actividades de contabilidad, teneduría de libros, auditoría financiera y asesoría tributaria. |
| 7020 | Actividades de consultoría de gestión. |
| 7730 | Alquiler y arrendamiento de otros tipos de maquinaria, equipo y bienes tangibles n.c.p. |
| 8610 | Actividades de hospitales y clínicas, con internación. |
| 9602 | Peluquería y otros tratamientos de belleza. |

Fuente única de esta tabla: anexo del capítulo 5 de la Resolución 000227 de 2025
(https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm).

## 4. Lo que NO se publica

- **Casillas 46, 48 y 50 del RUT**: se mantienen en el artículo (ya están en el vivo y son la respuesta
  que busca la consulta), pero **no se pueden contrastar con cita literal desde el VPS**: el instructivo
  de calidad del RUT (IN-CAC-0237) se extrae con los caracteres espaciados («Cas i l l a  4 6») y la
  página del RUT de la DIAN se pinta por JavaScript. Queda como dato de formulario, no como cifra
  normativa; no se cita como si viniera de una norma.
- **Lista exhaustiva de códigos**: no se publica. Solo las 20 clases verificadas de arriba, presentadas
  como «las más usadas», no como catálogo completo (el catálogo tiene cientos de clases).
- **Tarifa de ICA por actividad**: no se publica ninguna cifra. Depende de cada municipio.
- **Resolución 992/0992 como cambio obligatorio del RUT**: no se afirma. La Rev. 5 es de uso
  estadístico con plazo de 2 años; la DIAN no la ha adoptado para el RUT.
- **Fechas de implementación de la Rev. 5 por entidad**: no se publican; el comunicado solo da el
  plazo máximo de dos años.
- **Valor del intendente/agente retenedor**: fuera de alcance.
