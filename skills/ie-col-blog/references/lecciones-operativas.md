# Lecciones operativas de IE COL

El *relato* de cada incidente: qué pasó, cuándo y por qué. **La regla operativa está
en `SKILL.md`; esto es el detalle para no volver a tropezar**, y vive acá porque el job
carga `SKILL.md` completo en cada corrida: cada párrafo de más encarece todas las
corridas siguientes.

### Nadie se entera si el pipeline no corre: el vigía
El pipeline sí avisa cuando deja un borrador (`notificar.py` en cada compuerta de `pipeline.py`).
Pero **ese aviso lo manda el propio pipeline**: si la corrida muere antes de llegar ahí, no hay
quien avise. Así estuvo el sistema **cuatro días sin producir** (09→13 de octubre de 2026) sin un
solo mensaje — el error quedó en el log del planificador y el único síntoma era la ausencia de
artículos, que es justo lo que nadie mira todos los días.

**Los jobs se crean con `--deliver local`**, así que su respuesta final —el reporte de 15 líneas que
pide cada prompt— se guarda en disco y no llega a ningún lado. Por eso:

- **`scripts/vigia.py`** (job `ie-col-vigia`, L-V 09:00, **sin modelo**): revisa corridas fallidas en
  las últimas 26 h, días sin piezas nuevas, radar vacío y fuentes caídas. Imprime **solo si hay
  problema** y avisa por el webhook. Patrón vigía: sin salida no manda mensaje, así que cuando llega
  un aviso significa algo.
- **`scripts/avisar.py`**: manda un texto libre a #ie-col. Todo job tiene que cerrar con
  `bin/py scripts/avisar.py --prefijo 'IE COL · <job>' "<reporte>"`, o su reporte se pierde.

Un job que falla en silencio es peor que no tener el job: se cree que está trabajando.

### El job dice «ok» y no produjo nada: la corrida que se pierde explorando
El 13-10-2026 una corrida de **37 minutos terminó en `ok` sin escribir una sola línea**. Lo que hizo:
reclamó **tres tareas** a la vez, nunca se decidió por ninguna, se fue a buscar ejemplos en artículos
vivos (volcó un post de 109 KB a JSON, escribió 30 scripts de inspección sueltos en `data/`), y quedó
releyendo el mismo archivo hasta que el **guardián de bucles de Hermes la cortó**:

```
Blocked read_file: this read-only call returned the same result 5 times.
```

El agente entonces **pidió ayuda** y cerró. El job quedó registrado como `ok`, porque la corrida no
falló: terminó. **Es la falla más difícil de ver de todas** — mirar solo las corridas `failed` no la
detecta.

Tres contramedidas, las tres puestas:
- **Una tarea, un reclamo.** Reclamar tres «por si acaso» es no decidir.
- **Prohibido explorar.** El sistema visual está en `prompts/sistema.md` y se lee una vez. No se va a
  buscar ejemplos al blog publicado ni al HTML de artículos vivos, y los temporales van a `tmp/`.
- **El vigía cruza «corrió» contra «dejó algo»:** si el productor corrió después de la última pieza y
  pasaron más de 3 horas, avisa. Sin eso, el silencio vuelve a parecer normal.

La causa de fondo es de tamaño: el prompt pesa **67.000 caracteres** porque el job carga la skill
completa, y la corrida llegó a **~150.000 tokens** con una compresión de contexto en el medio. Un
modelo al que se le reescribe la historia a mitad de camino pierde el hilo y se pone a divagar. **Si
vuelve a pasar, el arreglo es partir la producción en etapas** (investigar / redactar / verificar),
cada una como corrida aparte, en vez de pedirle siete pasos en una sola.

### La portada no puede ser siempre la misma foto
La plantilla de imagen **fijaba el sujeto** —«un empresario o empresaria latinoamericano de mediana
edad, con camisa clara y expresión seria, trabajando en una oficina moderna y luminosa con
escritorio, documentos y una computadora portátil abierta»— así que el tema cambiaba y la escena no:
**todas las portadas del blog salieron siendo la misma foto**. Dana lo vio en «Lo más reciente»:
tres artículos distintos, tres veces el mismo hombre barbudo frente a una laptop. Medido con huella
perceptual, distancias de 0,25 a 0,35 entre todas: no eran idénticas, eran variaciones del mismo
arquetipo, que a la vista es lo mismo.

**El sujeto no se prescribe: se deriva del tema.** Ahora `imagen.py` recibe `--escena` (qué se ve,
leído del artículo) y arma el prompt con tres cosas: la plantilla obligatoria de la owner, las
reglas de estilo (hiperrealista, sin caricaturas, sin texto ni logos) y las **reglas de variedad**
—cinco enfoques posibles: una persona trabajando; dos personas revisando algo juntas; solo las manos
y el objeto; el lugar sin nadie; un detalle del objeto— variando también quién aparece y el lugar.

Además `data/imagenes_usadas.json` guarda las escenas ya publicadas y el prompt las **nombra como
prohibidas**. Un «no te repitas» genérico no alcanza: el modelo necesita saber qué no repetir.

**Sin `--escena` el script avisa** («esta portada puede parecerse a las anteriores») pero no falla:
generar una imagen genérica es mejor que no tener portada.

### El cliente de WordPress no lanza excepciones: hay que mirar el código
`WordPress._req` y `get_post` **nunca levantan excepción**: devuelven una tupla `(codigo, cuerpo)`, y
`_req` ya antepone `/wp-json/wp/v2` a la ruta. Dos formas de romperse en silencio, ambas vividas:

- Envolver la llamada en `try/except` **no protege nada**: el 404 no se levanta, así que el `except`
  nunca corre y el script informa «✓ actualizado» sin haber cambiado un solo campo. Pasó el
  13-10-2026 al cambiar la palabra clave del borrador 231184: el script dijo que había actualizado
  el slug, el título y el cuerpo, y en WordPress no había cambiado nada.
- Pasar la ruta completa (`/wp-json/wp/v2/posts/231184`) la duplica → 404 silencioso. Va `/posts/231184`.

**Regla: comprobar el código, y releer después.** Un `200` en la respuesta no prueba el cambio; la
prueba es volver a leer el campo desde el sitio y compararlo. Todo script que escriba en WordPress
tiene que terminar releyendo.

### El artículo NO cabe en una sola respuesta del modelo
Un borrador pesa entre 25.000 y 38.000 caracteres. Si el productor lo escribe de una sola vez, el
modelo **se corta a la mitad** y la corrida muere sin guardar nada:

```
Job 'ie-col-producir' failed: The model's reply was cut off before it finished
(it hit its output length limit). Nothing was changed.
```

Pasó el 13-10-2026 y costó cuatro días sin artículos producidos, porque el error se ve recién en el
log del planificador: el job simplemente no deja borrador y nada avisa a Dana.

**Regla: escribir el borrador en tandas.** Primero el esqueleto del JSON con los primeros dos bloques,
y después dos o tres secciones por llamada, verificando que el archivo siga siendo JSON válido después
de cada una. Lo mismo vale para `task_XXX_verificacion.json`, que también pasa los 20.000 caracteres.

### Concurrencia: dos productores pueden escribir el mismo artículo
El planificador **recupera corridas perdidas** (`cron.catch_up_missed: true`), así que un job puede
arrancar a cualquier hora del día, no solo en su horario. Combinado con una corrida manual, eso
produce **dos borradores del mismo tema** en WordPress (vistos: posts 231182 y 231184, misma tarea
`col-cola1-003`, 9 minutos de diferencia) — que después compiten entre sí en Google: canibalización.

**Regla: reclamar la tarea antes de escribirla.** `scripts/reclamar.py --ver <task_id>` devuelve 0 si
quedó reclamada por este proceso y 1 si ya la tiene otro; el productor debe elegir la siguiente del
plan. El reclamo vive en `data/reclamos/<task_id>.json` y **vence solo a las 6 horas**, para que un
productor que murió a mitad de camino no condele la tarea para siempre. Se libera con `--liberar`.

Marcar la tarea como hecha *después* de publicar no alcanza: entre que dos productores eligen la
misma tarea y el primero publica pasan 10-15 minutos, y en esa ventana el segundo también la elige.

### La palabra clave se elige con datos, no por lo que suena bien
El caso que lo enseñó vino del despliegue DOM: «condonación de cargas sociales» suena más correcto
—era el término oficial de la administración— pero en el país **no tenía volumen de búsqueda**; lo
que la gente escribía era otra variante (10/mes, y 30/mes con el año). Escribir 2.500 palabras detrás
de una frase que nadie busca es trabajo perdido, y no se nota hasta meses después. La regla se
traslada igual a Colombia: **el término oficial no es el término buscado.**

**Antes de escribir, validar la frase**: Ahrefs (por el MCP, 484 unidades por consulta de términos)
para el volumen, y GSC (`scripts/gsc.py --consulta <texto>`) para ver si el blog ya rankea por algo
parecido. Si Ahrefs no devuelve la frase, la frase no existe para el buscador.

### El peso de la fuente NO es el impacto en el negocio
Una consulta pública de la DIAN pesa 10/10 como fuente y **no cambia ninguna obligación**: es un
borrador que quizá nunca salga. Una medida con plazo que condona o reduce lo que el lector paga
pesa 9/10 y es plata que el lector puede ahorrar con fecha límite. Ordenar por peso ponía las
consultas públicas por encima de lo que toca el bolsillo —el peor orden posible—. Ahora la urgencia
de la Cola 1 sale de un puntaje de **impacto**: suma si caduca (`con_plazo`) y si toca el bolsillo
(condonación, multas, intereses, salarios, impuestos), y **resta 4 si es proyecto o consulta** porque
todavía no obliga a nadie.

### El radar es diario; el plan tiene que serlo también
El radar corre L-V 07:00 y escribe `data/radar_latest.json`, pero el plan se regeneraba **solo los
lunes**. Medido: de 5 novedades frescas del radar, **0 habían llegado al plan**. Una norma detectada
un martes esperaba una semana, y las que tienen plazo se enfriaban. `ie-col-plan` ahora es **L-V
07:30**, media hora después del radar: **07:00 radar → 07:30 plan → 08:00 producir**.

### Despliegue en el VPS
`deploy/DEPLOY.md` (guía completa) y `deploy/bootstrap.sh` (idempotente). El pipeline es **Python
stdlib puro**: no hay nada que instalar con `pip`. Solo necesita `curl`, `openssl`, `git` y Hermes.

**Antes de migrar, correr `bin/py scripts/pre_vuelo.py`.** Verifica lo que rompe una migración y no
se nota hasta que falla allá: que ningún script importe algo que haya que instalar con `pip`, que no
queden rutas de Windows clavadas, que el kit de despliegue esté completo y que los **6** jobs estén
definidos. Tiene que terminar en «PAQUETE LISTO PARA MIGRAR».

Trampas que costaron tiempo y que hay que respetar al portar:

- **`bin/py` existe porque `python` y `python3` no son lo mismo en cada sistema.** Linux suele traer
  solo `python3`; Windows solo `python`. Los prompts invocan `bin/py` y no el binario directo.
  **Y no alcanza con `command -v`**: en Windows `python3` existe como alias falso de la Microsoft
  Store —está en el PATH y falla al ejecutarse—, así que hay que **probarlo** (`-c "import sys"`).
- **Nunca `source` del `.env`.** Las Application Passwords de WordPress vienen como 6 grupos de 4
  caracteres **separados por espacios**: `source` intenta ejecutar el segundo grupo como comando y
  el script muere con «command not found». Se lee clave por clave con `sed`.
- **No exportar `IE_COL_HOME` desde el shell.** En Windows/MSYS `pwd` devuelve `/c/Users/...` y el
  Python nativo no traduce esa ruta. Cada script resuelve su ruta desde su propio archivo, que es
  más confiable. La variable es solo una anulación manual, y en Linux sí sirve.
- **Los horarios se mueven con la zona del host.** Al migrar hay que fijar la zona
  (`timedatectl set-timezone`) **y revisar cada `Next run`** con `hermes cron list`. Es el error más
  silencioso del despliegue: nada se toca y todo cambia de hora.
- **No dejar los jobs activos en los dos lados.** PC y VPS corriendo el mismo cron producen dos
  borradores del mismo tema. Al migrar, `hermes cron pause <job_id>` en la PC.
- **`MCP_IE_CRI_*` ya no es un requisito.** El `bootstrap.sh` viejo lo exigía por error: el pipeline
  entra por REST y las abilities se ejecutan por REST con la Application Password.

### GSC no podía crear tareas: `continue` antes de la señal (2026-10-22)
En `decidir.py` la señal de GSC se calculaba **después** de `if not razones: continue`. Consecuencia:
GSC solo enriquecía tareas que ya existían por otra señal — **nunca podía originar una**. Mientras
la señal falsa de nomenclatura inflaba la Cola 2, el hueco no se notaba; al corregirla, la Cola 2
quedó en **0 ACTUALIZAR** y ahí salió a la luz.

El comentario del propio script ya describía el diseño correcto («la prioridad de una actualización
sale de las impresiones que se pueden recuperar»), pero el código no lo implementaba. **Lección:**
cuando una señal está documentada como criterio de decisión, verificar que esté *antes* de cualquier
`continue`, no solo que se lea. Corregido: potencial ≥ 80 clics/mes recuperables ⇒ ACTUALIZAR
(ALTA desde 250). Con eso la Cola 2 pasó de 0 a **79 tareas** con evidencia medida.

### `decidir.py` escribía el plan sin atomicidad
Volcaba directo sobre `data/plan_editorial.json`. Dos corridas solapadas (una lenta de ~4 min) o
una edición manual en paralelo pueden dejar el archivo truncado o pisar trabajo reciente. Ahora
escribe a `.tmp`, hace `fsync` y `os.replace`. Si una corrida tarda, **no relanzarla**: esperar el
notify. Un plan de 10 KB en vez de 88 KB es la señal de que la corrida se cortó, no de que no había
tareas.

### La señal `nomenclatura_obsoleta` fabricaba tareas URGENTE falsas (2026-10-22)
`decidir.py` heredó de DOM una lista de «nomenclatura obsoleta» que incluía los formularios
**oficiales vigentes de otro país**, y con eso fabricaba tareas acusando de obsoleto contenido que
está bien, y el texto falso se colaba en `razones` → el aviso de Google Chat repetía la premisa
equivocada. **Lección:** los patrones de «nomenclatura de otro país» solo deben listar nombres
EXTRANJEROS: `D-101`, `D-150` (Centroamérica), `IR-1`, `IR-2`, `IR-17`, `IT-1`, `IT-2` (República
Dominicana), `ATV` (Perú). Los formularios COL válidos son **110, 210, 300, 350 y 490** (portal
MUISCA de la DIAN) y la planilla **PILA** — jamás marcarlos obsoletos. La lista autoritativa está en
`qa.py` (`FORMULARIOS_CO`) y en `regulatory-facts.md`; `decidir.py` debe coincidir con ellas.

### Cifras «correctas antes, derogadas hoy» no las pilla el determinista
La capa determinista (`hechos.py`) persigue la cifra que **no está en ninguna fuente**. Pero el
artículo vivo podía tener tasas que SÍ estaban en una fuente —solo que en la versión vieja de la
norma. La ley modificadora las cambió y el determinista no podía verlo: solo la capa semántica,
yendo al PDF de la ley y leyendo el articulado, las destapa. **Lección:** cuando una tarea es de
«actualización normativa», hay que descargar la norma modificadora y releer el articulado, no solo
el texto que ya existe en el corpus.

**Caso COL activo (2026):** la reforma tributaria 2026 es **proyecto de ley, NO vigente**. Un
artículo no puede presentar sus cifras como si ya aplicaran, ni el determinista las tiene en
`regulatory-facts.md` (que registra la norma vigente). Antes de escribir cualquier cambio
tributario, confirmar su estado (vigente / proyecto / derogado) contra la fuente primaria y
reflejarlo en `regulatory-facts.md`.


### El QA aprobaba artículos planos: faltaba el sistema visual
El QA daba VERDE a artículos cuyos "componentes" eran `div` con `border-left` y nada más.
El HTML pasaba todos los conteos de bloques —pero al leerse en el navegador era un texto corrido
con una raya de color al lado, sin la caja con cabecera navy ni la rejilla de tarjetas que tienen
los artículos IE COL. **Lección:** un componente no es su marcador, es su estructura.
`qa.py::es_caja_rica()` ahora exige cabecera con degradado navy **y** `display:grid` dentro de la
respuesta rápida, y pide al menos un bloque de fórmula, pasos o checklist. El HTML exacto de los
componentes está en `references/componentes-visuales.md` — se copia de ahí, no se improvisa.

La paleta es la de COL (`#18283f`, `#00d6bc`, `#e5eded`, `#a8e62e`), **nunca la de otro país**:
usar los colores de DOM o CRI delataría el artículo como copiado de otro país.
