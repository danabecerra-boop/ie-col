# SEO audit — aplicación a IE COL

Esta referencia incorpora el marco de `seo-audit.skill` al flujo IE COL. No reemplaza el QA editorial/factual ni autoriza publicar.

## Orden de revisión

1. Crawlabilidad e indexación.
2. Fundamentos técnicos.
3. SEO on-page.
4. Calidad y utilidad del contenido.
5. Autoridad e interlinking.

## Evidencia técnica

- Revisar robots.txt, sitemap XML, canonicals, redirecciones, noindex, HTTPS, consistencia de trailing slash y URLs dentro de `/colombia/`.
- Separar problemas del blog de problemas de las landings de producto en `/colombia/`.
- Comprobar enlaces HTTP reales antes de afirmar que una landing o calculadora existe.
- Para Core Web Vitals, medir LCP < 2,5 s, INP < 200 ms y CLS < 0,1 cuando haya acceso a datos reales. No inventar métricas.
- Comprobar experiencia móvil, tamaños táctiles, imágenes responsive, lazy loading, formatos modernos y peso de portada.

## Schema: no concluir desde HTML estático

`web_extract`, `curl` y extracción REST pueden omitir JSON-LD inyectado por Rank Math o JavaScript. Para verificar schema usar navegador/CDP sobre la página renderizada, Rich Results Test o un crawler que ejecute JavaScript. El pipeline debe distinguir «no detectado por esta herramienta» de «no existe».

## On-page

Por página revisar:

- un H1 y jerarquía H1 → H2 → H3;
- keyword e intención alineadas entre H1, título, slug, descripción y contenido;
- título único, normalmente 50–60 caracteres cuando sea posible;
- meta descripción única, clara y cercana a 150–160 caracteres sin truncar el beneficio;
- keyword en el primer tramo de forma natural;
- imágenes con nombre descriptivo, alt útil, compresión y formato responsive;
- anchors descriptivos y enlaces internos existentes, sin sobreoptimización;
- canibalización contra el mapa editorial y el sitemap.

Los límites de caracteres son guías SEO, no sustituyen el criterio del tema ni permiten sacrificar precisión factual.

## Calidad y confianza

Evaluar experiencia demostrable, ejemplos prácticos, fuentes primarias, autoría visible, fecha de actualización, contacto y transparencia. Cada afirmación fiscal o laboral debe conservar URL, cita, fecha, vigencia, jurisdicción y base legal según `data/regulatory-facts.md`.

## Hallazgos

Cada hallazgo debe registrar:

- problema;
- impacto: alto, medio o bajo;
- evidencia reproducible;
- recomendación concreta;
- prioridad;
- si requiere modificación del contenido, WordPress, configuración o infraestructura.

## Restricciones IE COL

- No imponer reglas específicas de República Dominicana, México o Costa Rica.
- No importar calendarios, calculadoras, cifras ni productos sin verificación colombiana.
- No afirmar «sin schema» basándose solo en `web_extract`.
- No publicar durante auditoría: el resultado debe ser diagnóstico o borrador.
