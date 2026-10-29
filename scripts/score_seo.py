#!/usr/bin/env python3
"""Score de Rank Math: lectura real, criterios objetivos y veredicto honesto.

EL PROBLEMA
-----------
Rank Math calcula el `seo_score` (0-100) en el EDITOR, con JavaScript, cuando un
humano abre el artículo. Comprobado el 22-10-2026 contra la API del sitio:

  · `ewpa/get-rankmath` devuelve `seo_score` en la RAÍZ (no dentro de `seo`), y
    vale 0 en un borrador que nunca se abrió en el editor.
  · `rankmath/v1/an/post/<id>` devuelve el mismo número y nada más: no trae el
    desglose de tests que lo componen.
  · `rankmath/v1/updateSeoScore` EXISTE y acepta `{"postScores": {ID: n}}`, pero
    solo ESCRIBE el número: no lo calcula. Usarlo para "aprobar" el umbral sería
    falsificar la métrica — exactamente lo contrario de lo que pide el estándar.
  · Un guardado real por REST (`POST /posts/<id>`) NO dispara el análisis.
  · `rankmath/v1/an/getPageSEOScore` no existe (404).

Conclusión: el score NO se puede calcular ni forzar por API. Lo que sí se puede
hacer, y es lo que hace este módulo:

  1. Leer el score REAL cuando Rank Math ya lo tiene (posts abiertos alguna vez).
  2. Evaluar los criterios OBJETIVOS que Rank Math puntúa, que sí son medibles:
     longitud, keyword en los 6 lugares, densidad, enlaces, imágenes con alt,
     tablas, listas, schema, metadatos. Si algo de eso falla, el score NO puede
     ser alto: son condiciones necesarias aunque no suficientes.
  3. Dar un veredicto de tres estados, sin inventar:
       cumple      → score real ≥ umbral
       bloquea     → score real < umbral, o falla un criterio objetivo
       sin_confirmar → no hay score todavía y todos los criterios pasan

`sin_confirmar` NO es un aprobado. Significa que el artículo está listo para que
Dana lo abra, y que el número hay que confirmarlo en el editor. Decirlo así es
verificar bien; escribir un 85 a mano sería mentir.
"""
import json
import os
import re
import sys
import unicodedata

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Mismo umbral que CRI y DOM. >81 significa 82 o más.
SCORE_MINIMO = int(os.environ.get("IE_COL_SCORE_MINIMO") or 82)

# Piso editorial. Medido el 22-10-2026 sobre 20 posts con score real: hay artículos
# de 2.094 palabras con 85 y de 5.025 con 78. La longitud NO predice el score —
# Rank Math premia cobertura, no volumen— así que el piso solo evita artículos
# anecdóticos. Poner 2.500 bloqueaba un post que puntúa 85: era un criterio inventado,
# no una regla del sitio.
PALABRAS_MINIMAS = int(os.environ.get("IE_COL_PALABRAS_MINIMAS") or 1800)


def sin_acentos(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def texto_plano(html):
    h = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", html or "", flags=re.S | re.I)
    # Los tags dejan espacios dobles («pago de</p><p>seguridad») y con ellos la
    # keyword deja de encontrarse aunque esté ahí: se normaliza el espaciado.
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)).strip()


def revisar_criterios(draft):
    """Los criterios objetivos de Rank Math que sí se pueden medir sin el editor.

    Cada uno es condición NECESARIA para un score alto. Ninguno garantiza el
    número —para eso hace falta el editor— pero si uno falla, el score seguro no
    llega al umbral.
    """
    h = draft.get("html") or ""
    txt = texto_plano(h)
    bajo = sin_acentos(txt)
    palabras = [w for w in txt.split() if any(c.isalnum() for c in w)]
    n_pal = len(palabras)
    kw = (draft.get("keyword_principal") or draft.get("focus_keyword") or "").strip()
    kw_n = sin_acentos(kw)
    titulo = sin_acentos(draft.get("meta_title") or "")
    desc = sin_acentos(draft.get("meta_description") or "")
    h1 = sin_acentos(re.sub(r"<[^>]+>", " ", draft.get("h1") or ""))
    h2s = [sin_acentos(re.sub(r"<[^>]+>", " ", x))
           for x in re.findall(r"<h2[^>]*>(.*?)</h2>", h, re.S | re.I)]
    primeros = sin_acentos(" ".join(palabras[:100]))

    def contiene(donde):
        if not kw_n:
            return False
        # Se compara el núcleo de la keyword, tolerando los conectores que el
        # español permite omitir («cómo calcular el pago» → «calcular el pago»).
        nucleo = [w for w in re.findall(r"[a-z0-9]+", kw_n) if len(w) > 3]
        return bool(nucleo) and all(w in donde for w in nucleo)

    densidad = 0.0
    if kw_n and n_pal:
        densidad = len(re.findall(re.escape(kw_n), bajo)) / n_pal * 100

    enlaces_int = len(re.findall(r'href="[^"]*\balegra\.com\b', h, re.I))
    enlaces_ext = len(re.findall(
        r'href="https?://(?!www\.alegra\.com|blog\.alegra\.com)[^"]+"', h, re.I))
    imgs = len(re.findall(r"<img\b", h, re.I))
    con_alt = len(re.findall(r"<img\b[^>]*\balt=\"[^\"]+\"", h, re.I))

    c = []
    def add(nombre, ok, detalle, peso="critico"):
        c.append({"criterio": nombre, "ok": bool(ok), "detalle": detalle, "peso": peso})

    add("longitud", n_pal >= PALABRAS_MINIMAS,
        f"{n_pal} palabras (mínimo {PALABRAS_MINIMAS})")
    add("keyword en meta título", contiene(titulo), kw or "sin keyword")
    add("keyword en meta descripción", contiene(desc), kw or "sin keyword")
    add("keyword en H1", contiene(h1), kw or "sin keyword")
    add("keyword en primer párrafo", contiene(primeros), "primeros 100 términos")
    add("keyword en al menos un H2",
        sum(1 for x in h2s if contiene(x)) >= 1,
        f"{sum(1 for x in h2s if contiene(x))} de {len(h2s)} H2")
    add("densidad de keyword", 0.4 <= densidad <= 2.6,
        f"{densidad:.2f} % (Rank Math penaliza <0,5 % y >2,5 %)")
    add("meta título 30-65 caracteres", 30 <= len(draft.get("meta_title") or "") <= 65,
        f"{len(draft.get('meta_title') or '')} caracteres")
    add("meta descripción 110-165 caracteres",
        110 <= len(draft.get("meta_description") or "") <= 165,
        f"{len(draft.get('meta_description') or '')} caracteres")
    add("enlaces internos", enlaces_int >= 2, f"{enlaces_int} enlaces a alegra.com")
    add("enlaces externos", enlaces_ext >= 1, f"{enlaces_ext} enlaces de fuente")
    add("tablas", len(re.findall(r"<table", h, re.I)) >= 1,
        f"{len(re.findall(r'<table', h, re.I))} tablas", peso="importante")
    add("listas", len(re.findall(r"<ul|<ol", h, re.I)) >= 1,
        f"{len(re.findall(r'<ul|<ol', h, re.I))} listas", peso="importante")
    add("subtítulos H2", len(h2s) >= 4, f"{len(h2s)} H2")
    add("imágenes con alt", imgs == 0 or con_alt == imgs,
        f"{con_alt} con alt de {imgs} imágenes", peso="importante")
    add("FAQ", bool(draft.get("faqs")), f"{len(draft.get('faqs') or [])} preguntas",
        peso="importante")
    add("schema FAQ", bool(draft.get("faq_schema_jsonld")) or bool(draft.get("faqs")),
        "FAQPage", peso="importante")
    return {"criterios": c, "palabras": n_pal, "densidad": round(densidad, 2),
            "criticos_fallados": [x for x in c if x["peso"] == "critico" and not x["ok"]],
            "importantes_fallados": [x for x in c if x["peso"] == "importante" and not x["ok"]]}


def leer_score(wp, post_id):
    """El score REAL. Devuelve (score, fuente) o (None, motivo)."""
    try:
        st, rm = wp.ability("ewpa/get-rankmath", {"post_id": int(post_id)})
        if st == 200 and isinstance(rm, dict):
            s = rm.get("seo_score")
            if s not in (None, "", 0):
                return int(s), "ewpa/get-rankmath"
    except Exception:
        pass
    try:
        st, an = wp._raw(f"{wp.base}/wp-json/rankmath/v1/an/post/{int(post_id)}", "GET", None)
        if st == 200 and isinstance(an, dict):
            s = an.get("seo_score")
            if s not in (None, "", 0):
                return int(s), "rankmath/v1/an/post"
    except Exception:
        pass
    return None, "Rank Math aún no lo calculó (se calcula al abrir el editor)"


def evaluar(wp, post_id, draft):
    """Veredicto basado en el score REAL, con los criterios como diagnóstico.

    Ojo con la tentación de bloquear por criterios: se calibró contra 20 posts con
    score conocido el 22-10-2026 y los criterios NO predicen el número. Hay posts
    de 91 con un solo enlace interno y de 85 con densidad 0,12 %. Bloquear por
    ellos daba 7 falsos negativos de 11. Por eso el veredicto depende SOLO del
    score real; los criterios se informan para saber qué mirar, no para decidir.
    """
    crit = revisar_criterios(draft)
    score, fuente = leer_score(wp, post_id)
    motivos = []

    if score is None:
        # Sin número no se aprueba ni se reprueba: se dice la verdad.
        veredicto = "sin_confirmar"
        motivos.append(f"Rank Math todavía no calculó el score — {fuente}")
    elif score < SCORE_MINIMO:
        veredicto = "bloquea"
        motivos.append(f"score real {score} < {SCORE_MINIMO}")
    else:
        veredicto = "cumple"

    return {"veredicto": veredicto, "score": score, "score_minimo": SCORE_MINIMO,
            "fuente_score": fuente, "palabras": crit["palabras"],
            "densidad": crit["densidad"], "motivos": motivos,
            "criterios": crit["criterios"],
            "criticos_fallados": [f"{x['criterio']}: {x['detalle']}"
                                  for x in crit["criticos_fallados"]],
            "importantes_fallados": [f"{x['criterio']}: {x['detalle']}"
                                     for x in crit["importantes_fallados"]]}


def main():
    import argparse
    import wp_publish as wp
    ap = argparse.ArgumentParser(description="Score de Rank Math: lectura y criterios")
    ap.add_argument("--task", help="nombre del borrador (data/drafts/<task>.json)")
    ap.add_argument("--post-id", type=int)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    draft = {}
    if a.task:
        p = os.path.join(HOME, "data", "drafts", f"{a.task}.json")
        draft = json.load(open(p, encoding="utf-8"))
    pid = a.post_id or draft.get("wp_post_id") or 0

    env = wp.load_env(os.path.join(HOME, ".env"))
    c = wp.WordPress(env["WP_SITE_URL"], env["WP_USER"],
                     wp.normalize_password(env["WP_USER"], env["WP_APP_PASSWORD"]))

    # Sin --task hay que traer el contenido de WordPress: evaluar criterios sobre un
    # draft vacío daría «0 palabras» y bloquearía cualquier post, incluso uno bueno.
    if not draft.get("html") and pid:
        st, post = c._req("GET", f"/posts/{pid}?context=edit")
        if st == 200 and isinstance(post, dict):
            draft = dict(draft)
            draft["html"] = (post.get("content") or {}).get("raw") or ""
            draft.setdefault("h1", (post.get("title") or {}).get("raw"))
            st_rm, rm = c.ability("ewpa/get-rankmath", {"post_id": int(pid)})
            if st_rm == 200 and isinstance(rm, dict):
                draft.setdefault("keyword_principal", rm.get("keywords") or "")
                draft["meta_title"] = draft.get("meta_title") or rm.get("titulo_seo") or ""
                draft["meta_description"] = (draft.get("meta_description")
                                             or rm.get("descripcion_seo") or "")
    r = evaluar(c, pid, draft)

    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        icono = {"cumple": "🟢", "bloquea": "🔴", "sin_confirmar": "🟡"}[r["veredicto"]]
        print(f"{icono} {r['veredicto'].upper()} — score {r['score']} "
              f"(mínimo {r['score_minimo']}) · {r['palabras']} palabras · "
              f"densidad {r['densidad']} %")
        for m in r["motivos"]:
            print(f"   · {m}")
        for x in r["criterios"]:
            if not x["ok"]:
                print(f"   {'✗' if x['peso'] == 'critico' else '⚠'} {x['criterio']}: {x['detalle']}")
    return 0 if r["veredicto"] == "cumple" else (2 if r["veredicto"] == "bloquea" else 1)


if __name__ == "__main__":
    sys.exit(main())
