# IE COL — capa estratégica heredada de `alegra-blog-ie`

Esta referencia adapta la skill general de Inteligencia Empresarial al pipeline editorial de IE COL. No sustituye `prompts/sistema.md`, `data/regulatory-facts.md` ni `data/productos_col.json`.

## Alcance y audiencia

- Equipo: Inteligencia Empresarial, no Siempre al Día.
- Público primario: dueños de negocio, CEOs y responsables financieros u operativos de pymes y empresas medianas.
- El artículo debe resolver también un dolor operativo: flujo de caja, inventario, facturación, rentabilidad, reportes o productividad; no limitarse a repetir la norma.
- Categorías editoriales permitidas: Contabilidad e impuestos; Administración y finanzas; Liderazgo y equipos; Crecimiento y expansión.

## Voz COL

La skill general trae una tabla que dice «tercera persona» para Colombia. Esa regla queda **rechazada para IE COL**: la owner definió tuteo y el perfil medido del blog confirma el uso de tú/tus.

Usar `tú`, `tienes`, `puedes`, `sabes`, `haces`, `tu empresa` y `tus empleados`. No usar usted ni voseo. El QA del bundle es la autoridad ejecutable.

## Brief progresivo

Antes de producir, identificar solo los campos que falten:

- modo: producción o estrategia/gaps;
- país: Colombia;
- sector, si aplica;
- tema o keyword;
- URL o artículo de partida, si existe;
- etapa del funnel: TOFU, MOFU o lead magnet;
- persona y tipo de empresa;
- categoría editorial;
- output solicitado.

En producción automática, estos campos deben resolverse desde `data/plan_editorial.json` sin pedir aprobación intermedia. Si faltan datos esenciales o una cifra no tiene fuente, el flujo se bloquea.

## Sectores y dolores operativos

Usar como ángulos de investigación, no como hechos normativos: restaurantes, ferreterías y distribución, salones y spas, agro, tecnología, logística, retail/e-commerce, construcción, educación y salud. Para cada artículo, conectar el tema fiscal o laboral con al menos un impacto operativo cuando sea pertinente.

## Funnel y formatos derivados

El pipeline principal produce artículos y borradores WordPress. Si una tarea solicita derivados, el orden recomendado es: artículo → lead magnet → newsletter → carrusel → reel → hilo X.

Los derivados requieren su propio QA factual: no copiar una cifra del artículo sin conservar su fuente, vigencia y jurisdicción. Un dato marcado como no verificable nunca se convierte en afirmación publicable por cambiar de formato.

## Lead magnets

Priorizar un recurso descargable cuando haya al menos dos señales: recurrencia mensual/anual, carga cognitiva alta, especificidad sectorial, urgencia normativa o tabla que el lector necesitará consultar. El recurso debe indicar país, fecha de vigencia, fuentes y advertencias.

## Reglas SEO/AEO incorporadas

- Definir keyword principal, intención y categoría antes de redactar.
- Alinear keyword, H1, primer tramo del contenido, H2 pertinente, slug y metadatos sin forzar repeticiones.
- Responder primero la pregunta principal y mantener FAQs directas, con pregunta y respuesta respaldadas.
- Comparar contra artículos existentes para evitar canibalización; no inventar interlinks.
- La mención de Alegra debe conectar una funcionalidad concreta con el dolor operativo y usar una landing verificada.
- La extensión se decide por intención y corpus COL medido, no por un rango importado de otro país.

## Señales visuales y multimedia

Usar emojis o callouts solo con función editorial — advertencia, acción correcta, fecha o dato útil— y no como decoración. Multimedia adicional (captura, embed, lead magnet o imagen) se incorpora solo si existe, es verificable y el HTML del blog destino la soporta.

## Conflictos descartados

No importar automáticamente:

- la tabla de persona gramatical que prescribe tercera persona;
- cifras de Colombia que no estén en `data/regulatory-facts.md`;
- formularios, porcentajes, factores salariales o resoluciones solo mencionados en la skill general;
- obligaciones universales como «mínimo cinco fuentes», «tres tablas» o «embed social» si el QA y el corpus COL no las exigen;
- afirmaciones de producto: la única autoridad de landings es `data/productos_col.json`.
