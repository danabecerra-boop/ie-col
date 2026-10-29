#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verificador independiente de un post de IE COL (Colombia).

Sirve para NO tener que creerle al pipeline: lee lo que REALMENTE quedó guardado
en WordPress y lo compara contra el borrador local, campo por campo.

Uso:
    python3 scripts/verificar.py --post 233612 --draft task_001
    python3 scripts/verificar.py --post 233612          # solo lo que hay en WP
"""
import json, os, re, sys, argparse, importlib.util

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://blog.alegra.com/colombia"

OK, MAL, WARN = "  ✓", "  ✗", "  ⚠"


def cargar_wp():
    spec = importlib.util.spec_from_file_location(
        "wpp", os.path.join(HOME, "scripts", "wp_publish.py"))
    wpp = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(wpp)
    env = wpp.load_env(os.path.join(HOME, ".env"))
    return wpp, wpp.WordPress(BASE, env["WP_USER"],
                              wpp.normalize_password(env["WP_USER"], env["WP_APP_PASSWORD"]))


def texto_visible(h):
    """El texto que ve el lector, sin etiquetas ni comentarios de bloque."""
    import html as _h
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h or "", flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->\n?", " ", h, flags=re.S)
    return " ".join(_h.unescape(re.sub(r"<[^>]+>\n?", " ", h)).split())


def revisar(pid, draft_path=None):
    wpp, wp = cargar_wp()
    st, post = wp.get_post(pid)
    if st != 200:
        print(f"✗ no se pudo leer el post {pid} (HTTP {st}): "
              f"{json.dumps(post, ensure_ascii=False)[:200]}")
        return 1

    # La ability devuelve el post con claves post_title / post_content / post_status.
    # Normalizamos a la forma del REST para no depender de un solo campo.
    titulo = (post.get("post_title") or post.get("title") or "")
    slug = (post.get("post_name") or post.get("slug") or "")
    status = (post.get("post_status") or post.get("status") or "")
    featured = (post.get("featured_media") or post.get("post_thumbnail_id")
                or post.get("featured_image") or 0)
    cats = (post.get("post_category") or post.get("categories") or [])
    tags = (post.get("tags") or post.get("post_tag") or [])
    html = (post.get("post_content") or
            (post.get("content") or {}).get("raw") or
            (post.get("content") or {}).get("rendered") or "")

    # ── La ability MIENTE POR OMISIÓN en dos campos ─────────────────────────────
    # `ewpa/get-post` no devuelve `post_name` ni IDs de categoría: el slug sale None
    # y `categories` viene como NOMBRES ("Contabilidad e impuestos"), no como [2920].
    # El 22-10-2026 eso hizo que la verificación del post 233623 reportara slug vacío
    # y «categoría 2920 ≠ Contabilidad e impuestos» → dos discrepancias falsas y un
    # aviso de error a #ie-col por un borrador que estaba perfecto.
    # El REST sí trae ambos bien, así que la verdad se pide ahí.
    cats_ids = None
    slug_rest = None
    st_r, pr = wp._req("GET", f"/posts/{pid}?context=edit")
    if st_r == 200 and isinstance(pr, dict):
        slug_rest = pr.get("slug")
        cats_ids = pr.get("categories")
        slug = slug_rest or slug
        status = pr.get("status") or status
        if cats_ids:
            cats = cats_ids

    print("=" * 74)
    print(f"VERIFICACIÓN INDEPENDIENTE · post {pid}")
    print("=" * 74)
    print(f"\n【 En WordPress 】")
    print(f"{OK} status          : {status}"
          + ("   ← es borrador, no está publicado" if status == "draft" else ""))
    print(f"{OK} slug            : {slug}")
    print(f"{OK} título          : {re.sub('<[^>]+>', '', str(titulo))}")
    print(f"{OK} imagen destacada: {featured or '— NINGUNA'}")
    print(f"{OK} categorías      : {cats}")
    print(f"{OK} etiquetas       : {len(tags)} etiquetas")
    nwp = len(re.findall(r"<!-- wp:", html))
    print(f"{OK if nwp else MAL} bloques wp:    : {nwp}"
          + ("" if nwp else "   ← HTML crudo, no bloques de WordPress"))
    print(f"{OK if featured else MAL} "
          f"(sin imagen destacada el borrador NO cumple el estándar)")

    # Rank Math en COL: ewpa/get-rankmath devuelve titulo_seo, descripcion_seo,
    # seo_score, keywords y schema. No existe /rankmath/v1/updateMeta ni las
    # abilities rank-math/get-post-seo-meta de otros sitios del grupo.
    st_rm, rm = wp.rankmath(pid)
    print(f"\n【 Rank Math 】")
    if st_rm != 200 or not isinstance(rm, dict):
        print(f"{WARN} no se pudo leer Rank Math por la ability ewpa/get-rankmath "
              f"(HTTP {st_rm}). Verifícalo a ojo en el editor → panel de Rank Math.")
    else:
        for k, etq in (("titulo_seo", "meta título"), ("descripcion_seo", "meta descripción"),
                       ("keywords", "keyword principal")):
            v = rm.get(k)
            print(f"{OK if v else MAL} {etq:18s}: "
                  f"{json.dumps(v, ensure_ascii=False)[:74] if v else '— VACÍO'}")

        score = rm.get("seo_score") or 0
        if score:
            print(f"{OK if score >= 82 else MAL} puntuación SEO    : {score} "
                  f"({'cumple el umbral ≥82' if score >= 82 else 'POR DEBAJO del umbral 82'})")
        else:
            print(f"{WARN} puntuación SEO    : 0 — se calcula al abrir el editor; "
                  f"no se puede confirmar ≥82 desde acá")

        txt_schema = json.dumps(rm.get("schema"), ensure_ascii=False)
        tipos = [t for t in ("BlogPosting", "FAQPage", "Article") if t in txt_schema]
        print(f"{OK if tipos else WARN} schema            : "
              f"{', '.join(tipos) or '— ninguno'}")

    # comparación con el borrador local
    if draft_path:
        p = draft_path if os.path.isabs(draft_path) else \
            os.path.join(HOME, "data", "drafts", f"{draft_path}.json")
        if not os.path.exists(p):
            print(f"\n{WARN} no existe el borrador {p}")
            return 1
        d = json.load(open(p, encoding="utf-8"))
        print(f"\n【 Borrador local vs WordPress 】")
        pruebas = [
            ("título (H1)",   d.get("h1"),          re.sub("<[^>]+>", "", str(titulo))),
            ("extracto",      d.get("meta_description"),
             (post.get("post_excerpt") or (post.get("excerpt") or {}).get("raw")
              or re.sub("<[^>]+>", "", str((post.get("excerpt") or {}).get("rendered") or "")))),
            ("categoría",     d.get("categoria_id"), (cats or [None])[0]),
            ("nº etiquetas",  len(d.get("tag_ids") or []), len(tags)),
            ("texto visible", texto_visible(d.get("html", "")), texto_visible(html)),
        ]
        es_revision = draft_path and "revision" in str(slug)
        slug_wp = str(slug)
        slug_d = str(d.get("slug") or "")
        esperado = slug_d if (not es_revision or slug_d.endswith("-revision")) \
            else slug_d + "-revision"
        pruebas.insert(0, ("slug", esperado, slug_wp))
        fallos = 0
        for nombre, esperado, real in pruebas:
            igual = str(esperado) == str(real)
            if not igual:
                fallos += 1
            print(f"{OK if igual else MAL} {nombre:14s}: local={str(esperado)[:42]:44s} wp={str(real)[:42]}")

        qa_p = p.replace(".json", "_qa.json")
        if os.path.exists(qa_p):
            q = json.load(open(qa_p, encoding="utf-8"))
            ubi = q.get("ubicaciones_keyword") or {}
            if ubi:
                print(f"\n【 Keyword principal 】«{q.get('keyword_principal')}»"
                      f" · densidad {q.get('densidad_keyword')} %")
                for k, v in ubi.items():
                    bien = v >= 1 if k.startswith("H2") else bool(v)
                    # En una revisión el slug real lleva sufijo «-revision», así que el
                    # QA guardado (calculado sobre el slug limpio) marca 0. No es un
                    # fallo: el slug del artículo sí lleva la keyword.
                    if k == "slug" and re.search(r"-revision$", str(slug_wp or slug)):
                        bien = True
                        print(f"{OK} {k} (revisión: `{slug_wp or slug}`)")
                        continue
                    print(f"{OK if bien else MAL} {k}" + (f": {v}" if k.startswith("H2") else ""))
        print(f"\n{'✓ Coincide todo.' if not fallos else f'✗ {fallos} discrepancia(s) entre el borrador y WordPress.'}")
        return 0 if not fallos else 1
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--post", type=int, required=True, help="ID del post en WordPress")
    ap.add_argument("--draft", help="nombre del borrador local (sin .json), para comparar")
    a = ap.parse_args()
    sys.exit(revisar(a.post, a.draft))
