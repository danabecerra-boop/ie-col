# Investigación · Nota crédito en facturación electrónica (refresh 229029)

Fecha de la corrida: 12-11-2026 · Tarea `col-perf-nota-credito` · Acción: ACTUALIZAR el post 229029
(`https://blog.alegra.com/colombia/nota-credito/`), que hoy mide 855 palabras visibles y no cita una sola norma.

Todas las citas de abajo se copiaron del bloque que imprime
`bin/py scripts/citas.py --fuente <URL> --grep "<palabra>"`, que es el mismo texto contra el que
compara después el verificador. No se copiaron de otro lector ni de memoria.

---

## 1. Qué es una nota crédito (definición normativa)

**Fuente:** Decreto 1625 de 2016 (DUR), artículo 1.6.1.4.1, numeral 9.
**URL:** https://normograma.dian.gov.co/dian/compilacion/docs/decreto_1625_2016.htm

> 9. Notas débito y notas crédito para la factura electrónica de venta: Las notas débito y notas crédito son documentos electrónicos que se derivan de las operaciones de venta de bienes y/o prestación de servicios que han sido previamente facturados, asociadas o no a una factura electrónica de venta, mediante el Código Único de Factura Electrónica (CUFE) cuando sea el caso, las cuales se generan por razones de tipo contable y/o fiscal, cumpliendo las condiciones, términos, mecanismos técnicos y tecnológicos que para el efecto señale la Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN).

Datos que se usan del bloque: son documentos **electrónicos**; se derivan de operaciones **previamente
facturadas**; pueden ir asociadas o no a una factura electrónica; se generan por razones **contables y/o
fiscales**.

---

## 2. La nota crédito es el mecanismo de anulación (y el número no se reutiliza)

**Fuente:** Resolución DIAN 000227 de 2025, que compila la Resolución 000165 de 2023 (mismo texto, art. 36 inciso 3).
**URL:** https://normograma.dian.gov.co/dian/compilacion/docs/resolucion_dian_0227_2025.htm

> Sin perjuicio de la utilización de la nota crédito conforme lo indicado en el numeral 9 del artículo 1.6.1.4.1 . del Decreto número 1625 de 2016, Único Reglamentario en Materia Tributaria, la nota crédito será el mecanismo de anulación de la factura electrónica de venta, caso en el cual el número de la factura anulada no podrá ser utilizado nuevamente, y siempre deberá estar referenciada en la nota crédito que la anule. No podrán ser utilizadas las notas débito y/o las notas crédito electrónicas para realizar ajustes entre ellas.

Tres reglas que salen de aquí y que el artículo publica:
1. Anular una factura se hace **con nota crédito**, no borrando ni reutilizando el número.
2. La nota **siempre referencia** la factura que anula.
3. Una nota crédito **no se corrige con otra nota crédito** ni con una nota débito.

---

## 3. Requisito de denominación

**Fuente:** Resolución DIAN 000227 de 2025, art. 36, numeral 1.
**URL:** la misma de §2.

> 1. Estar denominada expresamente como nota débito o nota crédito de la factura electrónica de venta, según corresponda.

---

## 4. Si el documento que corriges es un documento soporte, no es nota crédito sino nota de ajuste

**Fuente:** Resolución DIAN 000227 de 2025, parágrafo del capítulo de notas de ajuste del documento equivalente.
**URL:** la misma de §2.

> PARÁGRAFO. La nota de ajuste será el mecanismo de anulación o corrección del documento equivalente electrónico, caso en el cual el número del documento anulado no podrá ser utilizado nuevamente. No podrán ser utilizadas notas de ajuste electrónicas para realizar ajustes entre ellas.

Uso en el artículo: distingue la nota crédito (factura electrónica de venta) de la nota de ajuste
(documento equivalente / documento soporte). Es un error frecuente llamar «nota crédito» a todo.

---

## 5. La DIAN da los servicios de generación gratis

**Fuente:** Decreto 1625 de 2016, artículo 1.6.1.4.16, tal como quedó con el artículo 9 del Decreto 442 de 2023.
**URL:** la misma de §1.

> La Unidad Administrativa Especial Dirección de Impuestos y Aduanas Nacionales (DIAN), dispondrá de manera gratuita los servicios informáticos electrónicos correspondientes, para facilitar la generación, transmisión, validación, entrega y recepción de la factura electrónica de venta y las notas débito, notas crédito y demás documentos electrónicos que hacen parte del sistema de facturación que señala el artículo 616-1 del Estatuto Tributario.

---

## 6. La secuencia obligatoria: validación primero, entrega después

**Fuente:** Oficio DIAN 974 de 2025 (Subdirección de Normativa y Doctrina), numeral 12.
**URL:** https://normograma.dian.gov.co/dian/compilacion/docs/oficio_dian_0974_2025.htm

> 12. Por otro lado, es claro que en virtud de lo dispuesto en el artículo 33 ibidem la nota crédito mediante la cual se anula la factura de venta es objeto de validación por parte de la DIAN, y una vez finalizado este procedimiento, el facturador debe proceder con la entrega al adquirente, para el efecto debe dar aplicación a lo que indica el inciso 2 del artículo 36 de la mencionada resolución [6] .

Del mismo oficio, numeral 11:

> 11. Respuesta: De conformidad con el inciso 1 del artículo 36 de la Resolución 000165 de 2023 es necesario que la nota crédito se incluya en el contenedor electrónico con el cumplimiento de todos los requisitos allí señalados.

---

## 7. Qué conductas del sistema de facturación son sancionables

**Fuente:** Oficio DIAN 974 de 2025, numeral 9 (y numeral 8 para el marco legal).
**URL:** la misma de §6.

> 8. En consecuencia, la aplicación de sanciones se supedita al marco legal contemplado para el efecto, tratándose del régimen sancionatorio aplicable al sistema de facturación este se encuentra dispuesto en los artículos 616-1 , 651 , 652 , 652-2 y 657 del Estatuto Tributario y solamente las conductas allí descritas pueden ser objeto de sanción.

> 9. En virtud de estas disposiciones, las conductas sancionables del sistema de facturación son: i) La no expedición de la factura de venta; ii) La expedición de la factura sin requisitos; iii) La no transmisión en debida forma de los documentos del sistema de facturación; iv) La expedición de los documentos que hacen parte del sistema de facturación sin los requisitos exigidos; y v) La no expedición de los documentos que hacen parte del sistema de facturación.

Y el límite, que es la parte más útil para el lector (numeral 10):

> 10. Así las cosas, los hechos relacionados con la obligación formal de expedir factura o documento equivalente, que no se tipifiquen dentro de las conductas señaladas previamente, no podrán ser objeto de sanción. En consecuencia, la expedición de la factura de venta con el cumplimiento de los requisitos, pero con errores relacionados con la identificación del adquirente de bienes y/o servicios, no hace parte de las conductas del sistema de facturación que son sancionables.

---

## 8. Identificadores

- **CUFE**: Código Único de Factura Electrónica, de la factura con validación previa.
- **CUDE**: Código Único de Documento Electrónico, identificador de las **notas crédito**, notas débito,
  documento equivalente electrónico y sus notas de ajuste.
  Fuente interna: `data/regulatory-facts.md`, fila CUDE → **Resolución 227 de 2025, num. 9**.

---

## 9. Cifras de contexto (para ejemplos aritméticos, no normativos)

- **IVA tarifa general 19 %** — Estatuto Tributario, artículo 468 (fila de `data/regulatory-facts.md`).
- **UVT 2026 = $52.374** — fila de `data/regulatory-facts.md` (Res. DIAN 000238 de 2025). Se usa solo si
  hace falta explicar un tope; en este artículo no se necesita.

Los ejemplos de la sección contable son aritmética sobre esos porcentajes, no normas: se dice que son
ejemplos, no se presentan como obligación.

---

## Datos que NO se publican

1. **«Desde enero de 2023 es obligatorio emitir notas crédito electrónicas»** — el texto vivo lo afirma y
   no se pudo respaldar con una norma que fije esa fecha para las notas crédito. La obligación se describe
   por el sistema (facturación electrónica + validación previa), sin fecha. Se retira del artículo.
2. **«No existe un plazo»** como afirmación absoluta: no se cita una norma que lo diga. Se escribe la
   secuencia obligatoria (generar → validar → entregar) y se evita el plazo en días. Si el lector necesita
   un plazo, la respuesta honesta es que depende del período de IVA en que se declare el ajuste, y eso
   este artículo no lo afirma.
3. **«El 6 % / tarifas de retención»** — no aplica a este tema.
4. **Pantallazos y rutas del portal MUISCA**: no se describen rutas de clics del portal porque no se
   verificaron en esta corrida; se describe el procedimiento normativo (generar, transmitir, validar,
   entregar), que es lo que la DIAN sí regula.
5. **Tabla de sanciones en pesos**: depende de la UVT y del caso; el artículo remite al régimen de los
   artículos 651, 652 y 652-2 ET sin inventar montos.
