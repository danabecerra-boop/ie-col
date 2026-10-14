# Flujo seguro de WordPress IE Colombia

## Antes de escribir

1. Comprueba que el conector de IE Colombia esté configurado y autenticado mediante una lectura real.
2. Consulta `publish`, `draft`, `pending` y `private` para el mismo tema e intención.
3. Si actualizas una entrada, lee el post y sus metadatos antes de modificarlo.
4. Conserva ID, URL canónica, slug, estado, categoría, autor y campos no incluidos en el cambio.

Un conector visible o configurado no demuestra que la sesión funcione. Un error de OAuth, sesión revocada o lectura fallida bloquea todas las escrituras.

## Escritura

- Contenido nuevo: crea siempre como `draft`.
- Borrador existente inequívoco: actualiza el mismo ID.
- Entrada publicada: no cambies a `draft`, no elimines, no redirijas y no sobrescribas sin autorización explícita y un mecanismo de revisión seguro.
- No crees una segunda versión mediante sufijos en el slug.
- No uses conectores de otros portales o países.

## Verificación por etapas

Después de guardar:

1. Relee el post desde WordPress.
2. Confirma ID, URL, estado, categoría, slug y metadatos principales.
3. Revisa `ie-num`, estilos, tablas, responsive, CTA, enlaces internos y relacionados.
4. Confirma Rank Math y FAQPage cuando corresponda.
5. Purga o verifica caché solo cuando aplique y exista una ruta autorizada.
6. Comprueba la representación pública si el estado y el flujo lo permiten.
7. Envía la notificación al canal configurado sin mostrar el webhook.

Reporta cada etapa por separado. Si falla la notificación, conserva el trabajo y entrega el mensaje pendiente; no declares el flujo totalmente cerrado.

