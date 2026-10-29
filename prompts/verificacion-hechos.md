# Verificación de hechos — capa semántica (adversaria)

Estación 6b. Corre **después** de `scripts/hechos.py` (capa determinista) y **antes** de publicar.
La determinista persigue la cifra que no está en ninguna fuente. Esta persigue lo que aquella no
puede ver: **la cifra que está bien pero se interpretó mal.**

El caso que originó esta estación: un artículo afirmaba que «la UGPP paga el otro 50 % de los
primeros tres días». El número 50 % era correcto y estaba en la fuente. La conclusión era falsa —la
UGPP dice textualmente lo contrario—. Ningún control por substring detecta eso. Solo se detecta
**yendo a la fuente oficial y leyendo qué dice realmente**.

---

## 1. La regla que gobierna todo: verificar es refutar

El verificador **no confirma: intenta tumbar**. Su trabajo no es decir «esto suena bien», es buscar
la manera de demostrar que cada afirmación está mal.

- **Prohibido** dar por buena una afirmación porque suene plausible, porque sea lo que dice la
  mayoría de las webs, o porque aparezca en otro artículo del blog.
- **Prohibido** aprobar por no encontrar nada en contra. «No encontré nada» no es «está
  confirmado»: es **NO VERIFICABLE**, y eso también detiene la publicación.
- Si la fuente oficial contradice al artículo, gana **la fuente oficial**, sin importar cuántas
  webs digan lo contrario. Cuando muchas webs se equivocan igual, eso no es consenso: es la misma
  equivocación copiada.

**El verificador nunca es quien escribió el artículo.** Vienen de contextos distintos a propósito.
Un productor que revisa su propio texto tiene un sesgo que no se corrige pidiéndole cuidado.

---

## 2. Qué verificar, en orden de riesgo

| Riesgo | Qué mirar | Por qué |
|---|---|---|
| **1. Conclusión sobre una norma** | «la DIAN exige», «el empleador está obligado», «no aplica a» | Es donde el número está bien y la lectura está mal. El error más caro. |
| **2. Porcentaje o monto** | cada cifra del artículo | Un número cambiado pasa desapercibido y se cita durante años. |
| **3. Vigencia** | el año, la fecha de entrada en vigor, si rige hoy | Un dato correcto en 2024 puede estar derogado en 2026. |
| **4. Obligación o plazo** | quién debe hacer qué, desde cuándo, hasta cuándo | De aquí salen las sanciones del lector. |
| **5. Denominación oficial** | nombres de formularios, sistemas e instituciones | MUISCA (DIAN), no ATV/OFV. 110/210/300/350/490 son los formularios DIAN. |

---

## 3. Procedimiento, afirmación por afirmación

1. **Aislar la afirmación** y escribirla como una frase comprobable. «Los aportes a pensión son
   16 %» — no «el párrafo de la seguridad social».
2. **Ir a la fuente primaria.** En este orden: el texto legal (`funcionpublica.gov.co`, el Estatuto
   Tributario), la institución que administra el tema (DIAN, UGPP, Ministerio del Trabajo,
   Ministerio de Salud), y solo después una fuente secundaria. Una fuente secundaria **nunca**
   convierte una afirmación en verificada; a lo sumo la deja en duda.
3. **ABRIR LA FUENTE CON EL SCRIPT, NO CON LA MEMORIA.** Antes de escribir una sola cita:

   ```
   bin/py scripts/citas.py --fuente <URL> --grep "<palabra clave>"
   ```

   Eso imprime el texto REAL de la página, con acentos y puntuación originales. La
   `cita_textual` se copia de ahí, carácter por carácter. Si el `--grep` no encuentra nada,
   probá con una palabra más corta o leé la página completa sin filtro: puede que la fuente
   no diga lo que el borrador afirma, y eso es justamente lo que hay que descubrir.

   **Por qué es obligatorio.** El 28-10-2026 el artículo de exógena salió VERDE con 12 de 12
   afirmaciones `CONFIRMADO`. Al pasar esas 12 citas por la compuerta, ninguna existía en su
   fuente: eran paráfrasis que sonaban a cita. Una de ellas respaldaba un error —decía que la
   sanción baja al 70 % "dentro del término para responder el pliego", cuando el artículo 651
   del ET dice "dentro de los dos (2) meses siguientes a la fecha en que se notifique la
   sanción". Escribir citas de memoria no verifica nada: confirma lo que el borrador ya dice.

   El pipeline corre `scripts/citas.py --verificar` sobre tu archivo y **detiene la
   publicación** si una sola cita no aparece literalmente en su fuente.

4. **Leer qué dice realmente**, no qué se espera que diga. Citar la frase textual.
5. **Emitir veredicto con evidencia**:

   | Veredicto | Significado | Efecto |
   |---|---|---|
   | `CONFIRMADO` | La fuente primaria lo dice, y se cita textual | Pasa |
   | `MATIZADO` | La fuente dice algo distinto o más estrecho; el artículo exagera o generaliza | **Detiene** — hay que reescribir la frase |
   | `CONTRADICHO` | La fuente dice lo contrario | **Detiene** — error grave |
   | `NO_VERIFICABLE` | No se encontró fuente primaria | **Detiene** — o se encuentra la fuente, o se quita la afirmación del artículo |

6. **Registrar la fuente con URL y la frase textual citada.** Una verificación sin cita no es una
   verificación: es una opinión.

---

## 4. Trampas conocidas de este dominio

- **La pensión es 16 % = 12 % empleador + 4 % trabajador.** Medio internet presenta el 16 % como un
  único cargo, o confunde el reparto. La UGPP lo separa de forma textual.
- **La carga patronal nunca es una sola cifra.** Salud 8,5 % + pensión 12 % + ARL variable + caja de
  compensación 4 % + SENA 2 % + ICBF 3 %. Quien lo suma en un "25 %" está mal.
- **La exoneración del art. 114-1 ET cubre SENA, ICBF y salud del empleador** para trabajadores que
  devengan menos de 10 SMLMV. **No** cubre pensión, ARL ni caja de compensación.
- **El recargo nocturno es 35 %** (Ley 2466 de 2025, art. 168 C.S.T.), y la jornada nocturna arranca
  a las 7 p. m. No es 25 % ni desde las 9 p. m.
- **La reforma tributaria 2026 es un PROYECTO de ley, no una ley vigente.** No publicar sus tarifas
  como aprobadas; son propuestas en trámite.
- **El salario mínimo 2026 es transitorio** (Decreto 159 de 2026, con el Decreto 1469 suspendido por
  el Consejo de Estado). No publicarlo como cifra firme sin esa aclaración.
- **Alegra no vende lo mismo en cada país**: la lista de landings válidas de COL está en
  `data/productos_col.json`. En Colombia **no** existen `/colombia/erp/`, `/colombia/software-contable/`
  ni `/colombia/crm/` (404); `pos`, `contabilidad`, `facturacion-electronica`, `nomina-electronica`,
  `ia` y `punto-de-venta` sí. Antes de afirmar que un producto existe o no, comprobar la URL con una
  petición real.
- **Los dominios `.gov.co` bloquean con 403 si no se envía User-Agent de navegador.** Un 403 no es
  una URL inexistente: es un bloqueo. Un 404 sí es URL que no existe. No confundirlos.

---

## 5. Salida

Escribe `data/drafts/<tarea>_verificacion.json`:

```json
{
  "tarea_id": "...",
  "fecha": "ISO-8601",
  "verificador": "capa semántica (agente)",
  "afirmaciones": [
    {
      "afirmacion": "los aportes a pensión son 16 % (12 % empleador, 4 % trabajador)",
      "ubicacion": "sección «Cuánto se aporta»",
      "veredicto": "CONFIRMADO",
      "fuente_url": "https://www.ugpp.gov.co/",
      "cita_textual": "cotización a pensión: 12 % a cargo del empleador y 4 % a cargo del trabajador",
      "nota": "la UGPP separa el reparto; no presentarlo como un único 16 %"
    }
  ],
  "resumen": {"confirmadas": 0, "matizadas": 0, "contradichas": 0, "no_verificables": 0},
  "veredicto": "VERDE"
}
```

`veredicto` es **VERDE solo si no hay ninguna MATIZADO, CONTRADICHO ni NO_VERIFICABLE.**

**Además, y esto cierra el círculo:** toda afirmación confirmada se **agrega al archivo de
investigación** `data/investigacion/<tema>.md` con su cifra y su URL. Así el artículo siguiente
sobre el mismo tema ya nace con fuente, y la próxima corrida de la capa determinista no tiene que
volver a preguntarlo. **La fuente se acumula: cada verificación deja el sistema más barato que
antes.**

---

## 6. Qué hacer cuando algo no pasa

No se publica, y se avisa a #ie-col con el detalle. Después, una de tres:

1. **Reescribir la frase** para que diga lo que la fuente realmente dice (caso `MATIZADO`).
2. **Corregir el dato** (caso `CONTRADICHO`).
3. **Quitar la afirmación** o conseguir la fuente primaria (caso `NO_VERIFICABLE`).

Nunca: dejarla, suavizarla con un «según algunos», o atribuirla a una fuente secundaria para
poder publicar. Un artículo con una afirmación retirada es mejor que uno con una afirmación falsa.
