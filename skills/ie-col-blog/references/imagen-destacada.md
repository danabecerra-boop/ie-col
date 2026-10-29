# Generar la imagen destacada con el Gateway de IA de Alegra

Referencia de `skills/ie-col-blog/SKILL.md`. Cargar antes de publicar: todo artículo
sale con imagen destacada, y el pipeline **no** falla si falta — hay que pedirla.

## Requisito

`LITELLM_API_KEY`. En esta máquina vive en `ie-col/.env`, no en el entorno del
sistema, así que `$LITELLM_API_KEY` en bash sale vacío. Leerla del `.env` y no
imprimirla nunca:

```python
def env(k):
    for l in open('.env', encoding='utf-8'):
        l = l.strip()
        if l.startswith(k + '='):
            return l.split('=', 1)[1].strip().strip('"').strip("'")
```

Comprobación de que el equipo tiene el modelo: `GET /v1/models` y buscar
`alegra-image` en la lista.

## Crear la imagen

`POST https://alegra-litellm.alegra.com/v1/images/generations`

```json
{"model": "alegra-image", "prompt": "...", "size": "1536x1024"}
```

Respuesta: `data[0].b64_json` en base64. Decodificar a `.png`.

Tamaños: `1024x1024` cuadrada · `1536x1024` horizontal (destacada, banner) ·
`1024x1536` vertical. Tarda 15–30 s. Cuesta 1–3 centavos por imagen (también por
edición).

En Git Bash, mandar el prompt **desde un archivo JSON**, no inline: las tildes
escritas en el comando llegan dañadas y el servidor responde 500.

## El prompt: qué pide IE COL

La imagen le habla al **empresario**, no al contador. Reglas medidas:

- Foto editorial hiperrealista o ilustración plana; **nunca caricaturas**.
- Escena concreta de negocio colombiano, con la herramienta o el momento del
  artículo (nómina, facturación, cierre de mes) visible y creíble.
- Paleta de marca: azul marino profundo, blanco, acento turquesa.
- **Sin texto legible**: el modelo lo escribe mal en español.
- **Sin logotipos ni marcas**: el modelo los inventa. Las piezas oficiales van por Diseño.
- Sin rostros reconocibles; si hay personas, desenfocadas o de espaldas.
- Alt text descriptivo y específico del tema.

## Revisar antes de subir

Mirar la imagen generada y confirmar: no hay texto legible, no hay logos, no hay
caricaturas, no hay rostros reconocibles, y la escena corresponde al artículo. Si
algo falla, **editar** la imagen, no generar otra desde cero.

## Editar

`POST /v1/images/edits` con `-F model=alegra-image -F prompt=... -F image=@archivo.png`.
En el prompt va solo lo que cambia y se pide que lo demás quede igual.

## Subir y asignar

```bash
python scripts/wp_publish.py --image data/imagenes/<slug>.png --alt "<alt text>"
```

Devuelve `media_id`. Luego asignarlo al borrador y **leer de vuelta**:

```python
wp._req("POST", f"/posts/{post_id}", {"featured_media": media_id, "status": "draft"})
wp.get_post(post_id)["featured_media"]   # debe coincidir
```

Verificar además que la `source_url` responda 200 y que `media_details` traiga las
dimensiones esperadas.
