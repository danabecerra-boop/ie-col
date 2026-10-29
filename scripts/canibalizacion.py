#!/usr/bin/env python3
"""Gate de canibalización: corre ANTES de redactar y ANTES de crear el post.

Por qué existe: el 22-10-2026 la tarea col-cola2-021 pidió actualizar el tema de
seguridad social, el productor redactó 1.945 palabras y creó el post 233617 con
el MISMO H1 del artículo 231164 (4.169 palabras, 104.664 impresiones, posición
7,3). El guardián de duplicados existía, pero corría a las 09:00 — después del
productor — y solo buscaba slugs con sufijo `-revision`. Nunca vio el problema:
el duplicado tenía un slug distinto y el mismo título.

La lección: la similitud literal no sirve como única señal. Dos artículos sobre
el mismo tema con redacción distinta se canibalizan igual (el Jaccard de aquel
caso era 1,31 %). Lo que decide es la INTENCIÓN: la misma entidad, la misma
audiencia, la misma keyword y el mismo H1 son canibalización aunque no
compartan una sola frase.

Uso:
    python3 scripts/canibalizacion.py --titulo "..." --keyword "..." [--slug ...]
                                      [--destino 231164] [--json]

Salida: JSON con `veredicto` en {"libre", "revisar", "bloquear"} y la lista de
competidores ordenada por puntaje. Exit code 1 si el veredicto es "bloquear".
"""
import argparse
import json
import os
import re
import sys
import unicodedata

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(HOME, "data", "corpus_iecol.json")

# Palabras que no distinguen un tema de otro: aparecen en casi todos los títulos
# del blog («qué es», «cómo hacer», «en Colombia», «2026», «guía»). Si contaran,
# todo se parecería a todo.
VACIAS = set("""
a al algo algun alguna algunas alguno algunos ante antes aquel asi aun cada como con
contra cual cuales cuando cuanto de del desde donde dos el ella ellas ello ellos en
entre era eres es esa esas ese eso esos esta estaba estado estas este esto estos
estuvo fue gran ha hace hacen hacia han hasta hay la las le les lo los mas me mi
mis mucho muy nada ni no nos nosotros o os otra otro para pero poco por porque que
quien se sea segun ser si sin sobre solo son su sus tambien tan tanto te tener
tiene todo todos tu tus un una unas uno unos usted ustedes y ya
ano anos colombia colombiano colombianos guia guias completo completa definitiva
paso pasos actualizado actualizar nuevo nueva 2025 2026 2027
""".split())

# Señales de que dos títulos apuntan al mismo trabajo editorial.
INTENCION = {
    "calcular": "calculo", "calculo": "calculo", "calcula": "calculo",
    "pago": "calculo", "pagar": "calculo", "cuanto": "calculo", "monto": "calculo",
    "porcentaje": "calculo", "porcentajes": "calculo", "tarifa": "calculo",
    "declarar": "declaracion", "declaracion": "declaracion", "declara": "declaracion",
    "renta": "declaracion",
    "liquidar": "liquidacion", "liquidacion": "liquidacion", "nomina": "liquidacion",
    "prestaciones": "liquidacion", "cesantias": "liquidacion", "prima": "liquidacion",
    "crear": "tramite", "abrir": "tramite", "inscribir": "tramite", "registrar": "tramite",
    "registro": "tramite", "inscripcion": "tramite", "tramite": "tramite",
    "solicitar": "tramite", "renovar": "tramite", "actualizar": "tramite",
    "requisitos": "tramite", "sacar": "tramite",
    "que": "definicion", "significa": "definicion", "definicion": "definicion",
    "tipos": "definicion", "clases": "definicion", "diferencia": "definicion",
    "funciona": "definicion",
    "sancion": "sancion", "sanciones": "sancion", "multa": "sancion",
    "multas": "sancion", "sancionado": "sancion",
    "plazo": "fecha", "fecha": "fecha", "fechas": "fecha", "calendario": "fecha",
    "vence": "fecha", "vencimiento": "fecha", "cuando": "fecha",
    "beneficios": "beneficios", "beneficio": "beneficios", "ventajas": "beneficios",
    "descuentos": "beneficios", "exenciones": "beneficios",
    "error": "error", "errores": "error", "problemas": "error", "solucion": "error",
}

# Segmentos de audiencia. «Facturación electrónica para restaurantes» NO compite
# con «errores comunes en la facturación electrónica»: el segundo habla a todo el
# mundo y el primero a un sector. Sin este descuento el gate bloqueaba nichos
# legítimos — pasaba con restaurantes y con hoteles en la prueba del 22-10-2026.
SEGMENTOS = set("""
restaurante restaurantes hotel hoteles bar bares cafeteria panaderia retail tienda
supermercado drogueria farmacia clinica hospital consultorio odontologia veterinaria
constructora inmobiliaria arrendador arrendadores transportador transportadoras
agricultor agricultores ganadero cafetero exportador exportadores importador
importadores manufactura industria comercio servicios salon gimnasio colegio
universidad iglesia fundacion ong cooperativa pyme pymes mipyme mipymes
independiente independientes empleado empleados trabajador trabajadores
contratista contratistas freelance profesional profesionales medico medicos
abogado abogados contador contadores ingeniero arquitecto disenador desarrollador
programador docente docentes estudiante estudiantes pensionado pensionados
rentista rentistas extranjero extranjeros turista turistas
""".split())

# «sin errores» no es la intención «errores»: es lo contrario. Se descarta lo que
# venga negado para no emparejar títulos por un término que el otro ni menciona.
NEGADORES = {"sin", "no", "nunca", "evitar", "evita", "prevenir", "evitar"}


def sin_acentos(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return "".join(c for c in t if not unicodedata.combining(c))


def palabras(t):
    return [w for w in re.findall(r"[a-z0-9]+", sin_acentos(t)) if w]


def nucleo(t):
    """Las palabras que identifican el tema. Descarta vacías y plurales simples."""
    out = []
    for w in palabras(t):
        if w in VACIAS or len(w) < 4:
            continue
        if len(w) > 4 and w.endswith("es") and w[:-2] in VACIAS:
            continue
        # plural→singular tosco pero suficiente para comparar títulos
        if len(w) > 5 and w.endswith("es"):
            w = w[:-2]
        elif len(w) > 4 and w.endswith("s"):
            w = w[:-1]
        out.append(w)
    return out


def intenciones(t):
    """Intenciones del título, descartando las que van negadas («sin errores»)."""
    ws = palabras(t)
    fuera = set()
    for i, w in enumerate(ws):
        if w in NEGADORES:
            for j in (i + 1, i + 2):
                if j < len(ws):
                    fuera.add(j)
                    if INTENCION.get(ws[j]) in ("error", "sancion"):
                        continue
    return {INTENCION[w] for i, w in enumerate(ws)
            if w in INTENCION and i not in fuera}


def segmentos(t):
    return {w for w in palabras(t) if w in SEGMENTOS}


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a or b) else 0.0


def cargar_corpus():
    if not os.path.exists(CORPUS):
        return []
    with open(CORPUS, encoding="utf-8") as f:
        d = json.load(f)
    return d if isinstance(d, list) else d.get("posts", d)


def puntuar(cand, post):
    """Puntaje 0-100 de canibalización entre el candidato y un post publicado.

    Los pesos reflejan lo que de verdad movió la aguja en el caso 233617/231164:
    el H1 y la keyword pesan más que todo lo demás junto. El extracto entra con
    poco peso porque un extracto genérico no prueba que el tema sea el mismo.
    """
    t_c, t_p = cand.get("titulo", ""), post.get("titulo", "")
    k_c = cand.get("keyword", "")
    s_c, s_p = cand.get("slug", ""), post.get("slug", "")

    n_c, n_p = nucleo(t_c + " " + k_c), nucleo(t_p)
    j_titulo = jaccard(n_c, n_p)
    j_kw = jaccard(nucleo(k_c), n_p) if k_c else 0.0

    i_c, i_p = intenciones(t_c + " " + k_c), intenciones(t_p)
    misma_intencion = bool(i_c & i_p)

    # Mismo tema sin la misma intención («pago de seguridad social» vs «afiliación
    # a seguridad social») sigue siendo competencia, pero no es el mismo artículo.
    # Segmentos: si el candidato apunta a un sector concreto que el publicado no
    # menciona, son artículos distintos. Si el publicado ya cubre ese sector, o
    # el candidato no tiene sector, se sigue comparando normal.
    seg_c, seg_p = segmentos(t_c + " " + k_c), segmentos(t_p)
    nicho_propio = bool(seg_c - seg_p)

    s = 0.0
    s += 55 * j_titulo
    s += 15 * j_kw if k_c else 0
    if misma_intencion:
        s += 20
    # Misma cantidad de conceptos en común, aunque el orden cambie.
    comunes = set(n_c) & set(n_p)
    if len(comunes) >= 3:
        s += 10
    elif len(comunes) == 2:
        s += 5
    # Slug idéntico salvo sufijo → el mismo tema con otra URL
    if s_c and s_p and (s_c == s_p or s_c.startswith(s_p) or s_p.startswith(s_c)):
        s += 25

    if nicho_propio:
        s *= 0.5

    return min(round(s, 1), 100.0), {
        "jaccard_titulo": round(j_titulo, 3),
        "jaccard_keyword": round(j_kw, 3),
        "misma_intencion": misma_intencion,
        "conceptos_comunes": sorted(comunes),
        "intenciones": sorted(i_c | i_p) if misma_intencion else sorted(i_c),
        "nicho_propio": sorted(seg_c - seg_p),
    }


def borradores_como_corpus(wps=None, excluir=None):
    """Borradores vivos como entradas de corpus, para que la compuerta los vea.

    Sin esto, un borrador hermano es invisible: se puede crear tres veces el mismo
    articulo en tres dias y la compuerta dira «libre» las tres veces.
    """
    try:
        if wps is None:
            import wp_publish as wp
            env = wp.load_env(os.path.join(HOME, ".env"))
            usuario = env.get("WP_USER", "")
            wps = wp.WordPress(env.get("WP_SITE_URL"), usuario,
                               wp.normalize_password(usuario, env.get("WP_APP_PASSWORD", "")))
        filas, pag = [], 1
        while pag <= 10:
            codigo, r = wps._req(
                "GET",
                "/posts?status=draft&per_page=100&page=%d&context=edit"
                "&_fields=id,slug,title,excerpt,modified" % pag,
            )
            if codigo != 200 or not isinstance(r, list) or not r:
                break
            for d in r:
                pid = d.get("id")
                if excluir and str(pid) == str(excluir):
                    continue
                titulo = ((d.get("title") or {}).get("raw") or "").strip()
                if not titulo:          # borrador sin titulo: no es competencia de nada
                    continue
                filas.append({
                    "id": pid,
                    "slug": d.get("slug") or "",
                    "titulo": titulo,
                    "extracto": "",
                    "fecha": str(d.get("modified") or "")[:10],
                    "estado": "draft",
                })
            if len(r) < 100:
                break
            pag += 1
        return filas
    except Exception as e:
        print(f"  aviso: no se pudieron leer borradores ({e}); la compuerta solo vera publicados")
        return []


GSC_PATH = "data/gsc_por_url.json"
BASE_URL = "https://blog.alegra.com/colombia"


def clics_gsc(slug_o_url):
    """Clics de la ventana de GSC para un slug o URL. None si no hay dato (no es cero)."""
    if not slug_o_url:
        return None
    try:
        d = json.load(open(GSC_PATH, encoding="utf-8"))
    except Exception:
        return None
    s = str(slug_o_url).rstrip("/")
    if s.startswith("http"):
        s = s.split("blog.alegra.com/colombia/")[-1].strip("/")
    for url, v in d.items():
        if url.rstrip("/").endswith("/" + s):
            try:
                return int(v.get("clics") or 0)
            except Exception:
                return None
    return None


def evaluar(titulo, keyword="", slug="", destino=None, corpus=None, umbral_bloqueo=45.0,
            umbral_revisar=28.0, incluir_borradores=True):
    corpus = corpus if corpus is not None else cargar_corpus()
    if incluir_borradores:
        # Los borradores compiten igual que lo publicado: crear dos veces el mismo
        # tema es el mismo error, salga publicado o no.
        extra = borradores_como_corpus(excluir=destino)
        if extra:
            corpus = list(corpus) + extra
    cand = {"titulo": titulo or "", "keyword": keyword or "", "slug": slug or ""}
    # Un corpus vacío NO es «no hay competencia»: es un gate ciego que aprueba todo.
    # Sin corpus no se puede afirmar que el tema esté libre, así que se devuelve
    # `sin_corpus` y el pipeline lo trata como bloqueo (mejor no publicar que publicar
    # un duplicado). Antes devolvía «libre» con puntaje None y pasaba cualquier tema.
    if not corpus:
        return {"veredicto": "sin_corpus", "candidato": cand, "destino": destino,
                "competidores": [],
                "motivo": ("no hay corpus publicado (data/corpus_iecol.json): no se puede "
                           "verificar si el tema ya tiene dueño, así que no se aprueba")}
    filas = []
    for p in corpus:
        if destino and str(p.get("id")) == str(destino):
            continue  # el destino es el post que se va a actualizar, no un rival
        pts, det = puntuar(cand, p)
        if pts >= umbral_revisar:
            filas.append({"id": p.get("id"), "slug": p.get("slug"),
                          "titulo": p.get("titulo"), "fecha": p.get("fecha"),
                          "estado": p.get("estado", "publish"),
                          "puntaje": pts, **det})
    filas.sort(key=lambda x: -x["puntaje"])

    # ORDEN IMPORTANTE: primero se mira si OTRO post ya cubre el tema. Antes iba primero
    # `if destino`, que devolvia "actualizar" sin mirar la lista — y por eso el 26-10-2026
    # el pipeline escribio un borrador sobre retencion en la fuente cuando el 23227 ya
    # cubria ese tema con 63,6 puntos. Excluir al destino es correcto (no compite consigo
    # mismo); ignorar a todos los demas era el bug.
    if filas and filas[0]["puntaje"] >= umbral_bloqueo:
        veredicto = "bloquear"
        motivo = (f"«{filas[0]['titulo']}» (id {filas[0]['id']}) ya cubre el tema "
                  f"con {filas[0]['puntaje']} puntos: crear otro artículo compite contra él")

        # Desempate por TRÁFICO. Un ACTUALIZAR apunta a un post concreto y ese post puede
        # ser el que trae los clics del clúster aunque otro se le parezca más al título.
        # Caso medido (29-10-2026): col-pareto-046 apuntaba a 12904
        # (/declaracion-de-renta-personas-juridicas, 18.363 impresiones, 91 clics) y el
        # gate lo bloqueó por parecerse a 225283, que no aparecía ni en el top 400 de GSC.
        # Bloquear ahí deja sin tocar justo el artículo que sí tiene tráfico que recuperar.
        if destino:
            c_dest = clics_gsc(slug)
            c_rival = clics_gsc(filas[0].get("slug"))
            # Ausente de GSC = sin impresiones = sin trafico. Solo se exige el dato del
            # destino: si el destino no tiene clics, no hay nada que defender y se bloquea.
            if c_rival is None:
                c_rival = 0
            if c_dest and c_dest > c_rival:
                veredicto = "actualizar"
                motivo = (f"el destino {destino} es el dueño del clúster por tráfico: "
                          f"{c_dest} clics en la ventana de GSC frente a {c_rival} de «{filas[0]['titulo']}» "
                          f"(id {filas[0]['id']}, {filas[0]['puntaje']} pts de parecido de "
                          f"título). Se refresca el destino y NO se crea otro artículo")
    elif destino and filas and filas[0]["puntaje"] >= umbral_revisar:
        veredicto = "actualizar"
        motivo = (f"la tarea apunta al post {destino}: se actualiza ese, no se crea otro "
                  f"(solapamiento leve con «{filas[0]['titulo']}», {filas[0]['puntaje']} pts)")
    elif destino:
        veredicto = "actualizar"
        motivo = f"la tarea apunta al post {destino}: se actualiza ese, no se crea otro"
    elif filas:
        veredicto = "revisar"
        motivo = (f"posible solapamiento con «{filas[0]['titulo']}» "
                  f"({filas[0]['puntaje']} puntos): diferenciar ángulo o actualizar ese post")
    else:
        veredicto, motivo = "libre", "ningún artículo publicado cubre el tema"

    return {"veredicto": veredicto, "motivo": motivo, "candidato": cand,
            "destino": destino, "competidores": filas[:8]}


def main():
    ap = argparse.ArgumentParser(description="Gate de canibalización IE COL")
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--keyword", default="")
    ap.add_argument("--slug", default="")
    ap.add_argument("--destino", default=None)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = evaluar(a.titulo, a.keyword, a.slug, a.destino)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print(f"VEREDICTO: {r['veredicto'].upper()} — {r['motivo']}")
        for c in r["competidores"]:
            print(f"  {c['puntaje']:5.1f}  [{c['id']}] {c['titulo'][:80]}")
    sys.exit(1 if r["veredicto"] == "bloquear" else 0)


if __name__ == "__main__":
    main()
