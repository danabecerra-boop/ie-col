---
name: regulatory-analysis
description: >
  Automatiza el análisis regulatorio de Alegra Product Regulation. ACTIVAR ante: "salió una
  nueva resolución", "Hacienda publicó", "DIAN publicó", "analizar esta norma", "implicaciones
  para Alegra", "ayúdame con este decreto", "nuevo reglamento", PDF de DGT/DIAN/SAT/SUNAT/DGI/
  DGII/AEAT, "análisis regulatorio", "nueva circular", "generar la épica", "brief para Growth",
  "prompt de Lovable", "preparar material para el CEO", "documentación regulatoria", o cualquier
  norma fiscal/tributaria nueva de los países donde opera Alegra (CRI, COL, MEX, PAN, PER, DOM, ESP).
  Produce según diagnóstico: (A) impacto Producto → épica .docx siguiendo la plantilla oficial de
  Drive + prompt Lovable, (B) impacto Contenido → brief Growth .docx.
  Lee siempre la norma completa antes de escribir. Nunca generalizar — cada campo, fórmula y
  artículo debe extraerse de la fuente oficial.
---

# Skill: Análisis Regulatorio Automatizado — Alegra Product Regulation

## Contexto del equipo

**Jahzeel Cordero** — Product Regulation Manager, Alegra.
El equipo REG cubre: Costa Rica (Hacienda/DGT), Colombia (DIAN), México (SAT), Panamá (DGI),
Perú (SUNAT), República Dominicana (DGII), España (AEAT).

Alegra es un sistema de facturación electrónica, contabilidad y administración empresarial para
PYMES latinoamericanas. Productos: Alegra Contabilidad, Facturación (Income), Gastos (Expenses),
Nómina, POS, Reportes.

El equipo REG evalúa cada norma bajo dos lentes:
- **Impacto Producto**: cambios en el sistema (XML, flujos, validaciones, campos, fechas)
- **Impacto Contenido**: material educativo para Growth/Marketing sobre la novedad regulatoria

---

## Archivos de referencia en Google Drive

> ⚠️ REGLA ABSOLUTA: SIEMPRE leer estos archivos con `Google Drive:read_file_content` ANTES de
> generar cualquier documento. Nunca construir un documento de épica desde cero ni desde memoria.
> La plantilla oficial define la estructura, las secciones y el tono exactos.

| Archivo | Drive ID | Cuándo leerlo |
|---------|----------|---------------|
| Plantilla oficial épica (Google Doc) | `1b71PLbfFoR4rpUnJss5mKuJVxh_Q4I8PyxX13gwMIEM` | SIEMPRE al generar épica de producto — es la estructura maestra |
| epica-producto.md | `1lTU4sq-Gxja3p5B40ZBjxWp8c50nBmav` | Al generar épica de producto — instrucciones técnicas de generación |
| brief-growth.md | `1Dyn8Ho33rTAQZb1YbDWk46-hSOgr9Y9i` | Al generar brief de contenido/Growth |
| lovable-prompt.md | `1kScEoxGFyWYKqC4mvHyD5oO4dGj5Ek9Q` | Cuando el usuario autoriza generar el prompt de Lovable |

Carpeta raíz del skill en Drive: `1SXNDQXJ9wzC1YQxwj0vrsiOT3s0f8ndA`

---

## Flujo principal — ejecutar en este orden exacto

### PASO 0 — Ingerir la norma (OBLIGATORIO antes de escribir cualquier cosa)

**Si el usuario subió un PDF:** leerlo completo con `bash_tool` extrayendo el texto.
**Si compartió una URL:** usar `web_fetch` para obtener el contenido.
**Si describió la norma verbalmente:** preguntar si tiene el documento oficial antes de proceder.

> ⚠️ NUNCA generar el documento con conocimiento general. El nivel de detalle
> (campos exactos, fórmulas literales, artículos específicos, casos edge) solo
> se obtiene leyendo la norma fuente. Esta es la diferencia entre un documento
> genérico y uno de calidad Regulation.

Si la norma está en Google Drive, usar `Google Drive:read_file_content` con el fileId.
Si el resultado es demasiado grande, usar `bash_tool` con grep/head/tail para extraer
las secciones clave: instrucciones de llenado, artículos operativos, fórmulas, fechas,
transitorios, derogatorias.

### PASO 1 — Diagnóstico de impacto

Una vez leída la norma, determinar:

**¿Es impacto de Producto?** → Cambios en XML, nuevos campos obligatorios, nuevos reportes,
nuevos flujos de validación, nuevas tarifas, nuevos formularios, cambios en comprobantes
electrónicos, nuevas obligaciones técnicas para el sistema.

**¿Es impacto de Contenido?** → La norma clarifica, interpreta o actualiza criterios pero
no cambia el sistema. El valor es educativo: ayuda a contadores/empresarios a entender
cómo cumplir. No requiere cambios en Alegra.

**¿Ambos?** → Producir los dos entregables.

Comunicar el diagnóstico al usuario antes de generar el documento:
> "Esta resolución es impacto de [Producto / Contenido / Ambos]. Voy a generar [descripción del entregable]."

### PASO 2 — Leer plantilla y generar el entregable

#### Si el diagnóstico es Impacto de Producto — hacer AMBAS lecturas en paralelo:

**Lectura 1 — Plantilla oficial (OBLIGATORIA):**
```
Google Drive:read_file_content("1b71PLbfFoR4rpUnJss5mKuJVxh_Q4I8PyxX13gwMIEM")
```
Esta es la plantilla que el equipo usa en producción. Define:
- La estructura visual y de secciones del .docx
- Los campos exactos de la tabla de metadatos del One Page
- El tono y nivel de detalle esperado por sección
- Los productos de Alegra a evaluar en la tabla de impacto

**Lectura 2 — Instrucciones técnicas de generación (OBLIGATORIA):**
```
Google Drive:read_file_content("1lTU4sq-Gxja3p5B40ZBjxWp8c50nBmav")
```
Este archivo contiene las instrucciones técnicas de cómo construir el .docx con Node.js,
los helpers de código, las reglas de cada subsección, y los criterios de calidad.

> ⚠️ Ambas lecturas son obligatorias e inseparables. La plantilla define el QUÉ,
> el epica-producto.md define el CÓMO. Generar sin leer ambas produce documentos
> que no cumplen el estándar del equipo.

#### Si el diagnóstico es Impacto de Contenido:
```
Google Drive:read_file_content("1Dyn8Ho33rTAQZb1YbDWk46-hSOgr9Y9i")
```

#### Si es Ambos: hacer las tres lecturas y generar los dos documentos.

---

## Estructura de la épica .docx (extraída de la plantilla oficial)

El .docx debe replicar EXACTAMENTE estas 5 secciones, en este orden, separadas por page break:

### SECCIÓN 1 — 💡 One Page
Resumen ejecutivo. Dos columnas:

**Columna izquierda — Tabla de metadatos:**
| Campo | Valor |
|-------|-------|
| Estado de la documentación | Badge: "Finalizado" (verde) o "En revisión" |
| Fecha de obligatoriedad | Fecha exacta de la norma |
| Épica de Asana | Link (o "Por definir") |
| Video de la Oportunidad | Link (o "N/A") |
| Líder de Regulation | PO: Jahzeel Cordero |
| Canal Google Chat | #nombre-proyecto |
| Herramientas | User Story Map (FigJam), Flowchart (FigJam), Prototipo (Figma) |
| Enlace a la Norma | Link directo a la norma oficial |

**Columna derecha — Alcance Resumido:**
- **ÉPICA — Product Regulation** (título en header teal)
- Problema/dolor: describir el dolor del usuario y de Alegra hoy
- Público objetivo: quién se ve afectado
- Descripción de la oportunidad o cambio normativo
- Por qué Alegra debe soportar estos cambios (pitch 2-3 líneas)
- Posibilidad de aplazamiento: Sí / No / Parcial
- **Tabla de productos involucrados:** Alegra Contabilidad, POS, E-providers, Alegra tienda,
  Ecosistema, Alegra Facturación, Mobile, Nómina, Otros — marcar cuáles aplican

### SECCIÓN 2 — 🚀 Contexto Detallado
1. **Información Básica**
   - 1.1 Contexto: por qué se realiza esta funcionalidad o mejora
   - ¿Qué es?: definir la funcionalidad
   - Descripción de la oportunidad / nuevos usuarios
   - Alcance: qué tipo de usuarios afecta
   - Riesgos: qué pasa si no se hace
   - ¿Qué productos/funcionalidades afecta?
   - Anexos y fuentes de información (links a normas, resoluciones)

2. **Datos previos (Condicional)**
   - Referentes: link a plantilla FigJam del proyecto
   - ¿Usaremos servicio de tercero? (detallar si aplica)
   - Legales (aplica para e-providers)
   - Datos de mercado: PYMES, facturación promedio, informalidad, penetración internet

### SECCIÓN 3 — 🕵️ Características del Producto
Indicar qué características debe considerar el producto.

- **3.1** ¿Requiere pasos previos del usuario fuera de Alegra?
- **3.2** Flujo de procesos en Figma (actores: Productos / TMDs / Proveedores / ente fiscal)
- **3.3** Detalle por producto — requisitos mínimos obligatorios y opcionales:
  - Alegra Contabilidad (Income, Expenses, Banks, Ledger, Reports, Mobile APP)
  - Alegra POS
  - E-Providers
  - Alegra Contador
  - Alegra Nómina
  - Transversal (Items, Contacts, Ecosistema)
- **3.4** ¿Afecta de forma distinta a usuarios antiguos?
- **3.5** Funcionamiento técnico para desarrollo (XML, XSD, APIs de terceros, credenciales)

### SECCIÓN 4 — ❓ Preguntas Frecuentes
Mínimo 10 preguntas que deben considerarse o preguntas a la entidad fiscal.
Formato: `#### ¿Pregunta?` + respuesta accesible para todo Alegra.
Incluir imagen o video si aporta claridad.

### SECCIÓN 5 — ✅ Checklist Playbook REG
Las 7 etapas estándar (siempre incluirlas completas, no resumirlas):

1. **Etapa 1 — Participación activa desde el momento 1:** unirse a chats, presentarse, monitorear riesgos
2. **Etapa 2 — Kickoff regulatorio:** mapa de impacto, alinear entregables, matriz de cambios, reunión de kickoff
3. **Etapa 3 — Planificación integrada:** fechas clave, riesgos principales, visibilidad en chats
4. **Etapa 4 — Demos tempranas:** demo regulatoria intermedia, revisión de flujos, informe de hallazgos
5. **Etapa 5 — Preproducción:** checklist final (tributaria, contable, ayudas, textos legales y UX)
6. **Etapa 6 — Go/No-Go:** QA, verificar criterios en "green", **VB registrado en Google Chats — NADA va a producción sin este paso**
7. **Etapa 7 — Postmortem:** completar plantilla oficial, documentar qué salió bien/mal/mejorable

🔑 Checklist de elementos críticos del éxito (siempre al final):
- Participación desde día 1 en Google Chats
- Kickoff regulatorio ejecutado y documentado
- Roadmap con etapas regulatorias visibles
- Demos tempranas ejecutadas y documentadas
- Checklist robusto y completo antes del Go/No-Go
- Postmortem completado con enfoque de mejora continua

---

### PASO 3 — Crear tarea madre en Linear (solo cuando el usuario aprueba la documentación)

**Cuándo ejecutar:** únicamente después de que el usuario apruebe explícitamente la documentación
generada. Nunca crear tareas en Linear sin aprobación previa.

**Antes de crear cualquier tarea:** usar `Google Drive:search_files` para encontrar el archivo
.docx que el skill generó y subió a Drive en este mismo flujo de trabajo. Buscar por el nombre
exacto del archivo siguiendo la convención de nomenclatura definida en este skill.

> ⚠️ REGLA CRÍTICA: El link que se vincula en Linear es el documento que el skill acaba de
> generar en este flujo, no documentos previos ni archivos existentes en Drive sobre el mismo tema.
> Si se busca en Drive y aparecen documentos anteriores similares, ignorarlos y usar únicamente
> el generado en esta sesión.

**Estructura de la tarea madre (equipo: tts-regulation):**

Título: `🏛️ [REG · PAÍS] [Nombre funcionalidad] — [Código norma]`

Descripción — mantener concisa, máximo 4 bloques:
- **Contexto:** 2-3 líneas sobre qué cambió normativamente y por qué importa para Alegra.
- **Objetivo:** qué debe implementar o comunicar Alegra como resultado.
- **Documentación:** links directos al .docx generado en Drive en este flujo + link a la norma fuente.
- **Fechas clave:** vigencia, transitorios relevantes, hitos de implementación.

Labels: `New regulations` o `Regulatory maintenance`, `[PAÍS]`, `New Feature` o `Improvement`,
`External regulation`, `Delivered to teams`.
Priority: `Urgent` si vigente o vence en <90 días. `High` si es futura.

**Subtareas por dominio (solo para épicas de Producto):**
Una subtarea por módulo impactado (Income, Expenses, Reports, Accounting).
Solo crear si ese dominio tiene cambios reales en la épica.

- Título: `[Nombre norma · Dominio CRI/COL/etc.] Descripción corta`
- Qué debe analizar este equipo (1-2 líneas)
- Características esperadas del producto (lenguaje de usuario, sin código ni arquitectura)
- Link al .docx + link a la norma (citando el artículo relevante para ese dominio)

> ⚠️ Las subtareas describen QUÉ hace el producto, no CÓMO. La propuesta técnica vive en el .docx.

### PASO 4 — Prompt de Lovable (solo para épicas de producto, después del Linear)

Preguntar: "¿Generamos el prompt de Lovable?"

Si el usuario confirma, leer el archivo desde Drive:
```
Google Drive:read_file_content("1kScEoxGFyWYKqC4mvHyD5oO4dGj5Ek9Q")
```
Y generar el prompt .md calibrado a la funcionalidad específica descrita en la épica.

### PASO 5 — Presentar los entregables

Usar `present_files` para entregar todos los archivos generados.
Resumir en 3 líneas: qué contiene cada archivo y el siguiente paso recomendado.

---

## Convenciones de nomenclatura de archivos

### Épica de producto
```
doc - product regulation - [PAÍS] - V.1 - [DD/MM/AAAA] - [nombre funcionalidad].docx
```
Ejemplo: `doc - product regulation - Costa Rica - V.1 - 05/05/2026 - Reporte Modelo D-150 IVA.docx`

### Brief para Growth
```
[CÓDIGO-NORMA] - Contexto Regulatorio - [ÁREA] - [PAÍS] - [MES AÑO].docx
```
Ejemplo: `MH-DGT-RES-0015-2026 - Contexto Regulatorio - Growth - CRI - Mayo 2026.docx`

### Prompt de Lovable
```
LOVABLE-PROMPT - [PAÍS] - [nombre funcionalidad].md
```
Ejemplo: `LOVABLE-PROMPT - CRI - Simulador D-150 IVA.md`

---

## Paleta de diseño Alegra (usar en todos los documentos .docx)

```
Primary Teal:    #00BFA5
Navy/Dark:       #1A2E44
Light Teal:      #E0F7F4
Light Gray:      #F5F5F5
Amber Warning:   #FFF8E1 / border #F59E0B
Red Alert:       #FFF0F0 / border #DC2626
```

Tipografía: **Arial** (sustituto de Inter para .docx).
Todos los documentos incluyen: línea teal bajo el header, badges de estado,
tablas con header navy y filas alternas LIGHT_TEAL/FFFFFF.

---

## Reglas críticas de calidad

1. **Leer la plantilla oficial de Drive antes de generar** — Drive ID `1b71PLbfFoR4rpUnJss5mKuJVxh_Q4I8PyxX13gwMIEM`.
   El documento generado debe tener exactamente las mismas secciones y el mismo orden.
2. **Leer siempre la norma completa** — no inventar artículos, fórmulas ni fechas.
3. **Citar artículos específicos** — cada afirmación técnica va con su artículo (ej. "Art. 27 LIVA").
4. **Nombrar los campos con exactitud** — usar el nombre oficial del formulario/resolución.
5. **Fórmulas literales** — copiar las fórmulas exactas de las instrucciones de llenado.
6. **Casos edge** — identificar excepciones explícitas en la norma (regímenes especiales,
   tarifas diferenciadas, transitorios, casos sectoriales específicos).
7. **Historias de usuario accionables** — criterios de aceptación en formato
   "Dado/Cuando/Entonces" listos para el PO.
8. **No generalizar** — si la norma dice "Grandes Contribuyentes formalmente notificados
   mediante resolución", el documento dice exactamente eso, no "empresas grandes".
