#!/usr/bin/env python3
"""
IE COL · Cliente de publicación en blog.alegra.com/colombia

Publica por las ABILITIES del adaptador ewpa, que es la única vía verificada para
escribir SEO en este multisitio. Solo stdlib: no hay dependencias que instalar.

Uso:
    python3 scripts/wp_publish.py --check
    python3 scripts/wp_publish.py --taxonomies
    python3 scripts/wp_publish.py --draft data/drafts/task_001.json
    python3 scripts/wp_publish.py --draft data/drafts/task_001.json --dry-run
    python3 scripts/wp_publish.py --image data/imagenes/x.png --alt "..."

Lee WP_USER y WP_APP_PASSWORD de $IE_COL_HOME/.env (o de --env).

Garantías:
  * SIEMPRE crea con status=draft salvo que quien llama pase --estado publish,
    y ese camino solo lo usa pipeline.py tras pasar las tres compuertas.
  * Tras crear, LEE DE VUELTA el post y verifica estado, slug, imagen y SEO.
    Un id sin lectura de vuelta no cuenta como éxito.

--------------------------------------------------------------------------
LO QUE ESTE SITIO TIENE DE PARTICULAR (medido el 2026-10-22, no supuesto):
  * Las abilities se invocan en /wp-json/wp-abilities/v1/abilities/<n>/run.
    Sin /run -> 404. En POST el cuerpo va envuelto en {"input": {...}};
    mandar el objeto pelado devuelve 400 «input no es del tipo object».
  * EL MÉTODO HTTP CAMBIA POR ABILITY y hay que respetarlo:
        POST   create-post, update-post, get-post, get-media, clear-cache,
               upload-image, update-rankmath-schema, get-post-meta, delete? no existe
        GET    get-rankmath, get-posts          (con input[clave]=valor en query)
    Usar el método equivocado devuelve 405 rest_ability_invalid_method. Es la
    trampa más fácil de pisar: una ability de lectura puede ser POST y otra GET.
  * Rank Math SÍ tiene endpoint propio, pero el nombre importa: la ruta es
    rankmath/v1/updateMeta (SIN guion bajo). rank_math/v1/updateMeta y
    rank-math/v1/updateMeta devuelven 404 — de ahí salió la conclusión errónea,
    escrita durante meses en este archivo, de que "no existía". Existe y es la
    ÚNICA forma de escribir todo lo que no sea título/descripción:
      rank_math_focus_keyword, rank_math_robots, rank_math_advanced_robots,
      rank_math_primary_category, rank_math_pillar_content, rank_math_snippet_type,
      rank_math_breadcrumb_title, rank_math_facebook_*, rank_math_twitter_*
    meta_title / meta_description siguen viajando en create-post/update-post.
    El schema se escribe aparte con update-rankmath-schema.
    OJO: updateMeta SOBRESCRIBE el meta que no le mandes; hay que enviar el
    conjunto completo en cada llamada (por eso escribir_seo() arma uno solo).
    getMeta no existe (404): para leer se usa la ability ewpa/get-rankmath.
  * No hay delete-post: una prueba se manda a la papelera por REST
    (DELETE /wp/v2/posts/<id>).
  * Cloudflare devuelve 403 Error 1010 a clientes sin User-Agent de navegador.
  * Los medios se suben por REST (/wp/v2/media), no por la ability: upload-image
    solo acepta una URL externa y el pipeline genera archivos locales.
    La ability devuelve la imagen convertida a .webp, así que la URL final no
    tiene la misma extensión que el archivo subido.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

TIMEOUT = 90
MIME_BY_EXT = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".avif": "image/avif",
}

# Cloudflare del sitio bloquea firmas de cliente no-navegador (Error 1010).
USER_AGENT = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")

IDIOMA_SCHEMA = "es-CO"
AUTOR_SCHEMA = "Alegra Colombia"
# Regla del equipo, la misma de CRI y DOM: ningún artículo sale con Rank Math por
# debajo de 82. El score lo calcula Rank Math al guardar, en el servidor, y sí se
# puede leer por API (vive en la raíz de `ewpa/get-rankmath`, NO dentro de `seo`).
# Referencia medida el 22-10-2026: el post 231164 publicado puntúa 81 y el borrador
# 233617 puntuaba 0 mientras no se le escribieran los metadatos completos.
SCORE_MINIMO = int(os.environ.get("IE_COL_SCORE_MINIMO") or 82)

# Método HTTP exigido por cada ability, medido contra el sitio.
METODO = {
    "ewpa/create-post": "POST",
    "ewpa/update-post": "POST",
    "ewpa/get-post": "POST",
    "ewpa/get-media": "POST",
    "ewpa/clear-cache": "POST",
    "ewpa/upload-image": "POST",
    "ewpa/update-rankmath-schema": "POST",
    "ewpa/get-post-meta": "POST",
    "ewpa/get-rankmath": "GET",
    "ewpa/get-posts": "GET",
}


def load_env(path: str) -> dict:
    """Lee un .env. La PRIMERA aparición de cada clave gana (evita duplicados)."""
    env: dict = {}
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip()
            if key not in env:
                env[key] = val
    return env


def _recortar(texto: str, limite: int) -> str:
    t = (texto or "").strip()
    if len(t) <= limite:
        return t
    return t[:limite].rsplit(" ", 1)[0]


def _migas(h1: str) -> str:
    """Etiqueta de miga de pan: la parte del H1 antes de los dos puntos."""
    t = (h1 or "").strip()
    return _recortar(t.split(":")[0].strip() or t, 60)


def normalize_password(user: str, value: str) -> str:
    """La Application Password son 24 chars + 5 espacios. Si viene ya codificada
    como base64("usuario:clave"), la decodifica (error frecuente de copiado)."""
    try:
        decoded = base64.b64decode(value, validate=True).decode("utf-8")
        if ":" in decoded and decoded.split(":", 1)[0].strip() == user:
            return decoded.split(":", 1)[1]
    except Exception:
        pass
    return value


class WordPress:
    def __init__(self, base_url: str, user: str, password: str):
        self.base = base_url.rstrip("/")
        token = base64.b64encode(f"{user}:{password}".encode()).decode()
        self.auth = f"Basic {token}"

    # -- plomería --------------------------------------------------------- #
    def _raw(self, url: str, method: str, data=None, ctype="application/json", extra=None):
        headers = {"Authorization": self.auth, "Accept": "application/json",
                   "User-Agent": USER_AGENT}
        if data is not None:
            headers["Content-Type"] = ctype
        if extra:
            headers.update(extra)
        req = urllib.request.Request(url, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
                body = resp.read().decode("utf-8", "replace")
                try:
                    return resp.status, (json.loads(body) if body else {})
                except json.JSONDecodeError:
                    return resp.status, {"_raw": body[:400]}
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", "replace")
            try:
                return exc.code, json.loads(body)
            except Exception:
                return exc.code, {"_raw": body[:400]}
        except Exception as exc:  # red, DNS, timeout
            return 0, {"_error": str(exc)}

    def _req(self, method: str, path: str, payload=None):
        """REST de WordPress (/wp-json/wp/v2)."""
        data = json.dumps(payload).encode() if payload is not None else None
        return self._raw(f"{self.base}/wp-json/wp/v2{path}", method, data)

    def ability(self, nombre: str, entrada: dict):
        """Invoca una ability respetando el método que exige.

        El método no se adivina: sale de METODO, que se midió contra el sitio.
        Si la ability no está en la tabla se prueba POST, que es el caso
        mayoritario de las de escritura.
        """
        metodo = METODO.get(nombre, "POST")
        url = f"{self.base}/wp-json/wp-abilities/v1/abilities/{nombre}/run"
        if metodo == "GET":
            # En GET los parámetros van como input[clave]=valor; un objeto JSON
            # en la query no se interpreta y la ability responde 400.
            q = {}
            for k, v in entrada.items():
                q[f"input[{k}]"] = json.dumps(v) if isinstance(v, (list, dict)) else v
            return self._raw(f"{url}?{urllib.parse.urlencode(q)}", "GET")
        return self._raw(url, "POST", json.dumps({"input": entrada}).encode())

    # -- API -------------------------------------------------------------- #
    def me(self):
        return self._req("GET", "/users/me?context=edit")

    def get_post(self, post_id: int):
        """Lectura por ability (POST). Devuelve la forma post_title/post_content/..."""
        return self.ability("ewpa/get-post", {"post_id": int(post_id)})

    def get_post_rest(self, post_id: int):
        """Lectura por REST. Necesaria para leer el HTML CRUDO tal como se guardó:
        la ability devuelve el contenido ya renderizado y sirve para verificar
        qué se ve, no qué se guardó."""
        return self._req("GET", f"/posts/{post_id}?context=edit")

    def find_by_slug(self, slug: str):
        q = urllib.parse.urlencode({"slug": slug, "status": "draft,publish,pending,future",
                                    "context": "edit"})
        return self._req("GET", f"/posts?{q}")

    def categories(self):
        return self._req("GET", "/categories?per_page=100")

    def tags(self):
        return self._req("GET", "/tags?per_page=100&orderby=count&order=desc")

    def upload_media(self, path: str, alt: str = "", caption: str = ""):
        """Sube un archivo a la biblioteca por REST y le asigna alt text."""
        filename = os.path.basename(path)
        mime = MIME_BY_EXT.get(os.path.splitext(filename)[1].lower(),
                               "application/octet-stream")
        with open(path, "rb") as fh:
            data = fh.read()
        url = f"{self.base}/wp-json/wp/v2/media"
        status, media = self._raw(url, "POST", data, ctype=mime,
                                  extra={"Content-Disposition":
                                         f'attachment; filename="{filename}"'})
        if status not in (200, 201) or not isinstance(media, dict) or not media.get("id"):
            return status, media
        if alt or caption:
            body = {}
            if alt:
                body["alt_text"] = alt
            if caption:
                body["caption"] = caption
            st2, updated = self._req("POST", f"/media/{media['id']}", body)
            if st2 == 200 and isinstance(updated, dict) and updated.get("id"):
                media = updated  # la respuesta del POST es la verdad
        return status, media

    def rankmath(self, post_id: int):
        return self.ability("ewpa/get-rankmath", {"post_id": int(post_id)})

    def escribir_schema(self, post_id: int, schema_type: str, schema_data: dict):
        return self.ability("ewpa/update-rankmath-schema",
                            {"post_id": int(post_id), "schema_type": schema_type,
                             "schema_data": schema_data})

    def purgar_cache(self, post_id: int = None):
        entrada = {"post_id": int(post_id)} if post_id else {}
        return self.ability("ewpa/clear-cache", entrada)

    def update_meta_rankmath(self, post_id: int, meta: dict):
        """Escribe meta de Rank Math. La ruta lleva el namespace SIN guion bajo."""
        return self._raw(f"{self.base}/wp-json/rankmath/v1/updateMeta", "POST",
                         json.dumps({"objectID": int(post_id), "objectType": "post",
                                     "meta": meta}).encode())

    def crear(self, payload: dict):
        return self.ability("ewpa/create-post", payload)

    def actualizar(self, payload: dict):
        return self.ability("ewpa/update-post", payload)


# --------------------------------------------------------------------------- #
# SEO
# --------------------------------------------------------------------------- #
def _faq_items(faqs: list) -> list:
    return [{"@type": "Question", "name": q.get("pregunta", ""),
             "acceptedAnswer": {"@type": "Answer", "text": q.get("respuesta", "")}}
            for q in (faqs or []) if q.get("pregunta")]


def _meta_rankmath(draft: dict) -> dict:
    """Arma el bloque completo de meta de Rank Math.

    updateMeta sobrescribe las claves que no recibe, así que este dict tiene que
    ir COMPLETO en cada llamada. Todo lo que se escribe acá es lo que el QA y
    ewpa/get-rankmath verifican después.
    """
    kw = (draft.get("keyword_principal") or draft.get("focus_keyword") or "").strip()
    titulo = (draft.get("meta_title") or "").strip()
    desc = (draft.get("meta_description") or "").strip()
    cat = draft.get("categoria_id")
    meta = {
        "rank_math_robots": ["index", "follow"],
        "rank_math_advanced_robots": {"max-snippet": -1, "max-image-preview": "large",
                                      "max-video-preview": -1},
    }
    if kw:
        meta["rank_math_focus_keyword"] = kw
    if titulo:
        meta["rank_math_title"] = titulo
        meta["rank_math_facebook_title"] = titulo
        meta["rank_math_twitter_title"] = titulo
    if desc:
        meta["rank_math_description"] = desc
        meta["rank_math_facebook_description"] = desc
        meta["rank_math_twitter_description"] = desc
        meta["rank_math_twitter_use_facebook"] = "on"
    if cat:
        meta["rank_math_primary_category"] = int(cat)
    if draft.get("faqs") or draft.get("faq_schema_jsonld"):
        meta["rank_math_snippet_type"] = "faq"
    if titulo or kw:
        meta["rank_math_breadcrumb_title"] = (kw or titulo)[:80]
    return meta


def escribir_seo(wp: WordPress, post_id: int, draft: dict, canonica: str) -> tuple:
    """Escribe TODO el SEO: meta de Rank Math + schema. Devuelve (ok, detalle).

    El título y la descripción viajan también en create-post/update-post, pero
    eso solo cubre dos campos: focus keyword, robots, snippet FAQ, categoría
    principal, pillar y OG/Twitter NO tienen campo en la ability y sin
    updateMeta quedan vacíos. Ese fue el bug real del 22-10-2026: el borrador
    salió con seo_score 0 y sin keyword porque esta función solo escribía schema.
    """
    hechos = []
    ok = True

    meta = _meta_rankmath(draft)
    st, res = wp.update_meta_rankmath(post_id, meta)
    hechos.append(f"Rank Math ({len(meta)} campos): HTTP {st}")
    ok = ok and st == 200

    # Se lee de vuelta: el HTTP 200 no prueba que el meta quedara escrito.
    st_r, rm = wp.rankmath(post_id)
    if st_r == 200 and isinstance(rm, dict):
        faltan = []
        if meta.get("rank_math_focus_keyword") and not (rm.get("keywords") or "").strip():
            faltan.append("focus keyword")
        if not (rm.get("titulo_seo") or "").strip():
            faltan.append("título SEO")
        if not (rm.get("descripcion_seo") or "").strip():
            faltan.append("meta descripción")
        if not rm.get("robots"):
            faltan.append("robots")
        if meta.get("rank_math_snippet_type") and not (rm.get("snippet_type") or "").strip():
            faltan.append("snippet FAQ")
        if faltan:
            ok = False
            hechos.append("⚠ verificación Rank Math: falta " + ", ".join(faltan))
    else:
        ok = False
        hechos.append(f"⚠ no se pudo releer Rank Math (HTTP {st_r})")

    faq = _faq_items(draft.get("faqs"))
    if faq:
        st, res = wp.escribir_schema(post_id, "FAQPage", {
            "@context": "https://schema.org", "@type": "FAQPage",
            "metadata": {"title": "Preguntas frecuentes", "isPrimary": True,
                         "type": "FAQPage"},
            "mainEntity": faq})
        hechos.append(f"FAQPage ({len(faq)} preguntas): HTTP {st}")
        ok = ok and st == 200
    st, res = wp.escribir_schema(post_id, "BlogPosting", {
        "@context": "https://schema.org", "@type": "BlogPosting",
        "metadata": {"title": "Artículo", "isPrimary": not faq, "type": "BlogPosting"},
        "headline": draft.get("h1"),
        "description": draft.get("meta_description"),
        "inLanguage": draft.get("idioma_schema") or IDIOMA_SCHEMA,
        "mainEntityOfPage": {"@type": "WebPage", "@id": canonica},
        "author": {"@type": "Organization", "name": AUTOR_SCHEMA},
        "publisher": {"@type": "Organization", "name": AUTOR_SCHEMA}})
    hechos.append(f"BlogPosting: HTTP {st}")
    ok = ok and st == 200

    # --- SCORE >= SCORE_MINIMO ---------------------------------------------------------
    # Escribir los campos no garantiza el puntaje: el score lo calcula Rank Math con
    # sus propias reglas (densidad, longitud, enlaces, imágenes, keyword en el
    # contenido). Se lee al final, cuando el meta y el schema ya están puestos, y se
    # deja escrito en el borrador para que el pipeline y el aviso lo muestren.
    #
    # OJO: en un borrador recién creado Rank Math todavía NO lo calculó (vale 0) y no
    # hay API que lo compute: se calcula al abrir el editor. Escribirlo a mano con
    # rankmath/v1/updateSeoScore sería falsificar la métrica. Por eso acá solo se
    # reporta; quien decide es `score_seo.evaluar()` en el pipeline, que distingue
    # «cumple», «bloquea» y «sin confirmar».
    st_s, rm_f = wp.rankmath(post_id)
    score = 0
    if isinstance(rm_f, dict):
        try:
            score = int(rm_f.get("seo_score") or 0)
        except (TypeError, ValueError):
            score = 0
    draft["seo_score"] = score
    if score >= SCORE_MINIMO:
        hechos.append(f"score {score} ≥ {SCORE_MINIMO} ✓")
    elif score:
        hechos.append(f"⚠ score {score} < {SCORE_MINIMO}")
    else:
        hechos.append("score pendiente (Rank Math lo calcula al abrir el editor)")
    return ok, "; ".join(hechos)


# --------------------------------------------------------------------------- #
# Comandos
# --------------------------------------------------------------------------- #
def cmd_check(wp: WordPress) -> int:
    status, me = wp.me()
    if status != 200:
        print(f"✗ credencial inválida ({status}): {json.dumps(me, ensure_ascii=False)[:300]}")
        return 1
    caps = me.get("capabilities", {})
    need = ["edit_posts", "upload_files", "manage_categories"]
    print(f"✓ credencial OK · usuario={me.get('slug')} · rol={me.get('roles')}")
    missing = [c for c in need if not caps.get(c)]
    print(f"  capabilities: {'todas presentes' if not missing else f'FALTAN {missing}'}")

    # La matriz de métodos se comprueba en vivo: si el adaptador cambia, esto lo dice.
    st_r, _ = wp.rankmath(1)     # GET
    st_p, _ = wp.get_post(1)     # POST
    print(f"  abilities · get-rankmath(GET)={st_r} · get-post(POST)={st_p}"
          f"{'  ⚠ el adaptador cambió de método' if 405 in (st_r, st_p) else ''}")
    return 0 if not missing else 1


def cmd_taxonomies(wp: WordPress) -> int:
    st, cats = wp.categories()
    if st != 200 or not isinstance(cats, list):
        print(f"✗ no se pudieron leer las categorías ({st})")
        return 1
    print("=== CATEGORÍAS ===")
    for c in cats:
        print(f"  {c['id']:>6}  {c['name']}  ({c['slug']})  [{c.get('count')} posts]")
    st, tags = wp.tags()
    print("\n=== TAGS MÁS USADOS ===")
    for t in (tags if isinstance(tags, list) else [])[:25]:
        print(f"  {t['id']:>6}  {t['name']}  [{t.get('count')}]")
    return 0


def _canonica(wp: WordPress, draft: dict, slug: str) -> str:
    return draft.get("url_canonica") or f"{wp.base}/{slug}/"


def cmd_draft(wp: WordPress, path: str, dry_run: bool, estado: str = "draft") -> int:
    if not os.path.exists(path):
        print(f"✗ no existe el borrador: {path}")
        return 1
    try:
        draft = json.load(open(path, encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"✗ JSON inválido en {path}: {exc}")
        return 1

    slug = draft.get("slug") or ""
    if str(draft.get("accion", "")).lower() == "actualizar" and draft.get("wp_post_id"):
        if not slug.endswith("-revision"):
            slug = f"{slug}-revision"
        print(f"  ℹ ACTUALIZAR: el post vivo {draft['wp_post_id']} NO se toca.")
        print(f"    La versión nueva se gestiona como borrador: slug={slug}")

    payload = {
        "title": draft.get("h1") or draft.get("meta_title") or draft.get("title"),
        "content": draft.get("html") or draft.get("content"),
        "slug": slug,
        "status": estado,
        "excerpt": draft.get("meta_description", ""),
        "meta_title": draft.get("meta_title"),
        "meta_description": draft.get("meta_description"),
    }
    if draft.get("keyword_principal"):
        payload["meta_title"] = payload["meta_title"] or draft.get("h1")
    if draft.get("categoria_id"):
        payload["categories"] = [int(draft["categoria_id"])]
    if draft.get("tag_ids"):
        payload["tags"] = draft["tag_ids"]
    # El autor editorial del blog es SIEMPRE Dana Becerra (109). Un borrador que traiga otro
    # autor_id —copiado del post vivo, por ejemplo— deja la pieza a nombre de quien no la
    # escribió: así quedó el 233643 con el autor 99. Para esto no se confía en el draft.
    AUTOR_EDITORIAL = 109
    _autor = draft.get("autor_id")
    if _autor and int(_autor) != AUTOR_EDITORIAL:
        print(f"  ⚠ el borrador pedía autor_id={_autor}; se fuerza el autor editorial "
              f"{AUTOR_EDITORIAL}")
    payload["author_id"] = AUTOR_EDITORIAL

    for k in ("title", "content", "slug"):
        if not payload.get(k):
            print(f"✗ el draft no trae '{k}' — abortando")
            return 1
    payload = {k: v for k, v in payload.items() if v not in (None, "", [], {})}

    # Anti-canibalización. Re-ejecutar el pipeline tiene que ACTUALIZAR su propio
    # borrador, no llenar el sitio de duplicados; pero un post vivo con ese slug no
    # se sobrescribe nunca.
    st, existing = wp.find_by_slug(slug)
    actualizar_id = None
    if st == 200 and isinstance(existing, list) and existing:
        ex = existing[0]
        if ex.get("status") == "draft":
            actualizar_id = ex["id"]
            print(f"  ℹ ya existe como borrador (id={actualizar_id}) — se actualiza en vez de duplicar")
        else:
            print(f"✗ ya existe un post PUBLICADO con slug '{slug}': id={ex['id']} "
                  f"status={ex['status']}")
            print("  Anti-canibalización: no se sobrescribe contenido vivo.")
            return 2

    if dry_run:
        print("— DRY RUN — payload que se enviaría:")
        print(json.dumps({k: (v[:120] + "…" if isinstance(v, str) and len(v) > 120 else v)
                          for k, v in payload.items()}, ensure_ascii=False, indent=2))
        return 0

    # Imagen destacada: obligatoria en el pipeline IE COL
    img = draft.get("imagen") or {}
    # Guarda: el borrador de una ACTUALIZAR suele heredar del post vivo su featured_media.
    # Reusarla hace que el pipeline imprima «imagen ya en la biblioteca (no se resube)» y la
    # pieza salga con la portada vieja — que es justo lo que se reportó del 233643. Si la
    # imagen del borrador es la misma que ya tiene el post, no es una portada nueva: se para.
    if img.get("media_id") and draft.get("wp_post_id"):
        _st_v, _vivo = wp.get_post(int(draft["wp_post_id"]))
        if (_st_v == 200 and isinstance(_vivo, dict)
                and _vivo.get("featured_image") == img.get("media_id")):
            print(f"  ✗ la imagen {img['media_id']} es la MISMA portada que ya tiene el post "
                  f"{draft['wp_post_id']}: no hay portada nueva. Se aborta.")
            print("     Generá la imagen con scripts/imagen.py y poné su archivo en el draft.")
            return 1
    if img.get("media_id"):
        st_m, media = wp._req("GET", f"/media/{img['media_id']}")
        if st_m == 200 and isinstance(media, dict) and media.get("id"):
            print(f"  ✓ imagen ya en la biblioteca · media_id={media['id']} (no se resube)")
            payload["featured_image_id"] = media["id"]
    if img.get("archivo") and not payload.get("featured_image_id"):
        if not os.path.exists(img["archivo"]):
            print(f"✗ no existe la imagen: {img['archivo']}")
            return 1
        alt = img.get("alt") or payload.get("title", "")
        st_i, media = wp.upload_media(img["archivo"], alt=alt)
        if st_i not in (200, 201) or not isinstance(media, dict) or not media.get("id"):
            print(f"✗ fallo al subir la imagen ({st_i}): "
                  f"{json.dumps(media, ensure_ascii=False)[:300]}")
            return 1
        payload["featured_image_id"] = media["id"]
        print(f"  ✓ imagen subida · media_id={media['id']} · alt={alt!r}")
    elif not img.get("media_id") and not img.get("archivo"):
        print("  ⚠ AVISO: el borrador no trae imagen — se publicará SIN imagen destacada.")

    if actualizar_id:
        payload["post_id"] = actualizar_id
        st, created = wp.actualizar(payload)
        pid = actualizar_id
    else:
        st, created = wp.crear(payload)
        pid = created.get("post_id") if isinstance(created, dict) else None
    if st not in (200, 201) or not pid:
        print(f"✗ fallo al {'actualizar' if actualizar_id else 'crear'} ({st}): "
              f"{json.dumps(created, ensure_ascii=False)[:400]}")
        return 1

    # VERIFICACIÓN OBLIGATORIA: leer de vuelta
    st2, back = wp.get_post(pid)
    if st2 != 200 or not isinstance(back, dict):
        print(f"✗ creado id={pid} pero no se pudo leer de vuelta ({st2})")
        return 1
    if back.get("post_status") != estado:
        print(f"✗ ABIERTO id={pid} con status={back.get('post_status')} — se pidió {estado}"
              f"{' (¡se publicó algo que debía quedar como borrador!)' if estado == 'draft' else ''}")
        return 1

    canonica = _canonica(wp, draft, slug)
    ok_seo, detalle = escribir_seo(wp, pid, draft, canonica)

    admin = f"{wp.base}/wp-admin/post.php?post={pid}&action=edit"
    print("✓ draft creado y verificado")
    print(f"    id             = {pid}")
    print(f"    status         = {back.get('post_status')}")
    print(f"    autor          = {back.get('post_author')}")
    print(f"    categorías     = {back.get('categories')}")
    print(f"    imagen         = {back.get('featured_image') or '—'}")
    print(f"    seo            = {back.get('meta_title')!r}")
    print(f"    schema         = {detalle if ok_seo else '⚠ ' + detalle}")
    print(f"    revisar        = {admin}")

    # El SEO escrito se relee por su propia ability: create-post devuelve ok aunque
    # el meta no haya quedado, así que la lectura es la única prueba.
    st_rm, rm = wp.rankmath(pid)
    if st_rm == 200 and isinstance(rm, dict):
        print(f"    rank math      = título={rm.get('titulo_seo')!r} "
              f"score={rm.get('seo_score')} schemas={list((rm.get('schema') or {}))}")
        if payload.get("meta_title") and rm.get("titulo_seo") != payload["meta_title"]:
            print("    ✗ el título SEO NO quedó guardado")
            ok_seo = False
    else:
        print(f"    ✗ no se pudo releer Rank Math ({st_rm})")
        ok_seo = False

    # El extracto debe reflejar la meta descripción vigente.
    dm = draft.get("meta_description") or ""
    st_e, ex = wp.get_post_rest(pid)
    if dm and st_e == 200 and isinstance(ex, dict):
        if (ex.get("excerpt", {}).get("raw") or "").strip() != dm.strip():
            wp._req("POST", f"/posts/{pid}", {"excerpt": dm})
            print("  extracto re-sincronizado con la meta descripción")

    st_c, _ = wp.purgar_cache(pid)
    print(f"  caché: {'purgada' if st_c == 200 else f'no confirmada (HTTP {st_c})'}")

    # Estado del pipeline
    home = os.environ.get("IE_COL_HOME", os.getcwd())
    state_path = os.path.join(home, "data", "estado.json")
    try:
        state = json.load(open(state_path, encoding="utf-8")) if os.path.exists(state_path) else {}
        reg = {"task_id": draft.get("tarea_id"), "wp_post_id": pid,
               "media_id": payload.get("featured_image_id"),
               "url_admin": admin, "slug": back.get("permalink") or canonica,
               "semaforo": draft.get("semaforo", "desconocido"),
               "estado": back.get("post_status"),
               "fecha": datetime.now().isoformat(timespec="seconds")}
        # Upsert por wp_post_id: re-procesar el mismo borrador no acumula entradas.
        pubs = [x for x in state.get("publicaciones", []) if x.get("wp_post_id") != pid]
        pubs.append(reg)
        state["publicaciones"] = pubs
        os.makedirs(os.path.dirname(state_path), exist_ok=True)
        json.dump(state, open(state_path, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(f"    estado:  {state_path}")
    except Exception as exc:
        print(f"    AVISO: no se pudo actualizar estado.json: {exc}")

    return 0 if ok_seo else 3


def cmd_aplicar(wp: WordPress, draft_path: str, post_id: int, dry_run: bool) -> int:
    """Aplica un borrador a un post VIVO, conservando su slug y su estado.

    ⚠️ Es la ÚNICA ruta de este cliente que escribe sobre contenido publicado.
    Existe porque la owner aprueba explícitamente el reemplazo. No se invoca
    nunca desde el pipeline ni desde el cron.
    """
    draft = json.load(open(draft_path, encoding="utf-8"))
    st, vivo = wp.get_post_rest(post_id)
    if st != 200 or not isinstance(vivo, dict):
        print(f"✗ no se pudo leer el post {post_id} (HTTP {st})")
        return 1

    # Respaldo OBLIGATORIO antes de tocar contenido publicado: esta es la unica ruta
    # del cliente que sobrescribe un post vivo. Sin copia no hay vuelta atras y la
    # decision de la owner no seria reversible.
    try:
        _carpeta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "data", "backups")
        os.makedirs(_carpeta, exist_ok=True)
        _sello = datetime.now().strftime("%Y%m%d_%H%M%S")
        _ruta_back = os.path.join(_carpeta, f"post_{post_id}_{_sello}.json")
        json.dump(vivo, open(_ruta_back, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        print(f"  respaldo   : {_ruta_back}")
        back = _ruta_back
    except Exception as _e:
        print(f"✗ no se pudo respaldar el post {post_id}: {_e}")
        print("  se ABORTA: no se escribe sobre contenido publicado sin copia de seguridad")
        return 1

    print(f"  post vivo  : {post_id} · status={vivo.get('status')} · slug={vivo.get('slug')}")
    print(f"  slug       : se CONSERVA {vivo.get('slug')} (no se cambia)")
    print(f"  status     : se CONSERVA {vivo.get('status')} (no se pasa a draft)")
    if dry_run:
        print("  — DRY RUN — no se escribió nada")
        return 0

    # AUTOR: siempre Dana Becerra (109). `cmd_draft` ya lo fuerza al crear, pero al refrescar
    # un post viejo el autor se quedaba en el original —el artículo pasaba a nombre de quien
    # lo escribió hace tres años—. Dana lo pidió explícito el 29-10-2026: todo el contenido
    # del blog va a su nombre, se cree o se actualice.
    payload = {"post_id": post_id, "title": draft.get("h1"),
               "content": draft.get("html"), "excerpt": draft.get("meta_description"),
               "meta_title": draft.get("meta_title"),
               "meta_description": draft.get("meta_description"),
               "author_id": 109}
    img = draft.get("imagen") or {}
    if img.get("media_id"):
        payload["featured_image_id"] = img["media_id"]

    # La fecha pasa a HOY: un artículo actualizado tiene que verse actualizado.
    # No cambia el slug ni la URL (ahí cuelga la autoridad) ni el status.
    payload["post_date"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    print(f"  fecha      : pasa a HOY ({payload['post_date']} UTC) — slug y URL se conservan")

    st_u, res = wp.actualizar({k: v for k, v in payload.items() if v not in (None, "", [], {})})
    if st_u != 200:
        print(f"✗ fallo al actualizar ({st_u}): {json.dumps(res, ensure_ascii=False)[:300]}")
        return 1
    print(f"  contenido + título + extracto + SEO: HTTP {st_u}")

    ok_seo, detalle = escribir_seo(wp, post_id, draft,
                                   draft.get("url_canonica") or f"{wp.base}/{vivo['slug']}/")
    print(f"  schema: {detalle}")

    st2, back = wp.get_post_rest(post_id)
    print(f"  ✓ verificado: status={back.get('status')} · slug={back.get('slug')}")
    wp.purgar_cache(post_id)
    print(f"  revisar: {wp.base}/wp-admin/post.php?post={post_id}&action=edit")

    # Registro de la escritura: es lo que lee notificar.py para saber si la actualización
    # quedó EN VIVO o sigue esperando aprobación. Sin esta línea el aviso contradice a
    # WordPress —pasó el 29-10-2026 («NO aplicado» sobre un post ya actualizado) y el
    # 28-10-2026 al revés («listo» sobre un post intacto).
    if st2 == 200:
        try:
            _st_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "data", "estado.json")
            _estado = (json.load(open(_st_path, encoding="utf-8"))
                       if os.path.exists(_st_path) else {})
            _reg = {
                "task_id": draft.get("tarea_id"),
                "accion": "ACTUALIZAR",
                "wp_post_id": post_id,
                "media_id": payload.get("featured_image_id") or vivo.get("featured_media"),
                "url_admin": f"{wp.base}/wp-admin/post.php?post={post_id}&action=edit",
                "slug": back.get("link") or "",
                "semaforo": (draft.get("semaforo") or back.get("status") or "").lower(),
                "estado": "actualizado",
                "fecha": datetime.now().isoformat(timespec="seconds"),
            }
            import re as _re
            _m = _re.search(r"score\s+(\d+)", str(detalle or ""))
            if _m:
                _reg["score_rankmath"] = int(_m.group(1))
            _pubs = [x for x in (_estado.get("publicaciones") or [])
                     if x.get("wp_post_id") != post_id]
            _pubs.append(_reg)
            _estado["publicaciones"] = _pubs
            os.makedirs(os.path.dirname(_st_path), exist_ok=True)
            json.dump(_estado, open(_st_path, "w", encoding="utf-8"),
                      ensure_ascii=False, indent=2)
            print(f"  estado     : registrado en data/estado.json (actualizado)")
        except Exception as _exc:
            print(f"    AVISO: no se pudo registrar en estado.json: {_exc}")

    return 0 if st2 == 200 and back.get("status") == vivo.get("status") and ok_seo else 1


def cmd_image(wp: WordPress, path: str, alt: str) -> int:
    if not os.path.exists(path):
        print(f"✗ no existe la imagen: {path}")
        return 1
    if not alt:
        print("✗ --alt es obligatorio: el pipeline exige alt text con la keyword")
        return 1
    st, media = wp.upload_media(path, alt=alt)
    if st not in (200, 201) or not isinstance(media, dict) or not media.get("id"):
        print(f"✗ fallo ({st}): {json.dumps(media, ensure_ascii=False)[:300]}")
        return 1
    print("✓ imagen subida a la biblioteca de medios")
    print(f"    media_id = {media['id']}")
    print(f"    url      = {media.get('source_url')}")
    print(f"    alt      = {media.get('alt_text')!r}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="IE COL · cliente WordPress (abilities)")
    ap.add_argument("--env", default=os.path.join(os.environ.get("IE_COL_HOME", "."), ".env"))
    ap.add_argument("--check", action="store_true", help="validar credencial y abilities")
    ap.add_argument("--taxonomies", action="store_true", help="listar categorías y tags")
    ap.add_argument("--draft", metavar="JSON", help="crear draft desde un JSON del pipeline")
    ap.add_argument("--estado", choices=["draft", "publish"], default="draft")
    ap.add_argument("--aplicar", metavar="POST_ID", type=int,
                    help="⚠️ aplicar un --draft a un post VIVO conservando slug y estado")
    ap.add_argument("--image", metavar="ARCHIVO", help="subir una imagen a la biblioteca")
    ap.add_argument("--alt", default="", help="alt text (obligatorio con --image)")
    ap.add_argument("--dry-run", action="store_true", help="no escribe en WordPress")
    args = ap.parse_args()

    if not os.path.exists(args.env):
        print(f"✗ no existe {args.env}")
        return 1
    env = load_env(args.env)
    user = env.get("WP_USER", "")
    pwd = normalize_password(user, env.get("WP_APP_PASSWORD", ""))
    site = env.get("WP_SITE_URL", "https://blog.alegra.com/colombia")
    if not user or not pwd:
        print("✗ WP_USER / WP_APP_PASSWORD vacíos en el .env")
        return 1

    wp = WordPress(site, user, pwd)
    if args.check:
        return cmd_check(wp)
    if args.taxonomies:
        return cmd_taxonomies(wp)
    if args.aplicar:
        if not args.draft:
            print("✗ --aplicar requiere --draft <json>")
            return 1
        return cmd_aplicar(wp, args.draft, args.aplicar, args.dry_run)
    if args.draft:
        return cmd_draft(wp, args.draft, args.dry_run, args.estado)
    if args.image:
        return cmd_image(wp, args.image, args.alt)
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
