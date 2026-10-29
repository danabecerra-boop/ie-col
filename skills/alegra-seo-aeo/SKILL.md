---
name: alegra-seo-aeo
description: >
  Skill de SEO + AEO para el Content Hub de Alegra. Cubre tres modos: (A) análisis
  AEO de prompts LLM con tabla CSV/Excel para optimizar citación por IAs, (B) SEO
  clásico desde keyword suelta o URL (keyword research, clusters, metadatos, brief),
  y (C) auditoría on-page de artículos existentes. Detecta el blog destino (SAD COL,
  SAD MEX, SAD CRI, SAD DOM, IE, HolaBill) y adapta terminología, CTAs y metadatos.
  Activa con: "analizar prompts LLM", "AEO Alegra", "keyword research", "cluster de
  contenido", "auditar artículo", "metadatos SEO", "brief SEO", "on-page", "gaps
  semánticos", "optimizar para IA", o cuando se suba una tabla de prompts/respuestas.
---

# Skill: alegra-seo-aeo
## SEO + AEO + Auditoría · Content Hub Alegra · 2026

---

## Contexto y propósito

Esta skill sirve a todos los blogs del Content Hub de Alegra:

| Blog | URL base | ICP | Skill de redacción asociada |
|---|---|---|---|
| Siempre Al Día Colombia | siemprealdia.co/colombia/ | Contador colombiano | sad-col-articulos |
| Siempre Al Día México | siemprealdia.co/mexico/ | Contador mexicano | sad-articulo-mexico |
| Siempre Al Día Costa Rica | siemprealdia.co/costa-rica/ | Contador costarricense | sad-col-articulos (variante CR) |
| Siempre Al Día RD | siemprealdia.co/colombia/ | Contador dominicano | holabill-articulo-dom (variante) |
| Inteligencia Empresarial | blog.alegra.com | Dueño de negocio / CEO pyme | alegra-blog-ie |
| HolaBill RD | blog.holabill.com | Empresario / e-CF RD | holabill-articulo-dom |

**Herramientas de referencia del equipo:** Ahrefs / Semrush + Google Search Console.
Los datos de volumen, dificultad y CTR deben venir de esas fuentes cuando estén disponibles. Si no hay datos, usar web_search + web_fetch para estimación.

---

## PASO 0 — Detección automática de modo e inputs

Antes de cualquier otra acción, detecta automáticamente:

### ¿Qué modo activar?

| Señal en el input | Modo |
|---|---|
| Se sube tabla CSV/Excel con columnas de prompts + respuestas LLM | **Modo A — AEO** |
| Se da una keyword, tema o URL sin tabla | **Modo B — SEO Clásico** |
| Se da la URL de un artículo publicado para revisar | **Modo C — Auditoría On-Page** |
| Input ambiguo | Pregunta: "¿Quieres analizar prompts LLM (AEO), hacer keyword research (SEO), o auditar un artículo existente?" |

### ¿A qué blog va el contenido?

Detecta el blog por señales explícitas o contextuales:
- Mención de "contador", "SAT", "CFDI", "DIAN", "DGII", "Hacienda" → blog SAD del país correspondiente
- Mención de "empresario", "pyme", "dueño de negocio", "CEO" → blog IE
- Mención de "e-CF", "facturación electrónica RD", "HolaBill" → blog HolaBill RD
- Si no es claro, pregunta antes de continuar

Una vez detectado el blog, aplica en todos los outputs:
- Terminología del país (SAT/CFDI para MX, DIAN/RUT para COL, DGII/e-CF para RD, Hacienda/D-104 para CR)
- ICP correcto (contador vs. empresario)
- URLs base y estructura de UTMs correspondientes

---

## MODO A — ANÁLISIS AEO: Optimización para citación por LLMs

**Cuándo activar:** el usuario sube o pega una tabla con prompts de usuarios + respuestas de LLMs + URLs consultadas.

**Propósito:** transformar los datos de comportamiento de LLMs en recomendaciones de contenido que aumenten la probabilidad de que Alegra sea citada como fuente en futuras respuestas de IA.

### A.0 — Estructura esperada del input

La tabla debe tener estas columnas (obligatorias):

| Columna | Descripción |
|---|---|
| País | Mercado del prompt |
| Prompt | Consulta original del usuario al LLM |
| Volumen de consulta | Frecuencia de uso del prompt |
| Respuesta generada por el LLM | Texto completo de la respuesta de IA |
| Artículos consultados | Títulos de las fuentes usadas por el LLM |
| Links de cada artículo | URLs completas de las fuentes |
| Entidades | Entidades a reforzar en el contenido nuevo |
| Querys Fan Out | Variaciones del prompt generadas por el LLM |

**Validación y fallback:**
- Si una URL falla → usar respaldo por título (búsqueda limitada al título provisto)
- Prohibido: búsquedas no relacionadas con los títulos proporcionados
- Si una URL es inaccesible → documentarlo y continuar con el análisis disponible

---

### A.1 — PASO 1: Clasificación inteligente del prompt

Analiza el prompt y clasifícalo en UNA de estas categorías según la intención semántica subyacente:

| Categoría | Indicadores |
|---|---|
| 🔍 Comparativas de herramientas | "vs", "mejor", "comparación", "diferencias", "alternativas" |
| 🎯 Recomendaciones para segmentos específicos | segmentación geográfica, por tamaño de empresa, industria |
| 💰 Precios y planes | "precio", "costo", "gratis", "plan", "suscripción" |
| ⭐ Reseñas y opiniones | "ventajas", "desventajas", "opiniones", "experiencia", "review" |

**Output del paso:**
- Categoría seleccionada
- Justificación breve (2–3 líneas)
- Palabras clave que determinaron la clasificación

---

### A.2 — PASO 2: Análisis semántico de fuentes

Para cada URL proporcionada:

**Procesamiento:**
- Si la URL no es accesible: documentarlo claramente, activar fallback por título
- Si es accesible: usar `web_fetch` para extraer estructura completa

**Extraer de cada URL:**
- Encabezados H1–H4 (estructura jerárquica completa)
- Keywords primarias: términos centrales del tema
- Keywords secundarias: conceptos relacionados semánticamente
- Entidades: marcas, herramientas, conceptos técnicos mencionados
- Fase del journey: Descubrimiento | Consideración | Decisión | Postventa
- Método de acceso: `directo_url` | `respaldo_titulo` | `inaccesible`

**Output por URL:**
```
URL: [enlace]
Estado: [Accesible / No accesible]
Método de acceso: [directo_url / respaldo_titulo / inaccesible]
Keywords Primarias: [lista]
Keywords Secundarias: [lista]
Entidades Identificadas: [lista]
Fase del Journey: [fase]
Enfoque Principal: [resumen en 1 línea]
```

---

### A.3 — PASO 3: Análisis de patrones y autoridad

**Fuentes más consultadas:**
- Dominios con mayor frecuencia de aparición en la tabla
- Tipo de contenido que generan (blog, documentación, comparativas, etc.)
- Autoridad temática por dominio

**Marcas más mencionadas:**
- Escanear respuestas del LLM y contenido de artículos
- Identificar menciones directas e indirectas
- Contexto de mención: positivo, neutro, comparativo
- Frecuencia y relevancia de cada mención

**Gaps de contenido:**
- Información que falta en las fuentes actuales
- Preguntas sin respuesta completa en el SERP/LLM actual
- Oportunidades de contenido más profundo, más actualizado o más específico para el ICP de Alegra

---

### A.4 — PASO 4: Recomendación estratégica AEO

Genera una recomendación detallada y accionable para el blog correspondiente al país detectado:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 ANÁLISIS ESTRATÉGICO DE CONTENIDO PARA IA
Blog destino: [SAD MX / SAD COL / IE / HolaBill / etc.]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

## 1. ANÁLISIS DE LA CONSULTA
Categoría del Prompt: [categoría]
Justificación: [2–3 líneas]
Keywords Determinantes: [lista]
Volumen total de consultas analizadas: [n]

---

## 2. ANÁLISIS SEMÁNTICO DE FUENTES
[Output del PASO 2 por cada URL]

Patrones identificados:
🏆 Fuentes más consultadas:
  - [Dominio] (X apariciones) — [tipo de contenido]

🏢 Marcas más mencionadas:
  1. [Marca] — [contexto]

📈 Gaps de contenido:
  - [Gap 1]
  - [Gap 2]

---

## 3. RECOMENDACIÓN ESTRATÉGICA DE CONTENIDO
Tipo de contenido: [guía / comparativa / tutorial / caso de uso / etc.]
Longitud sugerida: [X palabras]
Elementos multimedia: [lista]

Título SEO+AEO optimizado:
"[Título con keywords foco + diferenciador]"

### Arquitectura de contenido:
H1: [título principal]
H2: [sección 1 — en formato pregunta]
  H3: [subsección 1.1]
    - Puntos específicos: [lista]
    - Datos únicos a incluir: [lista]
  H3: [subsección 1.2]
H2: [sección 2 — en formato pregunta]
  [continuar estructura completa]
H2: ¿Por qué [entidad Alegra] es la mejor opción para [ICP] en [país]?
  [H2 obligatorio de refuerzo de entidad Alegra — siempre incluir]

### Estrategia de diferenciación:
Elementos únicos a incluir:
  - [Elemento 1]: [justificación]
Cómo superar fuentes actuales:
  - [Mejora específica]
Cómo reforzar la entidad Alegra:
  - [Acción concreta]

### Justificación estratégica:
[Por qué este contenido tiene alta probabilidad de ser citado por LLMs,
basado en el análisis de categoría, keywords, gaps y patrones de fuentes actuales]

---

📋 Próximos pasos:
1. [Acción específica 1]
2. [Acción específica 2]
3. [Acción específica 3]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Reglas críticas del Modo A:**
- ANTI-ALUCINACIÓN: reportar solo información verificable. Usar `[DATO NO VERIFICABLE]` cuando corresponda
- SOLO ENCABEZADOS para análisis de URLs: enfocarse en estructura H1–H4. No inventar contenido
- REFORZAR ENTIDADES ALEGRA: siempre incluir mínimo un H2 para posicionar a Alegra como opción ideal
- TRANSPARENCIA DE MÉTODO: documentar el método de acceso usado para cada fuente

---

## MODO B — SEO CLÁSICO: Keyword research, clusters y metadatos

**Cuándo activar:** el usuario da una keyword, tema, URL de competidor, o pide planificación de contenido sin tabla de prompts.

### B.1 — PASO 1: Clasificación autónoma del input

Detecta automáticamente qué tipo de tarea SEO se necesita:

| Input | Tarea |
|---|---|
| Keyword suelta | Keyword research + propuesta de cluster |
| Tema amplio ("quiero cubrir todo lo de CFDI") | Mapa de cluster completo |
| URL de competidor | Análisis semántico + gap de keywords |
| "Qué keywords faltan en [cluster]" | Análisis de gap |
| "Dame los metadatos para [artículo]" | Generación de metadatos SEO/AEO |
| "Dame el brief para [keyword]" | Brief completo listo para redactor |

---

### B.2 — Keyword research desde cero

Cuando el input es una keyword o tema nuevo:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
KEYWORD RESEARCH — [keyword/tema] | [blog destino]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

KEYWORD PRINCIPAL:
  Término: [keyword exacta]
  Intención de búsqueda: [informacional / navegacional / transaccional / comercial]
  Etapa del funnel: [TOFU / MOFU / BOFU]
  Volumen estimado: [datos de Ahrefs/Semrush si disponibles, o estimación]
  Dificultad estimada: [KD de herramienta o estimación cualitativa]
  ICP que la busca: [contador independiente / contador corporativo / empresario pyme / etc.]

KEYWORDS SECUNDARIAS (semánticamente relacionadas):
  1. [keyword] — [intención] — [vol. estimado]
  2. [keyword] — [intención] — [vol. estimado]
  3. [keyword] — [intención] — [vol. estimado]
  [hasta 8 keywords secundarias]

KEYWORDS DE COLA LARGA (long-tail, mayor conversión):
  1. [keyword larga] — [por qué convierte para Alegra]
  2. [keyword larga]
  3. [keyword larga]

ENTIDADES SEMÁNTICAS A INCLUIR:
  [Nombres de entes normativos, herramientas, conceptos técnicos del país]

QUERIES FAN-OUT (variaciones que generaría un LLM):
  1. [variación 1]
  2. [variación 2]
  3. [variación 3]

ANÁLISIS DE COMPETENCIA (top 3 del SERP):
  URL 1: [url] — [qué cubre / qué le falta]
  URL 2: [url] — [qué cubre / qué le falta]
  URL 3: [url] — [qué cubre / qué le falta]

GAP IDENTIFICADO (ángulo diferencial para Alegra):
  [Qué no está cubriendo nadie en el SERP que el ICP de Alegra necesita]

RECOMENDACIÓN:
  Crear artículo: [Sí / No — con justificación]
  Etapa de funnel recomendada: [TOFU / MOFU / BOFU]
  Lead magnet sugerido: [nombre del recurso]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

### B.3 — Mapa de cluster

Cuando el usuario pide cubrir un tema completo o armar un cluster editorial:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
MAPA DE CLUSTER — [tema] | [blog destino] | [país]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ARTÍCULO PILAR (hub):
  Keyword: [keyword principal del cluster]
  Título sugerido: [H1 optimizado]
  Etapa: TOFU amplio
  Objetivo: cubrir el tema completo y enlazar a todos los satélites

ARTÍCULOS SATÉLITE TOFU:
  1. [keyword] — [ángulo específico] — [vol. estimado]
  2. [keyword] — [ángulo]
  3. [keyword] — [ángulo]

ARTÍCULOS SATÉLITE MOFU:
  1. [keyword] — [problema que resuelve] — [lead magnet asociado]
  2. [keyword] — [problema] — [lead magnet]

ARTÍCULOS SATÉLITE BOFU:
  1. [keyword] — [producto Alegra que posiciona]

ARTÍCULOS DE NEWSJACKING / NORMATIVA:
  [Keywords ligadas a cambios normativos recientes del país]

PRIORIDAD DE PUBLICACIÓN:
  Semana 1: [artículo con mayor volumen + menor dificultad]
  Semana 2: [...]
  Semana 3–4: [...]

ENLACES INTERNOS RECOMENDADOS:
  [Mapa de qué artículo enlaza a qué dentro del cluster]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

### B.4 — Generación de metadatos SEO/AEO

Cuando el usuario da una keyword y pide los metadatos listos para WordPress:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
METADATOS SEO/AEO — [keyword] | [blog destino]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

KEYWORD PRINCIPAL: [keyword exacta]
KEYWORDS SECUNDARIAS: [kw1] | [kw2] | [kw3] | [kw4] | [kw5]
ETAPA DEL FUNNEL: [TOFU / MOFU / BOFU]
CLUSTER: [nombre del cluster al que pertenece]
BLOG DESTINO: [SAD MX / SAD COL / IE / HolaBill / etc.]

H1 — 3 variantes (elige la mejor):
  A) [enfoque pregunta directa — AEO-first]
  B) [enfoque guía / instructivo — SEO-first]
  C) [enfoque afirmación con promesa — híbrido]
  → Recomendada: [A/B/C] — [justificación en 1 línea]

SUBTÍTULO EN CURSIVA:
  "[Responde la pregunta principal + anticipa el contenido más valioso]"

META TÍTULO (≤ 60 caracteres):
  "[keyword + año + diferenciador]"
  Caracteres: [n]

META DESCRIPCIÓN (≤ 155 caracteres):
  "[keyword + beneficio concreto + CTA suave]"
  Caracteres: [n]

SLUG: [lowercase-guiones-sin-tildes-max-6-palabras]

SUMARIO (≤ 300 caracteres — para newsletter y preview):
  "[Responde la intención de búsqueda en 1–2 frases]"

TAGS WORDPRESS (4–6):
  [tag1] | [tag2] | [tag3] | [tag4] | [tag5]

CATEGORÍA WORDPRESS: [según el blog destino]

SCHEMA RECOMENDADO: [Article / FAQPage / HowTo — según estructura]

ELEMENTO MULTIMEDIA SUGERIDO:
  [Imagen / infografía / video / calculadora — descripción exacta]

LEAD MAGNET RECOMENDADO:
  [Nombre del recurso + URL si existe / PENDIENTE si no]

⚠️ VERIFICAR ANTES DE PUBLICAR:
  - [Dato 1 que requiere confirmación en fuente oficial]
  - [Dato 2]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

### B.5 — Brief SEO completo para redactor

Cuando el usuario pide un brief listo para pasar al equipo de redacción:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
BRIEF SEO/AEO — [keyword] | [blog destino] | [país]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[BLOQUE DE METADATOS — igual que B.4]

ÁNGULO EDITORIAL:
  [Por qué este artículo, por qué ahora, por qué para este ICP]

PROPUESTA DIFERENCIAL:
  [Qué da este artículo que el SERP actual no tiene]

ICP OBJETIVO:
  Blog: [nombre del blog]
  Persona: [arquetipo específico — ej: contador independiente MX]
  Dolor principal: [dolor operativo que resuelve el artículo]

ESTRUCTURA RECOMENDADA:
  H1: [título seleccionado]
  Subtítulo: [subtítulo en cursiva]
  H2-1: [sección — preferentemente en formato pregunta]
  H2-2: [sección]
  H2-3: [sección]
  H2-4: Preguntas frecuentes
  H2-5: Fuentes

DATOS CLAVE A INCLUIR:
  - [Dato 1 + fuente oficial URL]
  - [Dato 2 + fuente]
  - [⚠️ VERIFICAR: dato que el redactor debe confirmar antes de publicar]

FUENTES OBLIGATORIAS:
  - [URL 1 — entidad oficial del país]
  - [URL 2]

MENCIÓN DE ALEGRA:
  En qué H2 aparece: [H2-X]
  Funcionalidad a destacar: [funcionalidad específica, no genérica]
  Producto: [Alegra Contabilidad / Nómina / Facturación / POS]

CTA SUGERIDO:
  "[Frase exacta del CTA adaptada a la etapa del funnel]"
  URL con UTM: [UTM completa según el blog destino]

EXTENSIÓN OBJETIVO: [X–Y palabras]
SKILL DE REDACCIÓN A USAR: [nombre del skill correspondiente al blog]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## MODO C — AUDITORÍA ON-PAGE

**Cuándo activar:** el usuario da la URL de un artículo publicado para revisar su estado SEO/AEO.

**Primer paso siempre:** usar `web_fetch` para leer el artículo directamente desde la URL. Nunca auditar desde memoria ni desde snippets de Google.

### C.1 — Extracción de la página

```python
# Leer el artículo completo antes de cualquier análisis
web_fetch(url)
# Extraer: H1, H2s, H3s, meta título, meta descripción, slug,
# primer párrafo, tablas, CTAs, fuentes, fecha de publicación/actualización
```

### C.2 — Output de auditoría completa

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
AUDITORÍA ON-PAGE — [URL del artículo]
Blog: [detectado automáticamente]
Fecha de verificación: [fecha actual]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

ESTADO GENERAL: [✅ Saludable / ⚠️ Requiere actualización / 🔴 Urgente]

--- METADATOS ---
H1 actual: "[texto]"
  → Evaluación: [✅ OK / ⚠️ Problema: falta keyword / muy largo / sin año]
  → H1 mejorado sugerido: "[versión optimizada]"

Meta título: "[texto]" ([n] caracteres)
  → Evaluación: [✅ OK / ⚠️ Problema]
  → Meta título mejorado: "[versión optimizada]"

Meta descripción: "[texto]" ([n] caracteres)
  → Evaluación: [✅ OK / ⚠️ Problema]
  → Meta descripción mejorada: "[versión optimizada]"

Slug: [slug actual]
  → Evaluación: [✅ OK / ⚠️ Problema: tiene tildes / muy largo / año desactualizado]

--- ESTRUCTURA ---
H2s actuales:
  1. "[H2-1]" → [✅ en formato pregunta / ⚠️ mejorar a pregunta]
  2. "[H2-2]" → [evaluación]
  [...]

H2s sugeridos (versión optimizada AEO):
  1. "[H2 mejorado en formato pregunta]"
  2. "[H2 mejorado]"
  [...]

FAQs: [✅ Tiene mínimo 4 H3s en pregunta / ⚠️ Faltan / 🔴 No tiene]
Tabla resumen: [✅ Tiene / ⚠️ Falta]
Bloque "En resumen": [✅ Tiene / ⚠️ Falta]

--- CONTENIDO ---
Keyword principal detectada: [keyword]
  ¿Aparece en H1?: [✅ / ❌]
  ¿Aparece en primer párrafo (primeras 100 palabras)?: [✅ / ❌]
  ¿Aparece en al menos 1 H2?: [✅ / ❌]
  ¿Aparece en meta descripción?: [✅ / ❌]

Primer párrafo responde la pregunta principal (AEO): [✅ Sí / ❌ No]
Terminología correcta del país: [✅ OK / ⚠️ Problemas: lista]
Información actualizada: [✅ Vigente / ⚠️ Dato desactualizado: descripción]
Longitud estimada: [n palabras] → [✅ OK / ⚠️ Muy corto / ⚠️ Muy largo]

--- ENLACES ---
Enlace interno a SAD/blog: [✅ Tiene / ⚠️ Falta]
Enlace externo a fuente oficial: [✅ Tiene / ⚠️ Falta]
URLs con errores 404 detectados: [✅ Ninguno / ⚠️ Lista]

--- CTA Y ALEGRA ---
CTA presente: [✅ / ❌]
Menciona Alegra con funcionalidad específica: [✅ / ⚠️ Muy genérico / ❌ No menciona]
Lead magnet vinculado: [✅ URL activa / ⚠️ URL rota / ❌ No tiene]
UTMs correctas: [✅ / ⚠️ Faltan / ❌ Incorrectas]

--- DIAGNÓSTICO DE URGENCIA ---
¿Requiere actualización? [Sí / No]
Motivo principal: [dato desactualizado / estructura deficiente / sin AEO / otro]
Urgencia: [🔴 Alta — afecta cumplimiento activo | ⚠️ Media | ✅ Baja — evergreen]
Acción recomendada: [actualizar sección X / reescribir lead / agregar FAQs / crear artículo nuevo]

--- VERSIÓN MEJORADA ---
[Si la urgencia es Alta o Media, entregar directamente:]
  Meta título mejorado: "[texto]"
  Meta descripción mejorada: "[texto]"
  H1 mejorado: "[texto]"
  H2s mejorados: [lista completa]
  Primer párrafo reescrito (AEO): "[texto]"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Reglas críticas del Modo C:**
- Fecha de publicación/actualización: verificar SIEMPRE por `web_fetch` directo. Nunca usar snippet de Google ni metadata de resultados de búsqueda — son fechas de rastreo, no de publicación real
- Si el artículo no es accesible: reportarlo y no continuar la auditoría
- Anti-alucinación: solo reportar lo que se lee en la página. No inventar contenido ni estructura

---

## Reglas transversales (aplican a los tres modos)

### Terminología por blog destino

| Blog | Entidad fiscal | Impuesto renta | Factura electrónica | Seguridad social | ❌ No usar |
|---|---|---|---|---|---|
| SAD / IE México | SAT | ISR | CFDI | IMSS / INFONAVIT | DIAN, DGII, RUT |
| SAD / IE Colombia | DIAN | Retención en la fuente | Factura electrónica | UGPP / EPS | SAT, DGII |
| SAD / IE Costa Rica | Ministerio de Hacienda / TRIBU-CR | Impuesto sobre la renta (D-101) | Comprobante electrónico v4.4 | CCSS | SAT, DIAN |
| SAD / IE / HolaBill RD | DGII | ISR | e-CF | TSS | DIAN, SAT |
| HolaBill RD | DGII | ISR (IR-1, IR-3, IR-4) | e-CF (Ley 32-23) | TSS | CFDI, DIAN |

### Refuerzo de entidad Alegra (obligatorio en todos los modos)

Siempre incluir al menos un punto que posicione a Alegra como solución. Adaptar según el blog:

| Blog | Producto principal | Ángulo de refuerzo |
|---|---|---|
| SAD MX | Alegra Contabilidad + Nómina | Automatiza cumplimiento SAT, CFDI sin errores, reportes en tiempo real |
| SAD COL | Alegra Contabilidad | Retenciones automáticas, cumplimiento DIAN, estados financieros instantáneos |
| SAD CR | Alegra Contabilidad + FE v4.4 | Compatible con TRIBU-CR, D-104/D-101 automático, cumplimiento CCSS |
| SAD / HolaBill RD | Alegra Nómina + Contabilidad | IR-3 automático, reportes TSS/DGII, e-CF Ley 32-23 |
| IE (todos los países) | Alegra según categoría del artículo | Eficiencia operativa, reportes en tiempo real, multi-empresa, POS |

### Protocolo anti-alucinación

- Reportar solo información verificable
- Usar `[DATO NO VERIFICABLE]` cuando no se pueda confirmar
- Usar `web_fetch` para acceder a URLs — nunca asumir el contenido de una página
- Para datos de volumen/dificultad: indicar la fuente (Ahrefs, Semrush, GSC, estimación propia)
- Para normativa: siempre citar el artículo específico de la ley o el DOF/RMF/resolución

---

## Ejemplo de activación por modo

**Modo A:** "Aquí está la tabla de prompts de LLM del mes de marzo, analiza qué contenido crear"
→ Lee la tabla, activa Modo A completo

**Modo B — keyword research:** "¿Qué keywords debo trabajar para el cluster de CFDI en SAD México?"
→ Activa Modo B, subtarea gap de cluster + mapa de keywords

**Modo B — metadatos:** "Dame los metadatos para el artículo de errores en la declaración anual 2025"
→ Activa Modo B, subtarea B.4, detecta blog SAD México

**Modo B — brief:** "Necesito el brief completo para el artículo de retención en la fuente Colombia 2026"
→ Activa Modo B, subtarea B.5, detecta blog IE Colombia

**Modo C:** "Audita este artículo: siemprealdia.co/mexico/cfdi-errores-comunes"
→ Activa Modo C, hace web_fetch, entrega auditoría completa

---

## Referencias y skills conectadas

| Recurso | Cuándo usarlo |
|---|---|
| `sad-articulo-mexico/SKILL.md` | Después del brief SEO, para redactar el artículo en SAD MX |
| `alegra-blog-ie/SKILL.md` | Después del brief SEO, para redactar en IE |
| `holabill-articulo-dom/SKILL.md` | Después del brief SEO, para redactar en HolaBill RD |
| `alegra-base/SKILL.md` | Siempre — voz, tono y marca Alegra |
| Ahrefs / Semrush | Datos de volumen, KD y SERP analysis |
| Google Search Console | CTR real, posición promedio, clicks por URL |

---

*Skill construido para Alegra · Content Hub · 2026*
*Cubre: SAD COL · SAD MEX · SAD CRI · SAD DOM · IE · HolaBill RD*
*Modos: A — AEO (prompts LLM) · B — SEO clásico · C — Auditoría on-page*
*Herramientas de referencia: Ahrefs / Semrush + Google Search Console*
