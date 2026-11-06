# Investigación — Verificar CUFE (refresh de /verificar-factura-electronica/, post 229395)

Fecha: 2026-11-06. Fuentes leídas y citadas literalmente con `scripts/citas.py --fuente`.

## Marco normativo vigente

| Hecho | Norma | Cita textual | URL |
|---|---|---|---|
| Qué es el CUFE | Resolución DIAN 000227 de 2025, num. 8 (compila la Res. 000165 de 2023) | «Código Único de Factura Electrónica (CUFE): Es un requisito de la factura electrónica de venta con validación previa a su expedición, constituido por un valor alfanumérico que permite identificar de manera inequívoca la citada factura, incluido en los demás documentos e instrumentos electrónicos que se deriven de la citada factura, cuando fuere el caso.» | https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm |
| Cómo se genera el CUFE | Res. 227 de 2025, art. 1.5.1.5.2.2 | «En el procedimiento descrito en esta subsección se genera el Código Único de Factura Electrónica (CUFE) para la factura electrónica de venta, el cual corresponde a un valor alfanumérico obtenido a partir de la aplicación de un procedimiento que utiliza los datos de la factura electrónica de venta.» | misma |
| Qué es el CUDE | Res. 227 de 2025, num. 9 | «Código Único de Documento Electrónico (CUDE): Es un requisito de las notas débito, notas crédito y demás instrumentos electrónicos que se deriven de la factura electrónica de venta con validación previa a su expedición, cuando fuere el caso, así como de los demás documentos que comprenden el sistema de facturación» | misma |
| CUDE del documento equivalente | Res. 227 de 2025, art. 1.5.1.5.2.2 | «Tratándose del documento equivalente electrónico y las notas de ajuste del mencionado documento también se genera el Código Único de Documento Electrónico (CUDE)» | misma |
| CUDE RADIAN (factura como título valor) | Res. 227 de 2025, num. 10 | «Código Único de Documento Electrónico -CUDE RADIAN: Es el Código Único de Documento Electrónico, que constituye un requisito de los eventos asociados a la factura electrónica de venta como título valor» | misma |
| Clave técnica | Res. 227 de 2025, num. 6 | «Clave técnica: Corresponde al identificador único que asigna el servicio informático de numeración de la Dian, en el momento de solicitar la autorización de numeración, con el fin de ser incluido en el proceso de generación en el Código Único de Factura Electrónica (CUFE)» | misma |
| El CUFE es un hash | Oficio DIAN 901212 de 2022 | «permite identificar unívocamente una factura electrónica en el territorio nacional, lo cual se logra por medio de la generación de un código único usando una función one-way hash» | https://normograma.dian.gov.co/dian/compilacion/docs/oficio_dian_901212_2022.htm |
| La factura solo existe cuando la DIAN la valida | artículo 616-1 del Estatuto Tributario | «La factura electrónica de venta solo se entenderá expedida cuando sea validada y entregada al adquirente, cumpliendo además con las condiciones, los términos y los mecanismos técnicos y tecnológicos establecidos por la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN).» | https://estatuto.co/616-1 |
| Contingencia: 48 horas | artículo 616-1 del Estatuto Tributario | «cuando no pueda llevarse a cabo la validación previa de la factura electrónica de venta, por razones tecnológicas atribuibles a la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN), el obligado a facturar está facultado para expedir y entregar al adquirente la factura electrónica de venta sin validación previa» … «deberá ser enviada a la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN), para cumplir con la transmisión dentro de las cuarenta y ocho (48) horas siguientes» | misma |
| Obligación de exigir factura | artículo 618 del Estatuto Tributario | «los adquirentes de bienes corporales muebles o servicios están obligados a exigir las facturas o documentos equivalentes que establezcan las normas legales» | https://estatuto.co/618 |
| Sin factura no hay costo ni deducción | artículo 771-2 del Estatuto Tributario | «Para la procedencia de costos y deducciones en el impuesto sobre la renta, así como de los impuestos descontables en el impuesto sobre las ventas, se requerirá de facturas con el cumplimiento de los requisitos establecidos en los literales b), c), d), e), f) y g) de los artículos 617 y 618 del Estatuto Tributario.» | https://estatuto.co/771-2 |
| Sanción por no facturar | artículo 652-1 del Estatuto Tributario | «Quienes estando obligados a expedir facturas no lo hagan, podrán ser objeto de sanción de clausura o cierre del establecimiento de comercio, oficina o consultorio, o sitio donde se ejerza la actividad, profesión u oficio de conformidad con lo dispuesto en los artículos 657 y 658 del Estatuto Tributario.» | https://estatuto.co/652-1 |
| Cierre de 3 días por facturar sin requisitos | artículo 657 del Estatuto Tributario | «Por un término de tres (3) días, cuando no se expida factura o documento equivalente estando obligado a ello, o se expida sin los requisitos establecidos en los literales b), c), d), e), f), o g) del artículo 617 del Estatuto Tributario» | https://estatuto.co/657 |
| El QR es obligatorio en la representación gráfica | Resolución DIAN 000165 de 2023 | «se debe incluir el Código de respuesta rápida -Código QR-, de conformidad con las condiciones, términos y mecanismos técnicos y tecnológicos establecidos por la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (Dian), en el "Anexo técnico de la factura electrónica de venta"» | https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0165_2023.htm |
| Qué lleva el QR | Resolución DIAN 000165 de 2023, num. 12 | «Dirección de Internet en la que se encuentra información de la factura electrónica de venta, del documento equivalente y/o del documento electrónico contenida en el código QR: Es la ubicación en la red de Internet de la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (Dian)» | misma |
| La nota crédito referencia el CUFE | Resolución DIAN 000165 de 2023, art. 30 num. 3 | «El prefijo, el número, el Código Único de Factura Electrónica (CUFE) de las facturas electrónicas de venta a la cual hace referencia la nota débito o la nota crédito y la fecha utilizada para la generación del CUFE» | misma |

## Cómo se consulta hoy (fuente DIAN, 26-10-2026)

| Hecho | Cita textual | URL |
|---|---|---|
| Servicio de consulta | «Otra manera de validar es ingresando el CUFE en el servicio de consulta de documentos electrónicos: https://catalogo-vpfe.dian.gov.co/User/SearchDocument» | https://www.dian.gov.co/Prensa/Paginas/NG-Aprenda-a-verificar-si-su-factura-electronica-fue-validada-por-la-DIAN-.aspx |
| Qué hace único al CUFE | «El Código Único de Factura Electrónica (CUFE) es lo que hace que cada factura electrónica sea única, imposible de alterar y rastreable. Por eso es importante y, además, debe aparecer en su representación gráfica.» | misma |
| Escanear el QR | «Además de ser uno de los elementos obligatorios de la representación gráfica de la factura electrónica de venta, el código QR es un atajo para verificar que el documento fue validado por la DIAN.» | misma |
| Qué revisar | «Compruebe que el vendedor, el adquirente, los valores y los impuestos correspondan a la operación que realizó. Si la consulta no arroja resultados o los datos no coinciden, solicite aclaración al emisor antes de registrar la factura.» | misma |
| Para qué sirve tenerla validada | «Es requisito para que pueda usarla como soporte de costos, deducciones e impuestos descontables, junto con los demás requisitos que establece la ley.» | misma |
| El campo del formulario dice «CUFE o UUID» | verificado en la página del servicio: el buscador pide «CUFE o UUID» | https://catalogo-vpfe.dian.gov.co/User/SearchDocument |
| Consulta con el número de CUFE | «En la opción "Documento" con el número de CUFE O UUID puede consultar el documento electrónico.» | https://micrositios.dian.gov.co/sistema-de-facturacion-electronica/como-recibo-una-factura-electronica-sino-soy-facturador-electronico |

## Datos que NO se publican (no verificados en fuente oficial vigente)

- Longitud exacta del CUFE y algoritmo concreto (SHA-384 u otro): el Anexo Técnico no se leyó en esta corrida. Se dice «función one-way hash» y nada más.
- El patrón literal de la URL del QR (`catalogo-vpfe.dian.gov.co/document/searchqr?documentkey=…`): no se probó con un CUFE real.
- Fechas del calendario de obligatoriedad por grupos: no aplican al tema y no se citan.
- Nombres de sistemas gratuitos de la DIAN para facturar (p. ej. «Facturando Electrónicamente»): el artículo vivo los mencionaba; no se pudo confirmar vigencia, así que el refresh no los repite.
- Cifras de sanciones en pesos: no se usan.

## Cierre de la capa semántica (2026-11-06)

Las 20 afirmaciones del borrador quedaron CONFIRMADO con cita literal verificada por `scripts/citas.py --verificar` (20/20 CITA_LITERAL). El único dato que cambió de fuente respecto a la primera pasada fue «validación en tiempo real»: vive en la guía para compradores (`/impuestos/factura-electronica/como-hacerlo/Paginas/para-los-compradores.aspx`), no en el micrositio.
