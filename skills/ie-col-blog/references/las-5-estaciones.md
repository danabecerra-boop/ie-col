# Las 5 estaciones (IE COL)

> Sección 2 de `SKILL.md`. Vive aparte porque el job inyecta `SKILL.md` completo en cada
> corrida: aquí está el detalle de cada estación, y en `SKILL.md` queda el resumen y el enlace.

### Estación 1 — Radar
Recorre `data/fuentes.yaml` (RSS o scraping), filtra novedades de las últimas **48 h** (lunes) o
**72 h** (jueves), descarta ruido según `prompts/radar.md` y escribe `data/radar_latest.json` con
`{fuente, titulo, url, fecha, contenido_corto, peso, es_normativa}`. Anexa a
`data/radar_history.jsonl`. Si una fuente falla, se registra y se continúa.

### Estación 2 — Selección (radar triple)
Construye 3 colas y las prioriza con §3:
- **Cola 1 Normativa** — novedades del radar por urgencia.
- **Cola 2 Actualización** — (a) artículos con caída ≥ 3 posiciones; (b) artículos que mencionen
  conceptos gatillados por la Cola 1; **(c) artículos que citen un formulario de otro país (D-101, D-150, IR-1, IT-1, ATV)**.
- **Cola 3 Gaps** — keywords COL sin artículo + queries de GSC con impresiones sin top 10.

Salida: `data/plan_editorial.json` con 1-3 tareas. Capacidad: **máx. 6 piezas/semana**.

### Estación 3 — Producción
Carga `prompts/sistema.md` **completo** y antepone las skills en el orden de §5.
Genera el borrador con **todo** el HTML del estándar: wrapper CSS + componentes + FAQs + schema.
- `nuevo_articulo` → genera desde el brief.
- `actualizar` → lee el artículo actual y actualiza cifras, formularios y enlaces; preserva el slug
  salvo cambio de keyword.

Salida: `data/drafts/task_XXX.json` (formato JSON de §9 del PROMPT MAESTRO).

### Estación 4 — QA
`scripts/qa.py`, disparado por `pipeline.py`. Automatiza **20 pruebas críticas y 13 importantes**
(ver `prompts/qa.md`). El semáforo lo **calcula el código**, no lo declara el productor: el LLM se
autoevalúa de más y ya pasó (declaró VERDE con dos ítems importantes fallando).

- 🔴 crítico falla → **NO publica**, notifica y para.
- 🟡 importante falla → publica draft con el aviso.
- 🟢 todo limpio → publica draft.

Antes del QA, `scripts/cerrar_draft.py` aplica los dos remates que el productor suele olvidar:
el bloque `related` de interlinks y el schema FAQPage.

Salida: `data/drafts/task_XXX_qa.json`.

### Estación 5 — Publicación
`scripts/wp_publish.py`, disparado por `pipeline.py`.

1. **Genera la imagen destacada** por el **Gateway de IA de Alegra** con
   `bin/py scripts/imagen.py --tema "<tema real del artículo>" --escena "<qué se ve>" --salida data/img-<slug>.png`.
   El script **arma el prompt obligatorio solo** (plantilla de §8.1), así que la regla se cumple
   por construcción en vez de depender de que alguien se acuerde. `--comprobar` verifica la
   configuración. **La llave ya está resuelta**: el agente habla con el mismo gateway para sus
   modelos, así que vive en `custom_providers` del `config.yaml` de Hermes y `scripts/imagen.py`
   la lee de ahí como respaldo. Orden de búsqueda: **`.env` del proyecto** (portable, es el que
   viaja al VPS) → variable de entorno → `config.yaml` de Hermes. En el VPS hay que ponerla en el
   `.env`, porque ese respaldo no existe allá.
   El gateway da 3:2 (1536×1024) y el script **recorta al centro a 16:9 y reduce a 1024×576** en
   Python puro, sin Pillow, para que corra en el VPS. Recorte, no estirado: estirar deforma a las
   personas. **Mírala antes de subirla** — subir sin mirar fue el error que dejó una imagen de
   estilo ilustración en el artículo de incapacidades; si no pasa, se corrige editándola
   (`--editar-de … --cambio …`), no generando otra desde cero.
2. **Sube la imagen** a `/wp/v2/media` y asigna el **alt con la keyword**.
3. Crea el post con el estado que decida el pipeline: **`draft`** por defecto, **`publish`** solo
   si pasaron las tres compuertas y el semáforo está dentro de `IE_COL_AUTOPUBLICAR_HASTA`.
4. **Lee de vuelta**: status, slug y `featured_media`.
5. **Escribe Rank Math completo** dentro de `create-post`/`update-post` (Colombia no tiene
   `/rankmath/v1/updateMeta`): título SEO, meta descripción, focus keyword, canonical y el **schema
   dual** (BlogPosting primario + FAQPage por `ewpa/update-rankmath-schema`). Nada queda para pegado manual.
6. Re-sincroniza el extracto con la meta descripción.
7. Registra en `data/estado.json`.
8. **Espera 45 s y verifica de verdad** (`scripts/verificar.py`) — una escritura puede revertirse.
9. Notifica a #ie-col.

### Estación 6 — Verificación de HECHOS
`scripts/hechos.py`, disparado por `pipeline.py` **antes** de publicar.

`qa.py` valida la **forma** (keyword, voz, orden de cierre, enlaces). Esto valida el **dato**, que
es otra cosa: un artículo puede pasar 23/23 en verde con una cifra inventada.

Extrae del artículo toda afirmación comprobable —porcentajes, montos en $, decretos, leyes,
artículos y factores— y la busca en los archivos que son fuente de verdad:
`data/regulatory-facts.md`, `data/fuentes.yaml` y `data/investigacion/<tema>.md`. Lo que no
aparece, se marca. **Compuerta**: una sola afirmación sin respaldo **detiene la publicación** y
avisa a #ie-col. La única salida es autorizarla con `excepcion_hechos` y su motivo.

Reglas aprendidas al construirlo, porque cada una producía falsas alarmas y un verificador que
grita en falso termina ignorándose:

- **Exigir dígito detrás de «Decreto»/«Ley»/«Resolución».** Si no, captura la prosa («el decreto
  contempla», «el decreto antes») y el informe se llena de basura.
- **Unificar el separador decimal y de miles** (`$52.374` = `$52374`; `$1.750.905` = `$1750905`).
- **Quitar «N.°»/«N°»/«No.»** para que «Decreto N.° 45303» empareje con «Decreto 45303».
- **Singularizar** los términos legales: el artículo dice «artículos 79 y 236» y la fuente
  «artículo 79».
- **Separar los cierres de bloque (`</td>`, `</p>`, `<br>`) con un marcador** antes de quitar las
  etiquetas. Sin eso las celdas de una tabla quedan pegadas y el encabezado «2026» se reporta
  como la cifra «2026 %», que no existe en ninguna parte.

**La consecuencia más importante**: lo que este verificador destapa no es que una cifra esté mal,
sino que **no se puede comprobar**. Su primera corrida sobre el artículo de salario mínimo reveló
44 de 69 afirmaciones sin fuente en los archivos del proyecto. Para cerrarlo, cada artículo debe
`data/investigacion/` con **todas** las cifras que usa y la URL oficial de cada
una; y el artículo se escribe **desde** ese archivo, no al revés.

### Estación 6b — Verificación semántica (adversaria, la hace el agente)
`prompts/verificacion-hechos.md`. Corre **después** de `hechos.py` y **antes** de publicar, y la
produce el agente, no un script: necesita criterio y salir a la web.

Cubre lo que la capa determinista no puede ver: **la cifra correcta con la conclusión equivocada**
—el caso real donde el dato estaba bien y la lectura estaba mal—.
Ningún control por substring detecta eso.

La regla que la gobierna: **verificar es refutar.** El verificador no confirma, intenta tumbar; y
**nunca es quien escribió el artículo**. «No encontré nada en contra» no es «está confirmado»: es
`NO_VERIFICABLE`, y también detiene la publicación. Escribe
`data/drafts/<tarea>_verificacion.json` con un veredicto por afirmación —`CONFIRMADO`, `MATIZADO`,
`CONTRADICHO`, `NO_VERIFICABLE`— y la cita textual con su URL. **Solo `CONFIRMADO` publica.**

**Compuerta 3**: si ese archivo no existe, el pipeline **no publica**. El corte entre lo
determinista y lo semántico es explícito con `pipeline.py --tarea X --hasta-qa`: corre cerrar + QA
+ hechos, se detiene y le dice al agente qué falta. Después, `pipeline.py --tarea X` publica.

**Toda afirmación confirmada se agrega al archivo de investigación** con su URL: el artículo
siguiente sobre el mismo tema nace con fuente y la verificación se vuelve más barata cada vez.

#### Primera corrida real (heredada del despliegue DOM) — y lo que encontró

Se estrenó sobre un refresh de un artículo de liquidación: **24 afirmaciones, 24 CONFIRMADO,
las 24 con fuente_url y cita textual.** La capa determinista, por su lado: 22 afirmaciones, 22 con
respaldo, 0 sin respaldo. La compuerta deja pasar lo bueno y **eso también hay que medirlo**: una
compuerta que nunca deja pasar nada no es una compuerta, es un muro.

Pero el valor real no salió del borrador nuevo: salió del artículo **ya publicado**, donde el
verificador encontró **varios problemas de dato** que llevaban meses en vivo. Los tres patrones:

| En el artículo vivo | Qué pasaba |
|---|---|
| Plazo atribuido a una fuente judicial | No existía el fallo que fijara ese plazo. Se atribuía a una fuente judicial una cifra sin respaldo. |
| «el trabajador tiene hasta 3 años para reclamar» | **Contradicho**: el plazo real de prescripción de los derechos laborales es otro (verificar contra `regulatory-facts.md`). |
| Tabla de multas «por tamaño de empresa» | No verificable contra el artículo que la sustentaba. Se reemplazó por el rango real. |

Más: un porcentaje de fondo de cesantías presentado sin norma, un «factor oficial» inventado como
norma, un monto exento sin base legal, y una mención a un **producto de Alegra que no existe en el
país**. Y el artículo usaba **voseo** («si tenés un negocio… debés saber»), que la línea editorial
prohíbe.

**La lección**: el contenido que más necesita verificación es el que **ya está publicado**. Un
artículo vivo con una cifra falsa hace daño todos los días y nadie lo revisa porque «ya está
hecho». Verificar solo lo nuevo deja el pasivo intacto.

**⚠️ Formato de números: las comas y los puntos conviven.** `regulatory-facts.md` escribe
`$1.750.905` (punto de miles) y los artículos vivos pueden escribir `$1750905` o con otra
convención. Cualquier comparación tiene que normalizar los dos, o reporta como «no encontrado» algo
que sí está — el verificador se equivoca y la cifra mala sobrevive.

### GSC: NO estaba «sin conectar» — estaba mal diagnosticado

Durante toda la sesión se dijo que «GSC no está conectado» porque Rank Math devolvía
`connected: false` y Ahrefs `No GSC data available`. **Eso solo probaba que ninguno de los dos
tenía activada SU integración.** El acceso directo a la API existía desde antes:

- **Service account** `gsc-ga4-joan-bocanegra@seo-growth-automations-claude.iam.gserviceaccount.com`
  (el mismo JSON que GA4, `~/ga4-credentials.json`), con permiso `siteRestrictedUser` sobre
  `blog.alegra.com`, `sc-domain:alegra.com` y `sc-domain:siemprealdia.co`.
- La **Search Console API ya estaba habilitada**. No hubo que habilitar nada ni cambiar permisos.
- `scripts/gsc.py` la consume **sin OAuth interactivo y sin navegador**, firmando el JWT con
  `openssl` (no hacen falta `google-auth` ni `cryptography`) — o sea, sirve tal cual en el VPS.
- El token se cachea en `data/.gsc_token.json` hasta que expira.

**Lección de método**: «una herramienta dice que no hay datos» ≠ «no hay datos». Antes de declarar
un bloqueo, comprobar la fuente directa.

#### Lo que revelaron los datos (28 días, /colombia/)

| | Impresiones | Clics | CTR |
|---|---|---|---|
| URLs canónicas | 485.490 | 3.602 | **0,74 %** |
| URLs **con ancla** | 189.398 | 9 | **0,00 %** |
| **Total** | **674.888** | **3.611** | **0,54 %** |

Dos hallazgos que cambian la estrategia:

1. **El 28 % de las impresiones viene de URLs con ancla** (`#Preguntas_frecuentes...`,
   `#Tabla_de_salarios...`) y produce el 0,25 % de los clics. GSC devuelve la misma página una vez
   por ancla: **sin agrupar por URL canónica, cualquier informe de páginas suma mal.** El script
   agrupa y reporta las anclas aparte.
2. **El problema del blog no es producir más: es convertir las ~675.000 impresiones que ya tiene.**
   Todas las páginas principales están en posición 4-7 con CTR de 0,1-2,4 %. Casos extremos:
   `analisis-vertical-y-horizontal` con **48.755 impresiones en posición 1,8 y 0,10 % de CTR**, y
   `pasivos-corriente-y-no-corriente` con 22.570 impresiones en posición 4,1 y 0,19 %.

**Consecuencia para la priorización**: la Cola 2 (actualizar lo que ya rankea) vale mucho más que
la Cola 3 (artículos nuevos), y hasta ahora el plan las trataba como comparables.

#### Y casi todas las caídas son la misma cosa

En el período comparado, prácticamente **todas** las páginas perdieron clics con el mismo patrón:
**bajaron las impresiones, no el CTR, y la posición casi no se movió** (p. ej. salario mínimo:
pos 5,7→5,7, impresiones −12.686). Cuando todas las páginas caen a la vez sin moverse de posición,
el sospechoso no es el contenido de cada artículo: es un cambio en la SERP que se lleva las
impresiones. `declives()` ahora **distingue «perdió visibilidad» de «bajó el CTR»** en el informe,
porque son dos diagnósticos opuestos — y uno pide reescribir el título mientras el otro pide pelear
por posición.

Esa distinción quedó como **hipótesis**, no como conclusión: para confirmarla hay que mirar las
consultas de esas páginas y ver si perdieron consultas o solo impresiones por consulta.

### Cola 1 — novedades normativas (el radar, por fin conectado)

`decidir.py → cola1_normativa()`. Convierte las novedades del radar en tareas del plan.

**Sin esto el radar escribe `data/radar_latest.json` y nadie lo lee**: detecta la novedad, la deja
en un archivo y no pasa nada. Cubrir novedades era el objetivo declarado y no estaba conectado —
un flujo que produce un archivo que ningún consumidor lee no es un flujo, es un registro.

- Filtra `es_normativa` con peso ≥ 5 (una novedad de prensa vale menos que una de DIAN).
- **Decide la acción:** si ya existe un artículo del blog del tema → `ACTUALIZAR`; si no → `CREAR`.
  Actualizar lo que ya rankea es además lo que pide el dato de GSC.
- **Urgencia por peso de la fuente:** ≥ 9 → `URGENTE`; 5-8 → `ALTA`. No es una corazonada.
- **Marca los plazos** (`con_plazo`): si la novedad menciona un vencimiento, la tarea avisa que hay
  que **verificar la fecha en la fuente oficial** antes de publicar. No se inventa la fecha.
- **Va PRIMERO en el orden** (peso `-2` en `cola_r`, antes de la Cola 0): una novedad normativa
  tiene ventana de vigencia y pierde valor al envejecer, mientras que una instrucción de SEO
  espera. Las dos importan; la que caduca va antes.

**⚠️ El emparejamiento por palabras es peligroso y hay que afinarlo.** Buscar si ya existe un
artículo del tema comparando palabras del título contra los slugs produce falsos positivos: la
novedad «impuesto de 15 % por ganancias» emparejó con `control-de-cuentas-por-pagar` solo por
«pagar». Eso convierte un artículo nuevo en una actualización **del artículo equivocado**, que es
peor que no emparejar. Regla: exigir **3 coincidencias, o 2 si una es un término específico
(≥ 7 letras)**.

**⚠️ Los slugs se generan transliterando primero.** Quitar todo lo que no sea `[a-z0-9]` convierte
«pública» en «p-blica». Hay que normalizar los acentos a ASCII antes de slugificar.

### Cola 0 — el plan de paretos del equipo de SEO

El equipo de SEO de Alegra entrega periódicamente un Excel —el **plan de paretos**— con las URLs
del blog que hay que abordar para recuperar contenido que está cayendo. **Es una instrucción del
equipo, no una sugerencia**, y entra al pipeline con la prioridad más alta.

**Cómo encaja sin desarmar nada.** El contrato entre estaciones es `data/plan_editorial.json`:
producción, QA, hechos, verificación y publicación leen ese archivo y no saben de dónde salió la
tarea. Así que el Excel es **un origen de tareas más**:

```
data/paretos/*.xlsx ──▶ scripts/paretos.py ──▶ data/plan_paretos.json
                                                      │
                                          decidir.py fusiona como Cola 0
                                                      ▼
                                          data/plan_editorial.json
                                                      │
                        (el resto de las estaciones no cambia: siguen leyendo el plan)
```

**Se suelta el archivo en `data/paretos/` y ya.** El job `ie-col-plan` del lunes corre
`paretos.py` y toma el más reciente. Ver `data/paretos/LEEME.md`.

Lo que hay que respetar al tocar esto:

- **La prioridad del equipo manda.** `CRÍTICA` de SEO → `URGENTE` en el pipeline, y la Cola 0 se
  ordena **antes** que normativa, actualización y gaps (peso `-1` en `cola_r`).
- **El brief del equipo es una ENTRADA, no una orden que pise la línea editorial.** Se adjunta a
  la tarea y el productor lo respeta, pero el QA del pipeline sigue mandando: voz «Tú», keyword
  exacta en los 6 lugares, fuentes al final. Si el title propuesto por SEO rompe las reglas, gana
  la regla y se resuelve — no se publica algo que rompa la línea editorial.
- **Nada salta las compuertas.** Las tareas del Excel recorren el mismo camino: borrador → QA →
  hechos → verificación semántica → estado final. **No hay vía rápida por venir de SEO**: ninguna
  pieza se salta una compuerta por estar en el plan de paretos, y el umbral de autopublicación se
  aplica igual a todas.
- **Se lee por nombre de columna, nunca por posición.** Los equipos renombran pestañas y cada país
  cambia columnas; un lector que dependa del orden se rompe al primer archivo nuevo. Y las
  pestañas se buscan por nombre aproximado, sin tildes ni mayúsculas.
- **Un archivo incompleto no tumba la corrida**: si falta una pestaña, se sigue con las demás y se
  reporta.
- **Todo queda auditable**: la tarea guarda prioridad, urgencia, owner, timing, contexto y archivo
  de origen. Cuando alguien pregunte por qué se tocó una URL, la respuesta está en el plan.

**El workbook no es solo una lista de URLs, y cada país trae el suyo.** El de Colombia y el de
República Dominicana **no comparten ninguna pestaña** (7 vs 9): se detecta la estructura por los nombres
de las pestañas y se leen por **NOMBRE DE COLUMNA**, nunca por posición. Los equipos renombran y cada
país cambia de columnas; un lector que dependa del orden se rompe al primer archivo nuevo.

El de **Colombia** trae 7 pestañas, y las que importan son (detalle exacto en `scripts/paretos.py`,
rama `estructura_col`):

| Grupo de pestaña (detectado por subcadena) | Qué aporta |
|---|---|
| `plan de accion` / `accion por url` | **El backlog ordenado**: `url completa`, `prioridad`, `urgencia`, `accion especifica`, `owner`, `timing`, `contexto` |
| `brief` (`Brief x Clusters`) | El brief por URL: `rol`, `intencion principal`, `queries core`, `title/meta/h1/h2 propuestos`, `cta`, `schema` |
| `tabla maestra` / `clasificacion` | `slug` y `url completa` para mapear cada URL a su slug |
| `glosario` | Migraciones de glosario: `url glosario`, `url destino`, `oleada`, `prioridad migracion` |

**El orden lo pone el equipo: no se recalcula.** `Orden de ejecución` se traduce a urgencia por
bandas (primer tercio → `URGENTE`, segundo → `ALTA`, resto → `MEDIA`) y nada más. Si SEO puso una
URL primera, es primera.

**⚠️ Las fechas del `Calendario_temporal` NO son vencimientos.** La columna se llama «Fecha límite
real» y trae fechas ya pasadas (junio y julio de 2026 sobre un archivo que hoy es de octubre),
pero **el equipo aclaró que no hay que considerarlas**: es **backlog que quedó pendiente de
ejecutar, no trabajo atrasado**. Por eso:

- Se leen y se guardan como **contexto** (`fecha_limite`, con `fecha_limite_es_vencimiento: False`).
- **Jamás entran en el cálculo de urgencia**, que sale del orden y de nada más.
- En el informe se etiquetan **«Ventana de referencia del plan original (no vinculante)»**.
- No se debe marcar ninguna tarea como vencida ni reportar el plan como atrasado por esas fechas.

Un plan que se lee como «atrasado» cuando en realidad es «pendiente» lleva a producir con prisa
lo que hay que producir con cuidado.

**`Qué NO tocar` es el campo más importante del anexo.** Sin él, un refresh agresivo tumba justo lo
que el equipo quiere proteger: una URL en posición 6 con 53.000 impresiones se empuja, no se
reconstruye. Viaja en la tarea y en las razones del plan para que el productor lo vea.

**Los enlaces y puentes del equipo se adjuntan a la tarea de su URL** (`enlaces_a_insertar`), no
como tareas sueltas: cuando se toca esa URL, se aplican. Así el refresh los inserta en el mismo
paso en vez de dejar trabajo huérfano.

**La canibalización es otra cosa.** No se resuelve escribiendo: se resuelve **decidiendo cuál URL
se queda**. Entra al plan con `accion: CONSOLIDAR` y `urgencia: URGENTE`, con la URL primaria, la
secundaria y la decisión del equipo.

### Que se entere si el pipeline no corre
El pipeline avisa cuando deja un borrador, pero **si la corrida muere antes no avisa nadie**.
Por eso existen `scripts/vigia.py` (job `ie-col-vigia`, L-V 09:00, **sin modelo**) y
`scripts/avisar.py`. **Todo job cierra con**
`bin/py scripts/avisar.py --prefijo 'IE COL · <job>' "<reporte>"`.
Un job que falla en silencio es peor que no tener el job: se cree que está trabajando.
### La corrida que se pierde explorando
Un job puede terminar en `ok` **sin haber producido nada** (y mirar solo las corridas
`failed` no lo detecta). El productor tiene que: **reclamar UNA sola tarea**, no ir a buscar
ejemplos al blog publicado ni al HTML de artículos vivos, y escribir los temporales en `tmp/`.
### La portada tiene que ser distinta en cada artículo
**El sujeto no se prescribe: se deriva del tema.** `imagen.py` recibe `--escena` con lo que
se ve, y `data/imagenes_usadas.json` guarda las escenas ya publicadas para prohibirlas en el
prompt siguiente. Sin `--escena` el script avisa, pero no falla.
### El cliente de WordPress no lanza excepciones
`_req` y `get_post` devuelven `(codigo, cuerpo)` y **nunca levantan excepción**; `_req` ya
antepone `/wp-json/wp/v2`. **Comprobar el código y releer para confirmar**: un `200` no
prueba el cambio, releerlo sí. Todo script que escriba en WordPress termina releyendo.
### Escribir el borrador en tandas
Un borrador pesa 25.000-38.000 caracteres. En una sola respuesta **el modelo se corta y la
corrida muere sin guardar nada**. Esqueleto primero, después tandas de 2-3 secciones,
validando el JSON después de cada una. Igual para `task_XXX_verificacion.json`.
### Una tarea, un reclamo
El planificador **recupera corridas perdidas**, así que un job arranca a cualquier hora y
puede cruzarse con otro productor. **Reclamar antes de escribir:**
`bin/py scripts/reclamar.py --ver <task_id>` (0 = es tuya, 1 = ya la tiene otro). El reclamo
vence solo a las 6 horas. Se libera con `--liberar`.
### La palabra clave se valida antes de escribir
Ahrefs (por el MCP) para el volumen y `scripts/gsc.py --consulta <texto>` para ver si el blog
ya rankea por algo parecido. **Si Ahrefs no devuelve la frase, la frase no existe** para el
buscador, por más correcta que suene.
### El peso de la fuente NO es el impacto en el negocio
La urgencia de la Cola 1 sale de un puntaje de **impacto**: suma si caduca y si toca el
bolsillo, y resta 4 si es proyecto o consulta pública (todavía no obliga a nadie).
### Radar y plan, los dos diarios
**07:00 radar → 07:30 plan → 08:00 producir.** Si el plan no se rearma el mismo día, las
novedades del radar no llegan a producción.
### Despliegue en el VPS
Guía completa en `deploy/DEPLOY.md`; `deploy/bootstrap.sh` es idempotente. **Antes de migrar,
correr `bin/py scripts/pre_vuelo.py`** — tiene que terminar en «PAQUETE LISTO PARA MIGRAR».
### Auditoría de autonomía
`scripts/auditoria.py` — responde una sola pregunta: **¿esto puede correr solo?**

Prueba cada conexión con una **llamada real** (no deduce de la configuración) y revisa cada flujo
contra la **evidencia en disco**. Un flujo que nunca corrió no está probado, y creer lo contrario
es la forma más fácil de dar por bueno algo que no funciona. Correrla antes de confiar en el
pipeline y después de cada cambio de credenciales.

Estado al 2026-10-08: **18/21**, con 3 bloqueantes (lector de paretos para RD, verificación
semántica sin estrenar, y que todo corre en la PC de Dana).

Reglas que salieron de esta auditoría:

- **Un solo token de Google para las dos APIs.** Se piden juntos los scopes de Search Console y de
  Analytics, porque el service account es el mismo. Con solo el de GSC, GA4 responde
  `403 Request had insufficient authentication scopes`. Al cambiar el scope hay que **borrar el
  token cacheado** (`data/.gsc_token.json`) o el viejo sigue usándose hasta expirar.
- **`not ruta` no significa «no existe»**: sobre una cadena no vacía siempre es `False`. Un
  informe de auditoría que se equivale así da «todo bien» con el componente roto — el peor error
  posible en un verificador. Se comprueba con `os.path.exists()`.
- **Un informe no puede caerse por el formato de un campo**: el radar guarda a veces listas y a
  veces contadores, y la auditoría tolera ambos en vez de romperse.

### Programación
`deploy/crontab.md` y `deploy/instalar_jobs.sh`. Cinco jobs, cada uno con **una** responsabilidad,
y el relevo entre ellos son **archivos**, no memoria del agente:

| Job | Cuándo | Estaciones |
|---|---|---|
| `ie-col-radar` | L-V 07:00 | 1 |
| `ie-col-plan` | lunes 07:30 | 2 |
| `ie-col-producir` | martes y jueves 08:00 | 3, 4, 6, 6b |
| `ie-col-fuentes` | viernes 15:00 | cierre de fuentes |
| `ie-col-reporte` | lunes 08:30 | reporte |

Un job que no encuentra trabajo **no inventa trabajo**: termina y lo dice. Y los horarios se
interpretan en la **zona del host**, no en la del blog: al migrar al VPS hay que revisarlos con
`hermes cron list`.

**Actualizar un artículo vivo** (Cola 2) **crea un borrador aparte** con slug `<slug>-revision`.
Nunca se le pone `status=draft` al post publicado: **WordPress lo despublica** y el artículo
desaparece del sitio. El post vivo no se toca hasta que Dana apruebe el reemplazo.

Vía de publicación: **REST** (`scripts/wp_publish.py`) como principal. Las abilities del MCP
`ie-col` —y las de cualquier plugin— **se ejecutan por REST con la Application Password**
(ver §4.4), así que no hay dependencia del MCP ni de aprobaciones de plugins.
