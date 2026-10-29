# Verificación de vuelta en WordPress (lecciones medidas)

Referencia de `skills/ie-col-blog/SKILL.md`. Cargar cuando haya que LEER lo que se
escribió en WordPress, o cuando una ruta REST devuelva 404 y parezca que el plugin
no está.

## Lectura de vuelta en WordPress (verificado 2026-10-22)

Tres rutas distintas viven en bases distintas. Confundirlas da 404 que parecen
«el plugin no está»:

| Qué | Ruta | Base |
|---|---|---|
| Posts, categorías, tags | `/wp-json/wp/v2/...` | subpath del subsitio |
| Abilities (`ewpa/*`) | `/wp-json/wp-abilities/v1/abilities/<n>/run` | subpath del subsitio |

- **Colombia NO tiene `/rankmath/v1/updateMeta` ni `/rankmath/v1/getMeta`** (404
  `rest_no_route`). El SEO se escribe dentro de `create-post`/`update-post` y se **lee de
  vuelta** con `ewpa/get-rankmath` (GET `/run?input[post_id]=<id>`), que devuelve
  `titulo_seo`, `descripcion_seo`, `seo_score`, `keywords` y `schema`.
- Las claves reales de schema son `rank_math_schema_FAQPage` y
  `rank_math_schema_BlogPosting` (no `schema_Article`).
- Escribir meta por ability **no devuelve los campos escritos**: hay que leerlos aparte para
  probar que persistieron. Hacerlo siempre — el script puede imprimir «✓ escrito» y el
  schema no haber quedado.
- Los bloques `<!-- wp:html -->` vuelven de REST byte a byte iguales: comparar
  longitud y contenido es una verificación válida de que no se corrompió el HTML.

## Métodos de las abilities (verificados)

- `ewpa/create-post`, `ewpa/update-post`, `ewpa/get-post`: **POST** `/run` con cuerpo `{"input":{...}}`.
- `ewpa/get-rankmath`: **GET** `/run?input[post_id]=<id>`.
- `ewpa/update-rankmath-schema`: POST con `post_id`, `schema_type`, `schema_data`.
- Sin `/run` devuelve 404; sin el envoltorio `input`, 400.

## Enlaces: verificar antes de entregar

Un enlace roto en un artículo «listo» es un error factual para la owner. Recorrer
todos los `href` con petición real y User-Agent de navegador; Cloudflare devuelve
403 a clientes sin UA y eso NO es un enlace roto, pero un 404 sí lo es. Las fuentes
`.gov.co` (DIAN, UGPP, Ministerio de Trabajo) bloquean a clientes sin UA: **403 = fuente
bloqueada (URL válida), 404 = URL no existe** — no confundir una con la otra.
