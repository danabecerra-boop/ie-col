#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Estación 2 — Selección (radar triple) para IE COL.

Lee datos REALES y decide, para cada pieza:
    CREAR       → artículo nuevo
    ACTUALIZAR  → artículo existente que hay que corregir/refrescar
    REDIRIGIR   → artículo cuya URL hay que migrar (301) a un slug perenne

Salidas:
    data/plan_editorial.json   (decisión, con razones y evidencia)
    stdout                     (tabla legible para el humano)

Uso:
    python3 scripts/decidir.py            # decisión completa
    python3 scripts/decidir.py --json     # solo el JSON
"""
import json, re, sys, os, urllib.request, urllib.error, urllib.parse, ssl, html
from itertools import zip_longest
from datetime import datetime, timezone

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLA_PERFORMANCE = "Cola 0 · Performance + Temporada (GSC/GA4/Ahrefs)"
# La Cola 2 (actualizaciones por GSC con techo fijo de 8 %) quedo reemplazada por la
# Cola 0 de performance el 29-10-2026: misma fuente, criterio mejor medido.
COLA2_ACTIVA = False
BASE = "https://blog.alegra.com/colombia"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

# ---------------------------------------------------------------- utilidades

def _req(url, timeout=60):
    r = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json, text/xml, */*",
        "Accept-Language": "es-DO,es;q=0.9",
    })
    return urllib.request.urlopen(r, timeout=timeout, context=ssl.create_default_context()).read()

def cargar_env():
    env = {}
    p = os.path.join(HOME, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env

def wp_get(env, path):
    import base64
    user = env.get("WP_USER", "")
    pw = env.get("WP_APP_PASSWORD", "")
    if pw and not pw.startswith(" ") and len(pw) > 30:
        try:
            dec = base64.b64decode(pw + "=" * (-len(pw) % 4)).decode()
            if ":" in dec:
                user, pw = dec.split(":", 1)
        except Exception:
            pass
    tok = base64.b64encode(f"{user}:{pw}".encode()).decode()
    r = urllib.request.Request(f"{BASE}/wp-json/wp/v2/{path}", headers={
        "User-Agent": UA, "Authorization": f"Basic {tok}", "Accept": "application/json",
    })
    return json.loads(urllib.request.urlopen(r, timeout=90).read().decode())

def strip_tags(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->", " ", h, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))

# ---------------------------------------------------------------- fuentes

def sitemap_posts():
    x = _req(f"{BASE}/post-sitemap.xml").decode("utf-8", "ignore")
    return re.findall(r"<loc>([^<]+)</loc>", x)

def posts_wp(env):
    out, page = [], 1
    while page <= 12:
        try:
            b = wp_get(env, f"posts?per_page=100&page={page}&status=publish,draft"
                              "&_fields=id,slug,link,title,date,modified,status,content,categories,tags")
        except Exception:
            break
        if not b:
            break
        out += b
        if len(b) < 100:
            break
        page += 1
    return out

def ga4_paginas():
    p = os.path.join(HOME, "data", "ga4_baseline_col.json")
    if not os.path.exists(p):
        return {}
    d = json.load(open(p, encoding="utf-8"))
    out = {}
    for row in d.get("paginas", []):
        u = row.get("pagina") or row.get("page") or row.get("url") or ""
        s = row.get("sesiones") or row.get("sessions") or 0
        if u:
            out[u.rstrip("/").split("/colombia/")[-1]] = s
    return out

# ---------------------------------------------------------------- señales

# Nomenclatura tributaria COL: SOLO formularios/portales que NO son colombianos.
# En Colombia los formularios son 110, 210, 300, 350, 490 y la planilla PILA,
# y el portal es el MUISCA de la DIAN. D-101/D-150 (Centroamérica), IR-1/IR-2/
# IT-1/IT-2 (República Dominicana) y ATV (Perú) son todos EXTRANJEROS.
# Marcarlos como «obsoletos» construyó tareas URGENTE sobre una señal falsa en el
# port de RD; acá la señal correcta es: un artículo colombiano con un formulario
# de otro país tiene un error factual que hay que corregir.
PATRONES_NOMBRE = [
    (r"\bD-\d{3}\b", "formulario D-", "formulario DIAN (110/210/300/350/490)"),
    (r"\bIR-1\b|\bIR-2\b|\bIR-17\b", "formulario IR-", "formulario DIAN (110/210/350)"),
    (r"\bIT-1\b|\bIT-2\b", "formulario IT-", "declaración de IVA (formulario 300)"),
    (r"\bATV\b", "ATV", "MUISCA (DIAN)"),
]
GATILLOS_EXPLICATIVOS = re.compile(r"(?:antes|antiguo|anterior|ya no|reemplaz\w+|dej[oó] de|no se llama|se llamaba|migr\w*|nomenclatura|obsolet\w*|Rep[úu]blica\s+Dominicana|Costa\s+Rica)", re.I)


def _numeros_de(texto):
    return set(re.findall(r"\d{2,3}", texto))


def escanear_texto(txt):
    """Hallazgos de nomenclatura, distinguiendo ERROR REAL de mención histórica/comparativa.

    Una mención es legítima si en el contexto cercano aparece:
      - un gatillo explicativo ("antes", "reemplazó", "ya no"…)
      - el número del formulario colombiano que lo sustituye (110, 210, 300, 350, 490)
      - el portal vigente (MUISCA de la DIAN)
    """
    errores, historicos = [], []
    for pat, termino, correcto in PATRONES_NOMBRE:
        for m in re.finditer(pat, txt, re.I):
            ini, fin = max(0, m.start() - 260), min(len(txt), m.end() + 260)
            ctx = txt[ini:fin]
            legítimo = (
                bool(GATILLOS_EXPLICATIVOS.search(ctx))
                or bool(_numeros_de(correcto) & _numeros_de(ctx))
                or bool(re.search(r"\bMUISCA\b|\bDIAN\b", ctx, re.I))
            )
            item = {"termino": termino, "correcto": correcto,
                    "contexto": " ".join(ctx.split())[:150]}
            (historicos if legítimo else errores).append(item)
    return errores, historicos

RE_CARGAS = re.compile(r"\b(?:salud|pensi[oó]n|aporte|cotizaci[oó]n)\b", re.I)

def revisar_cargas(txt):
    """Comprueba que un artículo de cargas patronales no arrastre cifras de otro país.

    Las cifras de Colombia están en data/regulatory-facts.md (salud 8,5/4, pensión
    12/4, parafiscales 4+2+3). Acá solo se detecta la terminología extranjera:
    si un artículo de aportes usa las tarifas de RD (7,09/7,10/3,04/2,87) o de CR
    (26,83/30,42), es un port mal hecho.
    """
    if not RE_CARGAS.search(txt):
        return None
    if re.search(r"7[.,]09|7[.,]10|3[.,]04|2[.,]87|SRL|SFS|INFOTEP|TSS", txt, re.I):
        return "contiene cifras o terminología de cargas de República Dominicana"
    if re.search(r"26[.,]83|CCSS|FODESAF|INS\b|30[.,]42", txt, re.I):
        return "contiene cifras o terminología de cargas de Costa Rica"
    return None

def anio_en_slug(slug):
    return bool(re.search(r"(?:^|-)(20\d{2})(?:-|$)", slug))

_INF_HTTP = {}


def _estado_url(url, timeout=10):
    """Qué hay hoy en una URL: código final, si redirige y a dónde.

    Se cachea por corrida porque cada URL con año puede aparecer también como destino de
    otra: sin caché el mismo chequeo se paga dos veces. Un fallo de red devuelve `codigo: 0`,
    que se trata como «no verificado» — nunca como «existe».
    """
    clave = url.rstrip("/")
    if clave in _INF_HTTP:
        return _INF_HTTP[clave]
    info = {"url": url, "codigo": 0, "final": "", "redirige_a": None}
    try:
        req = urllib.request.Request(url, method="GET", headers={
            "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                           "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"),
        })
        with urllib.request.urlopen(req, timeout=timeout) as r:
            info["codigo"] = r.status
            info["final"] = r.geturl()
            if r.geturl().rstrip("/") != clave:
                info["redirige_a"] = r.geturl()
    except urllib.error.HTTPError as e:
        info["codigo"] = e.code
        try:
            info["final"] = e.geturl()
        except Exception:
            info["final"] = url
        loc = e.headers.get("Location") if e.headers else None
        if loc:
            info["redirige_a"] = loc if loc.startswith("http") else urllib.parse.urljoin(url, loc)
    except Exception:
        pass
    _INF_HTTP[clave] = info
    return info


def _mismo_slug(a, b):
    """¿Dos URLs terminan en el mismo slug? Compara solo el último segmento."""
    return (str(a or "").rstrip("/").split("/")[-1].lower()
            == str(b or "").rstrip("/").split("/")[-1].lower())


# ---------------------------------------------------------------- Cola 3

VACIAS = {"de", "la", "el", "en", "colombia", "colombiana", "para", "y", "o", "a", "los", "las", "del"}


def _raices(texto):
    """Palabras significativas de una keyword, para cruzarla contra los slugs."""
    return {w for w in re.findall(r"[a-záéíóúñ]{3,}", texto.lower()) if w not in VACIAS}


def _slug_de(keyword):
    """Slug a partir de una keyword: minúsculas, sin tildes, con guiones y SIN AÑO.

    El año está prohibido en el slug (es lo que lo hace perenne): `col-formulario-300` sí,
    `col-formulario-300-2026` no. Los números de formulario sí se conservan.
    """
    import unicodedata
    t = unicodedata.normalize("NFKD", str(keyword or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    t = re.sub(r"\b(19|20)\d{2}\b", "", t)          # fuera el año
    return re.sub(r"-{2,}", "-", t).strip("-")[:70]



def _url_limpia(u):
    """Normaliza una URL para cruzarla con las de GSC.

    GSC devuelve la misma página varias veces, una por ancla, y con o sin barra final. Sin
    normalizar, el cruce con las URLs del sitemap no encuentra nada y toda la Cola 2 se queda
    sin métricas — en silencio, que es la peor forma de fallar.
    """
    return str(u or "").strip().split("#")[0].rstrip("/").lower()


def _slug(texto, limite=60):
    """Slug legible a partir de un título.

    Ojo con las tildes: quitar todo lo que no sea [a-z0-9] convierte «pública» en «p-blica».
    Hay que transliterar primero. Y sin años ni números de versión, por la regla de slugs
    perennes del blog.
    """
    import unicodedata as _u
    t = "".join(c for c in _u.normalize("NFD", str(texto or ""))
                if _u.category(c) != "Mn").lower()
    t = re.sub(r"[^a-z0-9]+", "-", t).strip("-")
    return re.sub(r"-+", "-", t)[:limite].strip("-")


_ACTO = re.compile(r"^\s*(decreto|resoluci[oó]n|acuerdo|circular)\b", re.I)
_ACTO_PERSONAL = re.compile(
    r"\b(nombramiento|nombramientos|encargo|renuncia|insubsistencia|insubsistente|"
    r"condecoraci[oó]n|ascenso|posesi[oó]n|vacancia|traslado|retiro del servicio)\b", re.I)


def cola1_normativa(posts):
    """Convierte las novedades normativas del radar en tareas del plan.

    Sin esto el radar escribe `data/radar_latest.json` y **nadie lo lee**: detecta la novedad,
    la deja en un archivo y no pasa nada. Cubrir novedades era el objetivo, y no estaba
    conectado.

    Decisión de acción por novedad:
      · Si ya existe un artículo del blog sobre el tema → ACTUALIZAR (no se duplica; se
        actualiza lo que ya rankea, que además es lo que pide el dato de GSC).
      · Si no existe → CREAR.

    La urgencia sale del **peso de la fuente**, no de una corazonada: una novedad del Ministerio de Trabajo, la
    DIAN o la UGPP (peso 10) es URGENTE; una de prensa (peso 5) es ALTA.
    """
    ruta = os.path.join(HOME, "data", "radar_latest.json")
    if not os.path.exists(ruta):
        return []
    try:
        d = json.load(open(ruta, encoding="utf-8"))
    except Exception as e:
        print(f"  ⚠ radar_latest.json ilegible: {e}")
        return []

    # `radar_latest.json` es la ÚLTIMA pasada, no el día. El radar corre cada hora: una
    # novedad conservada a las 05:05 desaparece del archivo a las 08:00 si esa pasada no
    # encontró nada nuevo, y el plan de la mañana (que corre después) ya no la ve. El
    # 05-11-2026 la novedad de peso 9 (CGT / concertación del salario mínimo 2027) se quedó
    # sin tarea por eso. Se completan las novedades conservadas de hoy desde el histórico,
    # deduplicando por título.
    #
    # Una pasada puede escribir `"novedades": <N>` (el contador) en vez de la lista. El
    # 12-11-2026 la pasada de las 08:00 lo hizo y `decidir.py` murió con
    # «'int' object is not iterable»: el plan del día no se escribió. Se normaliza aquí.
    if not isinstance(d.get("novedades"), list):
        print("  ⚠ radar_latest.json traía `novedades` como contador, no como lista: se trata como vacío")
        d["novedades"] = []
    _hoy = datetime.now().date().isoformat()
    _vistos = {str(n.get("titulo") or "").strip().lower() for n in (d.get("novedades") or [])}
    try:
        for _linea in open(os.path.join(HOME, "data", "radar_history.jsonl"), encoding="utf-8"):
            _linea = _linea.strip()
            if not _linea:
                continue
            try:
                _r = json.loads(_linea)
            except ValueError:
                continue
            if not str(_r.get("corrida") or "").startswith(_hoy):
                continue
            _novs = _r.get("novedades")
            if not isinstance(_novs, list):
                continue
            for _n in _novs:
                if not isinstance(_n, dict):
                    continue
                if not _n.get("conservada"):
                    continue
                _k = str(_n.get("titulo") or "").strip().lower()
                if _k and _k not in _vistos:
                    _vistos.add(_k)
                    d.setdefault("novedades", []).append(_n)
    except OSError:
        pass

    slugs = {p.get("slug"): p for p in posts if p.get("slug")}
    tareas = []
    for n in (d.get("novedades") or []):
        es_norma = bool(n.get("es_normativa"))
        try:
            peso = int(float(n.get("peso") or 0))
        except (TypeError, ValueError):
            peso = 0
        # DOS CLASES DE NOVEDAD, y antes solo entraba una.
        #   · normativa (es_normativa true): una norma que entra a regir, cambia o vence.
        #     Peso mínimo 5.
        #   · tendencia (es_normativa false): proyecto de ley, anuncio del Gobierno,
        #     sentencia de doctrina. Peso mínimo 6, porque una tendencia de peso bajo es
        #     ruido y no vale un turno de produccion.
        # El filtro anterior era `if not es_normativa: continue`, así que las tendencias
        # NUNCA entraban al plan. El 27-10-2026 el radar trajo cuatro novedades reales
        # —Ley de Rescate Fiscal, arancel del 40 % a Shein/Temu, sentencia 28902, impuesto
        # diferido— todas marcadas es_normativa:false por ser proyectos, y el plan salió con
        # CERO tareas de novedad. "Cubrir novedades y tendencias" era la mitad del encargo y
        # estaba muerta en silencio: el radar detectaba, el plan descartaba.
        if es_norma:
            if peso < 5:
                continue
        elif peso < 6:
            continue
        # El radar ya la descartó: `conservada: false` es su veredicto, con motivo escrito.
        # Si el plan la vuelve a tomar, el digest encabeza con un URGENTE que no es noticia
        # editorial — el 05-11-2026 la Resolución 001409 (horario de la seccional Montería,
        # acto interno de personal) entró como URGENTE peso 10 y apuntaba a un artículo de
        # jornada laboral de 42 horas solo por compartir la palabra «jornada».
        if n.get("conservada") is False or str(n.get("motivo_descarte") or "").strip():
            continue
        titulo = str(n.get("titulo") or "").strip()
        if not titulo:
            continue
        # ACTOS DE PERSONAL: un nombramiento, un encargo, una renuncia o una insubsistencia no
        # cambia ninguna obligación del empresario. El 23-11-2026 la pasada de las 11:00 volcó
        # los once decretos del 19-11 del listado del DAPRE con peso 9 y sin `conservada: false`,
        # aunque sus propias notas decían que ninguno tocaba renta, IVA, retenciones ni salario
        # mínimo: 11 de los 14 utilizables del plan quedaron en actos de personal y el turno de
        # las 14:30 habría abierto con la renuncia de un funcionario del Ministerio del Deporte,
        # apuntando a posts sin relación (tres decretos al mismo 231214). El radar ya no debería
        # emitirlos (`prompts/radar.md`); esta guarda cubre la corrida que se le escape y no
        # depende de que el radar se acuerde de marcarlos ni del peso que les ponga.
        if _ACTO.match(titulo) and _ACTO_PERSONAL.search(titulo):
            print(f"  · descartada (acto de personal, sin efecto editorial): {titulo[:70]}")
            continue

        # ¿Ya hay un artículo del blog de este tema? El emparejamiento por palabras es
        # peligroso: dos coincidencias genéricas («pagar», «cuentas») convierten un artículo
        # nuevo en una actualización del artículo EQUIVOCADO, que es peor que no emparejar.
        # Exigimos 3 coincidencias, o 2 si una es un término específico (largo).
        raices = _raices(titulo)
        existente, mejor = None, 0
        for s in slugs:
            comunes = raices & _raices(s)
            if not comunes:
                continue
            especifica = any(len(w) >= 7 for w in comunes)
            if len(comunes) >= 3 or (len(comunes) >= 2 and especifica):
                if len(comunes) > mejor:
                    existente, mejor = s, len(comunes)

        # Señal de plazo: si el título o el contexto mencionan un vencimiento, es una novedad
        # con fecha. No se inventa la fecha: se marca para que el productor la verifique.
        texto = f"{titulo} {n.get('contenido_corto') or ''}"
        con_plazo = bool(re.search(r"vence|plazo|cierra el|antes del|hasta el", texto, re.I))

        # -----------------------------------------------------------------------------
        # IMPACTO EN EL NEGOCIO, que NO es lo mismo que el peso de la fuente.
        #
        # El peso mide la autoridad de la fuente: una consulta pública de la DIAN pesa 10 y
        # una reducción de mora pesa 9. Pero para el dueño de una empresa no valen igual:
        # la consulta no cambia NINGUNA obligación hoy —es un borrador que quizá nunca salga—
        # y la reducción de mora es plata que puede ahorrar y que vence.
        #
        # Ordenar solo por peso ponía las dos consultas públicas ARRIBA de la condonación, que
        # es el peor orden posible: se cubre lo que todavía no rige y se deja enfriar lo que
        # caduca. La urgencia sale del impacto, y el peso entra como un componente más.
        # -----------------------------------------------------------------------------
        en_consulta = bool(re.search(
            r"consulta\s+p[úu]blica|proyecto\s+de\s+ley|anteproyecto|borrador\s+de\s+(ley|reglamento)",
            texto, re.I))
        impacto = peso
        if con_plazo:
            impacto += 2          # caduca: si no se cubre a tiempo, la pieza pierde sentido
        if re.search(r"condonaci[óo]n|multas?|intereses|recargos?|exoneraci[óo]n|"
                     r"salario|impuesto|tasa|morosidad", texto, re.I):
            impacto += 1          # le toca el bolsillo al lector
        if en_consulta:
            impacto -= 4          # todavía no obliga a nadie: es una propuesta, no una norma

        if impacto >= 9:
            urgencia = "URGENTE"
        elif impacto >= 6:
            urgencia = "ALTA"
        else:
            urgencia = "MEDIA"

        # La novedad puede declarar la URL VIVA del tema. El emparejamiento por palabras falla
        # con plurales, siglas y números de resolución: «formatos de información exógena» contra
        # `formatos-de-informacion-exogena` no siempre coincide, y el planificador proponía CREAR
        # una URL nueva al lado de la que hay que defender. Si el radar la declara, manda.
        url_viva = str(n.get("url_viva_relacionada") or "").strip()
        if url_viva and not existente:
            existente = url_viva.rstrip("/").rsplit("/", 1)[-1]

        wp_id = None
        if existente:
            wp_id = int((slugs.get(existente) or {}).get("id") or 0) or None
            if not wp_id and n.get("wp_post_id_viva"):
                wp_id = int(n["wp_post_id_viva"]) or None

        tareas.append({
            "task_id": f"col-cola1-{len(tareas) + 1:03d}",
            "origen": "radar",
            "accion": "ACTUALIZAR" if existente else "CREAR",
            "modo": "ACTUALIZAR" if existente else "CREAR",
            "url_objetivo": f"{BASE}/{existente}/" if existente else None,
            "cola": "Cola 1 · Normativa",
            "urgencia": urgencia,
            "impacto": impacto,
            # El id del post que hay que actualizar. Antes solo se guardaba el slug y la red
            # de seguridad de EST 5 detenía la tarea con exit 5 («dice ACTUALIZAR pero no
            # trae wp_post_id»): la novedad normativa nunca llegaba a aplicarse.
            "wp_post_id": wp_id,

            # ¿Le gana el turno al plan de paretos? Solo si caduca o si la fuente es de peso 9-10.
            # El resto de las novedades espera su turno detrás del equipo de SEO (ver _pase()).
            "al_frente": bool(con_plazo or peso >= 9),
            "slug_sugerido": existente,
            "slug": existente or _slug(titulo),
            "titulo": titulo[:130],
            "url_novedad": n.get("url"),
            "fuente": n.get("fuente"),
            "peso": peso,
            "fecha_novedad": n.get("fecha"),
            "con_plazo": con_plazo,
            "contexto": str(n.get("contenido_corto") or "")[:400],
            "razones": [r for r in [
                f"Novedad normativa detectada por el radar: {titulo[:100]}",
                f"Fuente {n.get('fuente')} (peso {peso}/10) · {n.get('fecha') or 'sin fecha'}",
                ("⚠ Menciona un plazo o vencimiento: **verificar la fecha en la fuente oficial "
                 "antes de publicar**." if con_plazo else ""),
                f"Acción decidida: {'ACTUALIZAR el artículo existente ' + existente
                                   if existente else 'CREAR pieza nueva (no hay artículo del tema)'}",
            ] if r],
            "evidencia": [{
                "senal": "novedad_normativa", "fuente": n.get("fuente"), "peso": peso,
                "url": n.get("url"), "fecha": n.get("fecha"), "con_plazo": con_plazo,
                "contexto": n.get("contenido_corto"),
            }],
        })
    return [t for t in tareas if all(t["razones"])] if tareas else []


def gsc_metricas():
    """Métricas reales de Search Console por página canónica, para priorizar la Cola 2.

    El criterio que cambia todo: **una caída se prioriza por las impresiones que se pueden
    recuperar, no por el tráfico que tuvo**. Una página con 50.000 impresiones y 0,1 % de CTR
    vale mucho más que una con 5.000 y 3 %, y el heurístico viejo las trataba igual.

    Devuelve {} si GSC no responde: la decisión sigue, solo que sin esta señal. Un fallo de
    una fuente no puede tumbar la corrida.
    """
    try:
        import importlib.util
        ruta = os.path.join(HOME, "scripts", "gsc.py")
        spec = importlib.util.spec_from_file_location("gsc", ruta)
        g = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(g)
        filas, ini, fin = g.consultar(["page"], dias=28, limite=1000)
        paginas, _ = g.agrupar_por_pagina(filas)
        out = {}
        for url, d in paginas.items():
            out[url] = {"impresiones": d["impresiones"], "clics": d["clics"],
                        "ctr": d["ctr"], "pos": d["pos"], "ventana": f"{ini}→{fin}"}
        print(f"  GSC: {len(out)} páginas con datos reales ({ini} → {fin})")
        # Se persiste para que `scripts/ahrefs.py` pueda triangular sin volver a pedir GSC:
        # GSC mide lo que el blog ya consigue, Ahrefs el tamaño de la demanda. Sin este
        # archivo la triangulación se quedaba en «volumen alto» sin saber si la URL ya
        # rankea o está desperdiciando impresiones.
        try:
            ruta_gsc = os.path.join(HOME, "data", "gsc_por_url.json")
            tmp = ruta_gsc + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(out, f, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            os.replace(tmp, ruta_gsc)
        except OSError as e:
            print(f"  ⚠ no se pudo guardar data/gsc_por_url.json: {e}")
        return out
    except Exception as e:
        print(f"  ⚠ GSC no disponible: {str(e)[:80]} — la Cola 2 va sin esa señal")
        return {}


def ahrefs_por_url():
    """Señales de Ahrefs por URL, para triangular con GSC en la Cola 0 y la Cola 2.

    GSC dice qué consigue hoy el blog con lo que ya rankea. Ahrefs dice cuánto vale la
    keyword y qué tan difícil es. Sin las dos, la priorización se queda corta en los dos
    sentidos: ordenar solo por GSC ignora los términos grandes donde el blog está en
    posición 6 con KD 0; ordenar solo por Ahrefs ignora si el artículo ya rankea.

    Devuelve {} si no hay datos cacheados: la corrida sigue sin esta señal.
    """
    ruta = os.path.join(HOME, "data", "keywords_col.json")
    if not os.path.exists(ruta):
        return {}
    try:
        d = json.load(open(ruta, encoding="utf-8"))
    except Exception as e:
        print(f"  ⚠ keywords_col.json ilegible: {e}")
        return {}
    por_url = d.get("por_url") or {}
    if por_url:
        print(f"  Ahrefs: {len(por_url)} URLs con datos de keyword "
              f"({(d.get('meta') or {}).get('fecha_datos') or 'sin fecha'})")
    return por_url


def _triangular(t, ahrefs):
    """Cruza una tarea con Ahrefs y deja la evidencia y el potencial de clics.

    No cambia la prioridad que fijó el equipo de SEO: agrega el dato que faltaba para
    saber cuánto hay en juego. Un OPTIMIZAR sobre una URL con 80.000 de volumen y KD 25
    vale mucho más que otro con 300 de volumen, y eso no lo dice el Excel.
    """
    u = _url_limpia(t.get("url_objetivo") or "")
    a = ahrefs.get(u) if u else None
    if not a:
        return t
    t["ahrefs"] = {
        "volumen_total": a.get("volumen_total"),
        "trafico_total": a.get("trafico_total"),
        "dificultad": a.get("dificultad"),
        "mejor_posicion": a.get("mejor_posicion"),
        "keyword_principal": a.get("keyword_principal"),
        "quick_wins": a.get("quick_wins"),
        "keywords": a.get("keywords"),
        "gsc": a.get("gsc"),
        "oportunidad": a.get("oportunidad"),
    }
    # Potencial = lo que Ahrefs dice que se mueve × lo que GSC dice que se pierde.
    # Se usa para ordenar dentro de la misma prioridad del Excel, nunca para saltársela.
    vol = a.get("volumen_total") or 0
    kd = a.get("dificultad")
    recuperables = ((a.get("gsc") or {}).get("clics_recuperables") or 0)
    potencial = 0.0
    if vol:
        potencial += min(vol, 100000) / 1000.0
    if kd is not None and kd <= 20:
        potencial += 10
    if a.get("quick_wins"):
        potencial += min(a["quick_wins"], 20) * 1.5
    if recuperables:
        potencial += min(recuperables, 5000) / 100.0
    t["potencial_ahrefs"] = round(potencial, 1)
    return t


def cola3_gaps(posts):
    """Huecos de keyword: volumen alto, dificultad baja, sin artículo que lo cubra.

    Cruza `data/keywords_col.json` (Ahrefs) contra los slugs reales del blog.
    """
    p = os.path.join(HOME, "data", "keywords_col.json")
    if not os.path.exists(p):
        return []
    data = json.load(open(p, encoding="utf-8"))
    slugs = [x.get("slug") or "" for x in posts]

    gaps = []
    for k in data.get("keywords", []):
        if k.get("cubierto"):
            continue
        vol, dif = k.get("volumen", 0), k.get("dificultad", -1)
        if vol < 500:
            continue
        if dif > 40:            # demasiado competida para un blog de nicho
            continue
        # ¿algún slug existente cubre la keyword?
        raices = _raices(k["keyword"])
        if any(raices <= _raices(s.replace("-", " ")) for s in slugs if s):
            continue
        # urgencia por la tabla de §3 de la skill
        if vol > 500 and (dif == -1 or dif < 40):
            urgencia = "ALTA"
        elif 100 <= vol <= 500 and dif < 30:
            urgencia = "MEDIA"
        else:
            continue

        ev = [{"senal": "gap_de_keyword", "keyword": k["keyword"], "volumen": vol,
               "dificultad": dif, "posicion_blog": k.get("posicion_blog", -1)}]
        raz = [f"keyword «{k['keyword']}» con {vol:,} búsquedas/mes y dificultad {dif}".replace(",", "."),
               "el blog no está en el top 10 (SERP vacancy)"]
        if dif == 0:
            raz.append("dificultad 0: es una oportunidad que se escapa hoy")
        # El slug se deriva de la keyword. Antes iba en None y la tarea quedaba inservible: el
        # productor no tenia sobre que escribir. Se veia en el plan como «CREAR» sin slug.
        # Sin año, que es la regla perenne del blog (los numeros de formulario si van).
        gaps.append({
            "task_id": f"col-cola3-{len(gaps)+1:03d}",
            "accion": "CREAR", "urgencia": urgencia,
            "slug": _slug_de(k["keyword"]), "titulo": k["keyword"].strip().capitalize(),
            "wp_post_id": None, "url": None, "sesiones_90d": 0,
            "keyword_principal": k["keyword"],
            "razones": raz, "evidencia": ev, "redirect_301": None,
        })
    return gaps

# ---------------------------------------------------------------- decisión

def decidir():
    env = cargar_env()
    ga4 = ga4_paginas()

    try:
        urls = sitemap_posts()
    except Exception as e:
        urls = []
        print(f"  ! sitemap inaccesible: {e}", file=sys.stderr)

    try:
        posts = posts_wp(env)
    except Exception as e:
        posts = []
        print(f"  ! REST inaccesible: {e}", file=sys.stderr)

    # completar con el sitemap lo que REST no traiga
    vistos = {p["slug"] for p in posts}
    for u in urls:
        s = u.rstrip("/").split("/")[-1]
        if s and s not in vistos:
            posts.append({"slug": s, "link": u, "title": {"rendered": s},
                          "content": {"rendered": ""}, "id": None, "status": "publish"})
            vistos.add(s)

    tareas, resumen = [], {"crear": 0, "actualizar": 0, "redirigir": 0}
    redirecciones_pendientes = []

    # Una sola consulta a GSC para toda la corrida: se reusa en cada página de la Cola 2.
    metricas_gsc = gsc_metricas()

    # Ahrefs se refresca con caché (7 días) y se cruza con GSC. Si la API no responde,
    # el plan sigue con GSC/Excel y deja la ausencia explícita en el log; nunca inventa
    # volumen, KD ni potencial.
    metricas_ahrefs = {}
    try:
        import importlib.util
        ruta_ahrefs = os.path.join(HOME, "scripts", "ahrefs.py")
        if os.path.exists(ruta_ahrefs):
            spec_a = importlib.util.spec_from_file_location("ahrefs", ruta_ahrefs)
            if spec_a is None or spec_a.loader is None:
                raise RuntimeError("no se pudo cargar scripts/ahrefs.py")
            mod_a = importlib.util.module_from_spec(spec_a)
            spec_a.loader.exec_module(mod_a)
            datos_a, _cache_a = mod_a.consultar(200)
            out_a = mod_a.construir(datos_a, metricas_gsc)
            mod_a.escribir(out_a)
            metricas_ahrefs = out_a.get("por_url") or {}
    except Exception as e:
        print(f"  ⚠ Ahrefs no disponible: {str(e)[:120]} — plan sin esta señal")

    for p in posts:
        slug = p.get("slug") or ""
        if not slug:
            continue
        titulo = (p.get("title") or {}).get("rendered", slug)
        crudo = (p.get("content") or {}).get("rendered", "") or ""
        txt = strip_tags(crudo)
        sesiones = ga4.get(slug, 0)
        ev, razones, urgencia = [], [], None

        # --- señal: año en el slug  → candidata a REDIRIGIR, pero solo si el destino existe
        #
        # Este bloque proponía 301 de `<slug>-2026` → `<slug>` sin comprobar nada, y eso es una
        # trampa: en este blog la URL con año suele ser la CANÓNICA y WordPress ya redirige la
        # forma perenne hacia ella (medido: `/valor-de-la-uvt/` → 301 → `/valor-de-la-uvt-2026/`,
        # que rankea en posición 2 con 22.550 de volumen). Proponer el 301 al revés creaba un
        # bucle y tiraba la URL que trae el tráfico. Ahora el destino se verifica antes.
        if anio_en_slug(slug) and not slug.startswith("salario-minimo"):
            anio = re.search(r"(20\d{2})", slug).group(1)
            perenne = re.sub(r"-(?:20\d{2})(?=-|$)", "", slug)
            # Un año que es parte del identificador legal no se toca nunca: `ley-2466-de-2025`
            # sin el año queda `ley-2466-de`, que no significa nada.
            nombre_legal = re.match(r"^(ley|decreto|resolucion|concepto|circular|sentencia)-", slug)
            # Y si al quitar el año el slug termina en conector, el destino también está roto.
            cola_rota = bool(re.search(r"-(de|del|la|el|los|las|y|o|a|en|para|por)$", perenne))
            destino = _estado_url(f"{BASE}/{perenne}/")
            # El destino solo sirve si TERMINA sirviendo el slug perenne. Hay tres trampas
            # medidas en este blog y las tres se ven iguales desde fuera («el destino responde
            # 200»), así que se distinguen por el slug FINAL, no por el código:
            #   · /declaracion-iva/ → 301 → /declaracion-iva-2025/  (vuelve a la fuente: bucle)
            #   · /reforma-tributaria-colombia/ → 301 → la home (destino que no es un artículo)
            #   · /informacion-exogena/ → 301 → /reporta-informacion-exogena/ (cadena)
            _final_slug = str(destino.get("final") or "").rstrip("/").split("/")[-1].lower()
            if nombre_legal or cola_rota or len(perenne) < 8:
                ev.append({"senal": "anio_en_slug", "valor": anio, "slug_actual": slug,
                           "slug_propuesto": perenne, "descartado": "el destino no es un slug válido"})
            elif destino.get("codigo") != 200:
                ev.append({"senal": "anio_en_slug", "valor": anio, "slug_actual": slug,
                           "slug_propuesto": perenne,
                           "descartado": f"el destino no existe (HTTP {destino.get('codigo') or 'sin respuesta'})"})
            elif _final_slug == slug.lower():
                # El perenne ya apunta acá: esta URL es la canónica. Moverla crearía un bucle.
                ev.append({"senal": "anio_en_slug", "valor": anio, "slug_actual": slug,
                           "slug_propuesto": perenne,
                           "descartado": f"ya es canónica: /{perenne}/ redirige a este artículo"})
            elif _final_slug != perenne.lower():
                # Cadena o destino que no es el artículo esperado: decidir a mano, no automatizar.
                ev.append({"senal": "anio_en_slug", "valor": anio, "slug_actual": slug,
                           "slug_propuesto": perenne, "destino_final": destino.get("final"),
                           "descartado": f"cadena: /{perenne}/ termina en /{_final_slug or 'la home'}/"})
            else:
                ev.append({"senal": "anio_en_slug", "valor": anio, "slug_actual": slug,
                           "slug_propuesto": perenne, "destino_verificado": 200})
                razones.append(f"URL con el año {anio} y la versión perenne responde 200 "
                               f"(/{perenne}/): el año queda obsoleto el 1 de enero")
                urgencia = "ALTA"

        # --- señal: nomenclatura de OTRO país en un artículo colombiano → ACTUALIZAR
        if txt:
            errores, historicos = escanear_texto(txt)
            if errores:
                terminos = sorted({e["termino"] for e in errores})
                ev.append({"senal": "nomenclatura_extranjera", "terminos": terminos,
                           "ocurrencias": len(errores),
                           "muestras": [e["contexto"] for e in errores[:2]]})
                razones.append(f"usa nomenclatura de otro país, no de la DIAN: {', '.join(terminos)}")
                urgencia = "URGENTE"

            # --- señal: desglose de cargas que no cuadra  → ACTUALIZAR
            if slug == "salario-minimo-colombia":
                d = revisar_cargas(txt)
                if d:
                    ev.append({"senal": "tabla_cargas_inconsistente", "detalle": d})
                    razones.append(f"tabla de cargas patronales: {d}")
                    urgencia = "ALTA"

        # --- señal: tráfico alto (peso para priorizar) ---
        if sesiones:
            ev.append({"senal": "trafico_90d", "sesiones": sesiones})

        # --- señal REAL de GSC: impresiones recuperables → ACTUALIZAR ---
        # Esto va ANTES del corte por `razones`, y ese orden es el arreglo: GSC se calculaba
        # después de `if not razones: continue`, así que NUNCA podía originar una tarea; solo
        # enriquecía las que ya existían por otra señal. Al corregir la señal falsa de
        # nomenclatura, la Cola 2 quedó en 0 porque GSC no estaba mirando.
        #
        # El criterio es el que documenta el comentario de abajo: una página con muchas
        # impresiones y CTR bajo tiene clics recuperables. Ese potencial ES la razón para
        # actualizarla — no hace falta que además tenga un año en el slug.
        g = metricas_gsc.get(_url_limpia(p.get("link")), {})
        impr, ctr = g.get("impresiones", 0), g.get("ctr", 0.0)
        # Techo conservador: un 8 % de CTR es lo típico al llegar a la posición 3. Es una
        # ESTIMACIÓN, no una promesa: sirve para ordenar, no para reportar resultados.
        potencial = max(0.0, impr * 0.08 - g.get("clics", 0)) if impr else 0.0
        # Umbral medido, no inventado: por debajo de 80 clics/mes recuperables el trabajo de
        # reescribir un artículo cuesta más de lo que devuelve. 80 ≈ 3 clics/día.
        if potencial >= 80:
            ev.append({"senal": "gsc_real", "impresiones": impr, "clics": g.get("clics"),
                       "ctr": ctr, "posicion": g.get("pos"), "ventana": g.get("ventana"),
                       "potencial_clics_mes": round(potencial)})
            razones.append(f"GSC: {impr:,.0f} impresiones · CTR {ctr:.2f} % · "
                           f"pos {g.get('pos', 0):.1f} · potencial ≈ {potencial:,.0f} clics/mes")
            if urgencia is None:
                urgencia = "ALTA" if potencial >= 250 else "MEDIA"

        if not razones:
            continue

        # Solo se redirige si el destino se verificó vivo. Una evidencia de año `descartada`
        # (nombre legal, slug roto, URL que ya es canónica o destino 404) deja la tarea como
        # ACTUALIZAR y el motivo queda registrado en la evidencia para revisión humana.
        _anio_ok = any(e["senal"] == "anio_en_slug" and e.get("destino_verificado") == 200
                       for e in ev)
        accion = "REDIRIGIR" if _anio_ok else "ACTUALIZAR"

        # Mover una URL (301) NO es trabajo editorial: es una decisión sobre la arquitectura
        # del sitio. Y en este blog casi siempre es al revés de lo que parece: la URL con año
        # es la que rankea (`retencion-en-la-fuente-2025` está en posición 2 con 6.350 de
        # volumen) y redirigirla tira ese posicionamiento a la basura. Por eso las propuestas
        # de 301 se apartan para que las decida una persona y no entran al productor.
        if accion == "REDIRIGIR":
            redirecciones_pendientes.append({
                "accion": "REDIRIGIR / 301",
                "url": p.get("link"), "wp_post_id": p.get("id"), "slug": slug,
                "destino_propuesto": f"{BASE}/{re.sub(r'-(?:20[0-9]{2})(?=-|$)', '', slug)}/",
                "urgencia": urgencia, "motivo": razones[-1] if razones else "",
                "revision_humana": ("confirmar que el destino conserva la intención y el "
                                    "posicionamiento antes de mover"),
                "evidencia": ev,
            })
            continue

        if not COLA2_ACTIVA:
            continue        # la cubre la Cola 0 de performance

        resumen[accion.lower()] += 1

        tareas.append({
            "task_id": f"col-cola2-{len(tareas)+1:03d}",
            "accion": accion,
            "cola": "Cola 2 · Actualización",
            "urgencia": urgencia,
            "slug": slug,
            "titulo": strip_tags(titulo)[:110],
            "wp_post_id": p.get("id"),
            "url": p.get("link"),
            "sesiones_90d": sesiones,
            "gsc": g or None,
            "potencial_clics_mes": round(potencial),
            "razones": razones,
            "evidencia": ev,
            "redirect_301": ({"de": p.get("link"),
                              "a": f"{BASE}/"
                                   f"{re.sub(r'-(?:20[0-9]{2})(?=-|$)', '', slug)}/"}
                             if accion == "REDIRIGIR" else None),
        })

    # --- Cola 1: novedades normativas del radar.
    # Va antes que la Cola 0 a propósito: una novedad normativa tiene ventana de vigencia y
    # pierde valor al envejecer, mientras que una instrucción de SEO espera. Si hay una novedad
    # urgente, es lo primero que hay que cubrir.
    cola1 = cola1_normativa(posts)
    if cola1:
        print(f"  Cola 1 (novedades normativas): {len(cola1)} tareas "
              f"({sum(1 for t in cola1 if t['accion']=='CREAR')} nuevas, "
              f"{sum(1 for t in cola1 if t['accion']=='ACTUALIZAR')} a actualizar)")
    tareas += cola1
    resumen["normativa"] = len(cola1)

    # --- Cola 0: performance real (GSC + GA4 + Ahrefs).
    #
    # El plan de paretos —una hoja de Excel del equipo de SEO— mandaba sobre todo lo demás:
    # decía qué tocar sin mirar qué consigue el blog en Google. Se retiró el 29-10-2026 por
    # decisión de la owner. Ahora la cola sale de `scripts/oportunidad.py`, que ordena por
    # clics recuperables reales (impresiones × brecha de CTR frente al listón de su tramo de
    # posición), corregidos por valor de negocio de GA4 y por obsolescencia del artículo.
    #
    # El archivo es `data/oportunidades.json`. Si no existe, la corrida sigue con las otras
    # colas: quedarse sin la cola principal no puede tumbar el plan entero.
    performance = []
    pendientes_humano = []
    ruta_perf = os.path.join(HOME, "data", "oportunidades.json")
    if os.path.exists(ruta_perf):
        try:
            pf = json.load(open(ruta_perf, encoding="utf-8"))
        except Exception as e:
            print(f"  ⚠ data/oportunidades.json ilegible: {e}")
            pf = {}
        for t in pf.get("plan", []):
            t = dict(t)
            t["cola"] = COLA_PERFORMANCE
            # Lo que necesita criterio humano (301, consolidar, mantener) no entra a la cola
            # de producción: el pipeline le pediría un artículo al modelo para una URL que
            # hay que redirigir.
            if t.get("requiere_humano"):
                _clave = (t.get("url_objetivo") or "").rstrip("/").lower()
                if any(p.get("url", "").rstrip("/").lower() == _clave
                       for p in pendientes_humano):
                    continue
                pendientes_humano.append({
                    "task_id": t.get("task_id"), "url": t.get("url_objetivo"),
                    "wp_post_id": t.get("wp_post_id"), "accion": t.get("accion"),
                    "prioridad": t.get("prioridad"), "puntaje": t.get("puntaje"),
                    "motivo": t.get("motivo"), "revision": t.get("revision_humana"),
                    "target": t.get("target_301"),
                })
                continue

            ev = t.get("evidencia") or {}
            g = ev.get("gsc") or {}
            ga = ev.get("ga4") or {}
            h = ev.get("ahrefs") or {}
            t["razones"] = [
                (f"Performance: {g.get('impresiones', 0):,} impresiones en posición "
                 f"{g.get('pos', 0):.1f} con CTR {g.get('ctr', 0) * 100:.2f} % frente a "
                 f"{g.get('ctr_tramo', 0) * 100:.2f} % del listón de su tramo → "
                 f"{t.get('clics_recuperables', 0):.0f} clics/mes recuperables"),
                f"Palanca: {t.get('palanca')} — {t.get('palanca_detalle')}",
                (f"Valor de negocio (GA4): {ga.get('sesiones', 0):,} sesiones y "
                 f"{ga.get('eventos_clave', 0)} eventos clave en la ventana"),
            ]
            if h.get("keyword_principal"):
                t["razones"].append(
                    f"Ahrefs: keyword «{h['keyword_principal']}» · "
                    f"{h.get('keywords', 0)} keywords · volumen {h.get('volumen', 0):,} · "
                    f"quick wins {h.get('quick_wins', 0)}")
            if ev.get("obsolescencia"):
                t["razones"].append("Obsolescencia: " + "; ".join(ev["obsolescencia"]))
            t["evidencia"] = [{
                "senal": "performance_gsc_ga4_ahrefs",
                "gsc": g, "ga4": ga, "ahrefs": h,
                "obsolescencia": ev.get("obsolescencia") or [],
                "criterio": (pf.get("meta") or {}).get("criterio"),
                "generado": (pf.get("meta") or {}).get("generado"),
            }]
            performance.append(t)
        if performance:
            print(f"  Cola 0 (performance): {len(performance)} tareas · "
                  f"{(pf.get('meta') or {}).get('clics_recuperables_totales', '?')} clics/mes "
                  f"recuperables en total")

    tareas += performance
    resumen["performance"] = len(performance)
    resumen["performance_humano"] = len(pendientes_humano)
    resumen["redirigir"] = len(redirecciones_pendientes)

    # --- Cola 3: huecos de keyword (Ahrefs), se suman a las tareas
    gaps = cola3_gaps(posts)
    tareas += gaps
    resumen["crear"] = len(gaps)

    # Orden global de §3 de la skill:
    # --- Qué ya se produjo ----------------------------------------------------------------
    # Cruce de estado.json y los borradores en disco.
    #
    # El slug de `estado.json` se guarda como URL completa («https://blog.alegra.com/colombia/x/») y
    # el de la tarea es pelado («x»). Compararlos tal cual hacía que esa mitad del cruce no
    # encontrara NUNCA nada: solo funcionaba la mitad de los borradores, y como `depurar.py` borra
    # los drafts a los 4 días, un refresh aplicado el 29-10-2026 volvió a encabezar el plan el
    # 02-11-2026 (uvt y seguridad social, los dos primeros turnos del día) sin que nadie lo hubiera
    # pedido. Se normaliza a slug pelado.
    #
    # Y el cruce con `estado.json` NO vuelve permanente la tarea: un pareto/refresh es ACTUALIZAR
    # una URL que ya existe, así que marcar como «ya producida» todo slug publicado mataría todas
    # las actualizaciones (la trampa de las 136 tareas). Se usa con ventana: mientras la evidencia
    # que justificó el refresh (GSC y GA4, 28 días) sea anterior al cambio, repetirlo es churn y
    # choca con la compuerta «un refresh no puede recortar».
    VENTANA_REFRESH_DIAS = 28

    def _slug_pelado(_s):
        _s = str(_s or "").strip().rstrip("/")
        if "://" in _s:
            _s = _s.split("://", 1)[1]
            _s = _s.split("/", 1)[1] if "/" in _s else ""
        _s = _s.strip("/")
        return _s.split("/")[-1] if "/" in _s else _s

    _PRODUCIDAS = set()
    _PRODUCIDAS_FECHA = {}
    try:
        _est = json.load(open(os.path.join(HOME, "data", "estado.json"), encoding="utf-8"))
        for _p in _est.get("publicaciones", []):
            _s = _slug_pelado(_p.get("slug"))
            if not _s:
                continue
            _f = str(_p.get("fecha") or "")[:10]
            if _f:
                _PRODUCIDAS_FECHA.setdefault(_s, set()).add(_f)
    except (OSError, ValueError):
        pass
    _dir_d = os.path.join(HOME, "data", "drafts")
    if os.path.isdir(_dir_d):
        for _f in os.listdir(_dir_d):
            if _f.endswith(".json") and not any(x in _f for x in ("_qa", "_hechos", "_verificacion")):
                try:
                    _d = json.load(open(os.path.join(_dir_d, _f), encoding="utf-8"))
                    _s = _slug_pelado(_d.get("slug"))
                    if _s:
                        _PRODUCIDAS.add(_s)
                except (OSError, ValueError):
                    pass

    # ORDEN DE ATENCIÓN: lo define _pase() acá abajo — novedades que caducan primero, después el
    # plan de paretos del equipo de SEO, después el resto. Ver el docstring de _pase().
    orden = {"URGENTE": 0, "ALTA": 1, "MEDIA": 2, "BAJA": 3}

    def _pase(t):
        """En qué turno se atiende la tarea. Decisión de Dana (13-10-2026).

        El orden anterior ponía TODA la Cola 1 por delante de la Cola 0, y el resultado fue que los
        paretos del equipo de SEO nunca llegaban a su turno: el radar encuentra entre 4 y 9
        novedades por día, así que siempre había una novedad «más urgente» y las 136 URLs del plan
        de paretos se quedaron en 1 atendida (0,7 %) después de una semana.

        La regla ahora:
          0. Novedades que CADUCAN o vienen de fuente de peso 9-10: van primero, sin discusión.
             Una condonación que vence el 11 de noviembre no puede esperar a mañana.
          1. El plan de paretos del equipo de SEO: es una instrucción del equipo, no una sugerencia.
          2. El resto de las novedades: se cubren, pero no le roban el turno a lo que ya rankea.
          3. Cola 2 · y 4. Cola 3 (huecos de keyword).

        OJO: que los paretos vayan antes que el resto de las novedades NO significa que un día con
        novedades se los salte. El orden de esta función se INTERCALA después (ver más abajo, en
        `intercalar`): con dos turnos por día sale una novedad y un pareto, y en un día sin
        novedades salen los dos paretos. Dana lo pidió explícito el 15-10-2026: «los días sin
        novedades debes abordar los paretos».

        El 15-10-2026 esta función tuvo un `return 1` para los CREAR (para garantizar la fecha del
        día). Se sacó: en un día sin noticia, el turno es del equipo de SEO, no de un artículo nuevo
        por hueco de keyword.
        """
        cola = str(t.get("cola", ""))
        if cola.startswith("Cola 1") and t.get("al_frente"):
            return 0
        if cola.startswith("Cola 0"):
            return 1
        if cola.startswith("Cola 1"):
            return 2
        if cola.startswith("Cola 2"):
            return 3
        return 4

    def _ya_producida(t):
        """¿Esta tarea ya tiene su pieza hecha?

        El plan se rearma todos los dias, asi que sin esto vuelve a listar como pendiente lo que ya
        se produjo — y el productor la toma otra vez. Paso dos veces: el 09-10-2026 quedaron DOS
        borradores del mismo tema (posts 231182 y 231184) compitiendo en Google, y el plan de hoy
        encabezaba con «precios de transferencia» y «pago de liquidacion», que ya estaban hechos.
        El cruce se hace por slug: una tarea de ACTUALIZAR produce <slug>-revision.

        Desde el 02-11-2026 tambien cuenta lo que dice estado.json (con slug normalizado) dentro de
        la ventana de la evidencia: un refresh aplicado hace cuatro dias no se repite.
        """
        s = _slug_pelado(t.get("slug"))
        if not s:
            return False
        if (s in _PRODUCIDAS) or (f"{s}-revision" in _PRODUCIDAS):
            return True
        _fs = _PRODUCIDAS_FECHA.get(s)
        if _fs:
            try:
                _ult = max(datetime.strptime(f, "%Y-%m-%d") for f in _fs)
                if (datetime.now() - _ult).days <= VENTANA_REFRESH_DIAS:
                    return True
            except ValueError:
                pass
        return False

    def peso(t):
        # El valor de una tarea no se mide igual en cada cola:
        #  · Cola 3 (gaps): volumen de búsqueda dividido por dificultad.
        #  · Cola 2 (actualizar): **impresiones recuperables** medidas con GSC. Ordenar por
        #    tráfico pasado ponía arriba páginas que ya no tienen margen y dejaba abajo las
        #    que tienen 50.000 impresiones con 0,1 % de CTR.
        #  · Cola 0 (paretos): del equipo manda QUE tocar, no en que orden. El Excel no
        #    sabe cuanta impresion se pierde; GSC si. Ordenar por el Excel puso
        #    aportes-parafiscales (451 clics recuperables) antes que tabla-de-retencion
        #    (10.175). Se ordena por clics recuperables, igual que la Cola 2.
        vol = next((e["volumen"] for e in t["evidencia"] if e["senal"] == "gap_de_keyword"), 0)
        dif = next((e["dificultad"] for e in t["evidencia"] if e["senal"] == "gap_de_keyword"), 1)
        #  · Cola 1 (novedades): manda el **impacto en el negocio**. No compite por tráfico
        #    todavía —nadie busca lo que acaba de salir— así que ordenarla por volumen o por
        #    sesiones la hundiría. Y ordenarla por peso de fuente sube los borradores de ley
        #    por encima de lo que ya rige y caduca.
        if t.get("cola") == "Cola 1 · Normativa":
            score = t.get("impacto", 0)
        elif str(t.get("cola", "")).startswith("Cola 0") and t.get("score"):
            # El score ya viene calculado por oportunidad.py: clics recuperables medidos
            # contra el listón del propio blog, corregidos por valor de negocio (GA4) y por
            # obsolescencia. Recalcularlo acá con una curva de manual lo contradiría.
            score = t["score"]
        elif str(t.get("cola", "")).startswith("Cola 0"):
            # Sin score (tarea vieja o generada a mano): se cae a la cuenta por GSC.
            _g = metricas_gsc.get(_url_limpia(t.get("url_objetivo") or ""), {}) or {}
            _imp = _g.get("impresiones") or 0
            _pos = _g.get("pos") or 0
            _cli = _g.get("clics") or 0
            if _pos < 3:
                _esp = 0.15
            elif _pos < 5:
                _esp = 0.07
            elif _pos < 8:
                _esp = 0.045
            elif _pos < 12:
                _esp = 0.025
            else:
                _esp = 0.015
            score = max(0.0, _imp * _esp - _cli) if _imp else 0.0
        elif vol:
            score = vol * (1 / max(dif, 1))
        elif t.get("potencial_clics_mes"):
            score = t["potencial_clics_mes"]
        else:
            score = t.get("sesiones_90d", 0)
        return (_pase(t), orden.get(t["urgencia"], 9), -score)

    # Las ya producidas van al final (no se borran: quedan como registro de lo hecho).
    tareas.sort(key=lambda t: (_ya_producida(t),) + peso(t))
    for _t in tareas:
        _t["ya_producida"] = _ya_producida(_t)

    # --- INTERCALADO: que ninguna cola le tape el turno a la otra -------------------------
    # Los dos objetivos del pipeline importan igual —cubrir novedades y posicionar lo que ya
    # rankea— y con un orden estricto uno de los dos se queda sin turno. Pasó en las dos
    # direcciones: con las novedades primero, un día de 4-9 novedades dejaba a los paretos en 1
    # atendida de 136; con los paretos primero, las novedades se atrasaban. Alternando, con dos
    # turnos por día sale una novedad y un pareto, y en un día SIN novedades salen los dos paretos
    # —que es lo que Dana pidió el 15-10-2026: «los días sin novedades debes abordar los paretos».
    pendientes = [t for t in tareas if not t["ya_producida"]]
    producidas = [t for t in tareas if t["ya_producida"]]

    def grupo(t):
        cola = str(t.get("cola", ""))
        if cola.startswith("Cola 1") and t.get("al_frente"):
            return "urgente"
        if cola.startswith("Cola 0"):
            return "pareto"
        if cola.startswith("Cola 1"):
            return "novedad"
        return "resto"

    urgentes = [t for t in pendientes if grupo(t) == "urgente"]
    paretos = [t for t in pendientes if grupo(t) == "pareto"]
    novedades = [t for t in pendientes if grupo(t) == "novedad"]
    resto = [t for t in pendientes if grupo(t) == "resto"]

    alternado = []
    for nov, par in zip_longest(novedades, paretos):
        if nov is not None:
            alternado.append(nov)
        if par is not None:
            alternado.append(par)

    tareas = urgentes + alternado + resto + producidas

    # --- Gate de canibalización en el PLAN -------------------------------------------------
    # Una tarea CREAR cuyo tema ya tiene dueño no se encola: se marca y se explica por qué.
    # Hacerlo acá —y no solo en la compuerta de publicación— ahorra las ~150 llamadas al
    # modelo que cuesta redactar un artículo que después se va a bloquear. El 22-10-2026 se
    # pagó esa corrida completa (1.945 palabras) para descubrir al final que el tema era del
    # post 231164.
    try:
        import canibalizacion as _canib
        _corpus = _canib.cargar_corpus()
        # Tareas que una corrida anterior ya intentó y la compuerta bloqueó. Sin esto vuelven
        # a entrar al digest todos los días y el productor quema una corrida entera
        # redescubriendo lo mismo: el 28-10-2026 col-pareto-021 (canibalización con el post
        # 23227) apareció, se reclamó y se bloqueó otra vez, gastando ~20 llamadas al modelo.
        _bk_all = {}
        try:
            _bk_all = json.load(open(os.path.join(HOME, "data", "tareas_bloqueadas.json"),
                                     encoding="utf-8")) or {}
        except (OSError, ValueError):
            pass
        # El archivo guarda los bloqueos dentro de {"nota":…, "tareas":{…}}. Sin desanidar,
        # `_bloqueo_vigente` buscaba el task_id en la raíz y no encontraba nunca nada: las
        # tareas bloqueadas volvían al digest todos los días (medido el 11-11-2026: el plan
        # volvió a ofrecer los refrescos de salario mínimo 2025 y renta 2025 ya bloqueados).
        if isinstance(_bk_all, dict) and isinstance(_bk_all.get("tareas"), dict):
            _bk_all = _bk_all["tareas"]
        _descartadas = 0
        # --- Dueño vivo por keyword (lo que el gate de intención no ve) -------------------
        # `canibalizacion.evaluar` puntúa intención y título, y con un título vivo largo y
        # descriptivo el Jaccard se diluye; con una sigla, ni cruza. Medido el 05-11-2026:
        # «Devolución del IVA» contra «Devolución del IVA 2026 en Colombia: consulta con
        # cédula…» dio 10 puntos e «Impuesto al valor agregado» contra «IVA en Colombia
        # 2026: guía completa» dio 0 — las dos apuntaban a páginas vivas con tráfico
        # (/devolucion-de-iva: 88.862 impresiones y 1.810 clics en 28 días).
        # Regla: si la frase nuclear de la keyword ya vive en el título o el slug de un post
        # publicado, la tarea no es CREAR. Si esa página necesita refresco, lo trae la Cola 0
        # por su CTR medido; no se le inventa un vecino.
        _STOP = {"de", "del", "la", "el", "los", "las", "en", "para", "por", "con", "y",
                 "un", "una", "que", "como", "al", "se", "su", "sus", "lo", "a",
                 # El verbo copulativo no es tema: «QUE SON los parafiscales», «AIU QUE ES».
                 # Sin esto la keyword quedaba con dos tokens y no entraba al caso de una
                 # sola palabra del dueño por sustantivo (medido el 06-11-2026).
                 "son", "es", "ser", "esta", "estan", "hay"}
        # Sigla ↔ nombre largo: el gate nunca cruza las dos formas.
        _SIGLAS = {"impuesto valor agregado": "iva",
                   "impuesto sobre valor agregado": "iva",
                   "retencion fuente": "retefuente",
                   "registro unico tributario": "rut"}

        def _plano(x):
            x = str(x or "").translate(
                str.maketrans("áéíóúüñÁÉÍÓÚÜÑ", "aeiouunAEIOUUN")).lower()
            return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", x)).strip()

        def _nucleo(x):
            return " ".join(w for w in _plano(x).split()
                            if w not in _STOP and not re.fullmatch(r"20\d\d", w))

        def _toks(x):
            return _nucleo(x).split()

        def _igual(a, b):
            """Misma palabra por prefijo: «retencion»/«retenciones», «consultar»/«consulta»."""
            n = max(5, min(len(a), len(b)) - 2)
            return a[:n] == b[:n]

        def _contiene(tx, kw):
            """¿La frase kw aparece, en orden, dentro de tx? (comparando por prefijo)"""
            if not kw or not tx:
                return False
            k = len(kw)
            for i in range(len(tx) - k + 1):
                if all(_igual(kw[j], tx[i + j]) for j in range(k)):
                    return True
            return False

        def _impresiones(slug):
            for _u, _d in (metricas_gsc or {}).items():
                if str(_u).rstrip("/").endswith("/" + str(slug)):
                    return (_d or {}).get("impresiones") or 0
            return 0

        # Modificadores de consulta y de cantidad («base», «topes», «consultar», «verificar»,
        # «mes», país): acompañan a cualquier keyword y no identifican el tema.
        _MODS = {"base", "bases", "tope", "topes", "monto", "montos", "valor", "valores",
                 "tabla", "tablas", "guia", "consultar", "consulta", "consultas",
                 "verificar", "calcular", "calculo", "tiempo", "cuando", "cuanto",
                 "cuanta", "cuantos", "cuantas", "pasos", "requisitos", "mes", "anual",
                 "mensual", "actualizado", "colombia",
                 # Sustantivos de cantidad: «tasa de desempleo» es desempleo, «incremento del
                 # ipc» es el IPC. Sin esto el token acompaña y el tema se pierde (06-11-2026).
                 "tasa", "tasas", "incremento", "incrementos", "variacion",
                 # Ruido de dominio en las consultas: «debolucion del iva .COM», «WWW …».
                 "com", "www", "net", "org",
                 # «buscar cufe» es la misma consulta que «consultar cufe»: el verbo de
                 # navegación no es tema (13-11-2026, tres CREAR del mismo CUFE).
                 "buscar",
                 # La entidad que administra el trámite no es el tema: «dian cufe» y «cufe
                 # dian consulta» son el CUFE, y su dueño es /verificar-factura-electronica
                 # («Verificar CUFE en Colombia…»). Con «dian» como token obligatorio el
                 # dueño no aparecía porque su título no dice «dian» (13-11-2026).
                 "dian",
                 # «Excedente significado» es la consulta de definición de /glosario/excedente;
                 # el sustantivo de intención no identifica un tema distinto (13-11-2026).
                 "significado"}

        def _parecido(a, b):
            """Typos y variantes de consulta: «debolucion» por «devolucion»."""
            if len(a) < 6 or len(b) < 6:
                return False
            import difflib
            return difflib.SequenceMatcher(None, a, b).ratio() >= 0.85

        def _misma(a, b):
            """Misma palabra de verdad: igual, plural, o typo de una letra.

            `_igual` compara por prefijo y sirve para frases, pero en el sustantivo confunde
            «responsabilidad» con «responsable» (y mandaba «responsabilidad 49» a
            /responsable-de-iva/ en vez del post de códigos del RUT, medido el 06-11-2026).
            """
            if a == b:
                return True
            # Palabra partida por la consulta: «de volucion del iva .com» (600 búsquedas)
            # llega con «volucion» suelto y el dueño /devolucion-de-iva no aparecía porque
            # la diferencia de largo (2) excede el typo de una letra. Un token de 6+ letras
            # contenido en otro es la misma palabra partida, no un tema distinto.
            if len(a) >= 6 and len(b) >= 6 and (a in b or b in a):
                return True
            for x, y in ((a, b), (b, a)):
                if (x == y + "s" or x == y + "es") and len(x) - len(y) <= 2:
                    return True
            return abs(len(a) - len(b)) <= 1 and _parecido(a, b)

        def _dueno_sustantivo(toks_):
            """Dueño por el SUSTANTIVO del tema, no por la frase contigua.

            El gate compara frases y se le escapan las variantes de consulta. Medido el
            06-11-2026: los 9 CREAR que quedaban «utilizables» eran variantes de páginas vivas
            (/devolucion-de-iva 97.824 impresiones, /todo-sobre-el-iva 30.605,
            /aportes-parafiscales 14.345, /ipc-2026-colombia 16.316,
            /conoce-los-nuevos-codigos-de-responsabilidades-dispuestos-en-el-rut 19.607):
            «debolucion del iva .com», «consultar el iva», «que son los parafiscales»,
            «incremento del ipc para el 2026», «tasa de desempleo», «aiu que es».

            Un post solo es dueño si cubre TODOS los tokens con carga. Con uno suelto,
            «liquidación» o «topes» caerían en cualquier artículo y se descartarían huecos reales.
            Los códigos numéricos («responsabilidad 49») no identifican el tema por sí solos.
            """
            carga = [w for w in toks_
                     if w not in _MODS and not re.fullmatch(r"\d{1,4}", w)]
            if not carga:
                return None
            _mej = []
            for _p in posts:
                _slug = (_p.get("slug") or "").lower()
                _segs = [x for x in _slug.split("-") if x]
                _tx = _toks(f"{_p.get('titulo') or (_p.get('title') or {}).get('rendered') or ''} "
                            f"{_p.get('slug') or ''}")
                _cubre = 0
                for _w in carga:
                    if (any(_misma(_w, _z) for _z in _tx)
                            or any(_misma(_w, _z) for _z in _segs)):
                        _cubre += 1
                if _cubre == len(carga):
                    _mej.append((_impresiones(_p.get("slug")), _p))
            if not _mej:
                # Fuera de `posts` también hay dueños vivos: el glosario vive en
                # /colombia/glosario/<slug> y no está ni en post-sitemap.xml ni en
                # /wp/v2/posts, así que el gate no lo veía. Medido el 13-11-2026:
                # «Egresos» y «Excedente» entraban como CREAR mientras
                # /glosario/que-es-un-egreso-en-contabilidad sumaba 26.082 impresiones
                # y /glosario/excedente 4.923, las dos con clics reales.
                for _u, _d in (metricas_gsc or {}).items():
                    _s = str(_u).rstrip("/").split("/")[-1].lower()
                    _segs = [x for x in _s.split("-") if x]
                    if _segs and all(any(_misma(_w, _z) for _z in _segs) for _w in carga):
                        _mej.append(((_d or {}).get("impresiones") or 0,
                                     {"id": None, "slug": _s, "titulo": _s, "url": str(_u)}))
            if not _mej:
                return None
            return max(_mej, key=lambda m: m[0])[1]

        def _dueno_vivo(t):
            kw = _toks(t.get("keyword_principal") or t.get("titulo") or "")
            if not kw:
                return None
            sigla = _SIGLAS.get(" ".join(kw))
            if sigla:
                # La sigla identifica el tema en el slug. Manda la que la lleva en la cabeza
                # («iva-en-colombia-2026» antes que «devolucion-de-iva» o «iva-a-compras…»);
                # entre iguales, la que más impresiona es la guía del clúster.
                _cand = [_p for _p in posts
                         if sigla in (_p.get("slug") or "").lower().split("-")]
                _cab = [_p for _p in _cand
                        if (_p.get("slug") or "").lower().split("-")[0] == sigla]
                return max(_cab or _cand, key=lambda p: _impresiones(p.get("slug")),
                           default=None)
            # La keyword ES la sigla («retefuente 2026», «consultar iva 2026»): el gate tampoco
            # cruza al revés. Se busca el nombre largo en el título o la sigla en la cabeza del
            # slug, y entre iguales manda la que más impresiona.
            _largos = [k for k, v in _SIGLAS.items() if kw[0] == v]
            if _largos:
                _lt = _largos[0].split()
                _cand = []
                for _p in posts:
                    _tx = _toks(f"{_p.get('titulo') or (_p.get('title') or {}).get('rendered') or ''} "
                                f"{_p.get('slug') or ''}")
                    if _contiene(_tx, _lt) or kw[0] in (_p.get("slug") or "").lower().split("-"):
                        _cand.append(_p)
                return max(_cand, key=lambda p: _impresiones(p.get("slug")), default=None)
            # Un sustantivo suelto («parafiscales», «desempleo», «aiu») no basta para comparar
            # frases, pero sí para preguntar si ya hay un post del tema: lo resuelve
            # _dueno_sustantivo, que exige que UN post cubra todos los tokens con carga.
            if len(kw) < 2 or len(" ".join(kw)) < 9:
                return _dueno_sustantivo(kw)
            _carga = [w for w in kw if w not in _MODS]
            if len(_carga) >= 2:
                # Guarda del artículo anual: «salario mínimo 2027», «UVT 2027» y sus hermanos
                # son piezas nuevas cada año aunque el título del año anterior comparta todas
                # las palabras. Si la keyword trae año y el candidato trae otro, no es el dueño.
                _anio_kw = re.search(r"\b(20\d\d)\b", str(t.get("keyword_principal") or t.get("titulo") or ""))
                _anio_kw = _anio_kw.group(1) if _anio_kw else None
                _mejores = []
                for _p in posts:
                    if _anio_kw:
                        _txt_p = f"{_p.get('titulo') or ''} {_p.get('slug') or ''}"
                        _anio_p = re.search(r"\b(20\d\d)\b", _txt_p)
                        if _anio_p and _anio_p.group(1) != _anio_kw:
                            continue
                    _tx = _toks(f"{_p.get('titulo') or (_p.get('title') or {}).get('rendered') or ''} "
                                f"{_p.get('slug') or ''}")
                    _n = sum(1 for w in _carga if any(_igual(w, z) for z in _tx))
                    if _n >= 2:
                        _mejores.append((_n, _impresiones(_p.get("slug")), _p))
                if _mejores:
                    return max(_mejores, key=lambda m: (m[0], m[1]))[2]
            # Se compara la frase nuclear (las dos primeras palabras con carga) además de la
            # frase completa: el título vivo intercala palabras («devolución del iva 2026 en
            # colombia: consulta CON cédula…») y la frase entera deja de ser contigua. El
            # 06-11-2026 eso dejó pasar cinco variantes de «devolución del iva consultar
            # cédula» contra el post 231351 (88.862 impresiones), que el gate puntuó 34,4 —
            # por debajo del umbral, o sea que tampoco frenaba en la compuerta.
            _cab = kw[:2]
            _cand = []
            _anio_kw2 = re.search(r"\b(20\d\d)\b", str(t.get("keyword_principal") or t.get("titulo") or ""))
            _anio_kw2 = _anio_kw2.group(1) if _anio_kw2 else None
            for _p in posts:
                if _anio_kw2:
                    _anio_p2 = re.search(r"\b(20\d\d)\b", f"{_p.get('titulo') or ''} {_p.get('slug') or ''}")
                    if _anio_p2 and _anio_p2.group(1) != _anio_kw2:
                        continue
                _tx = _toks(f"{_p.get('titulo') or (_p.get('title') or {}).get('rendered') or ''} "
                            f"{_p.get('slug') or ''}")
                if _contiene(_tx, kw) or _contiene(_tx, _cab):
                    _cand.append(_p)
            # Entre varios que contienen la frase, el que más impresiona es el dueño del tema.
            return (max(_cand, key=lambda p: _impresiones(p.get("slug")), default=None)
                    or _dueno_sustantivo(kw))

        def _bloqueo_vigente(_t):
            """El bloqueo solo vale si habla de ESTA novedad.

            `decidir.py` numera las tareas por posición (col-cola1-N), así que el bloqueo de
            una novedad vieja cae sobre una de hoy: el 05-11-2026 la novedad de peso 9 de
            MinTrabajo (CGT / concertación del salario mínimo 2027) salió `bloqueada_antes`
            por un motivo que hablaba de la Resolución DIAN 000034 y del post de inventarios.
            Se compara el bloqueo contra el título: si no comparte al menos dos conceptos, no
            aplica y la novedad se vuelve a evaluar.
            """
            e = _bk_all.get(str(_t.get("task_id")))
            if not e:
                return None
            if _t.get("origen") != "radar":
                return e
            _a = _toks(_t.get("titulo") or "")
            _b = _toks(f"{e.get('titulo') or ''} {e.get('motivo') or ''}")
            _n = sum(1 for x in set(_a) for y in set(_b) if _igual(x, y))
            return e if _n >= 2 else None

        _temas_vistos = {}
        for _t in tareas:
            if _t.get("ya_producida"):
                continue
            # Lo que ya está bloqueado no se vuelve a servir, sea CREAR o ACTUALIZAR.
            if _bloqueo_vigente(_t) is not None:
                _t["ya_producida"] = True
                _t["bloqueada_antes"] = True
                continue
            if str(_t.get("accion", "")).upper() != "CREAR":
                continue
            # Consulta navegacional, no tema editorial: «www.devolucioniva.dnp.gov.co consultar
            # saldo» lleva el dominio en la keyword y una pieza no le sirve a nadie (13-11-2026).
            if re.search(r"\bwww\b|[\w-]+\.(gov|com|co|net|org)\b",
                         str(_t.get("keyword_principal") or _t.get("titulo") or ""), re.I):
                _t["ya_producida"] = True
                _t["razones"] = list(_t.get("razones") or []) + [
                    "DESCARTADA: consulta navegacional (la keyword trae un dominio), no es un tema "
                    "para un artículo."]
                _descartadas += 1
                continue
            # Dos CREAR del mismo plan con el mismo sustantivo son la misma pieza («dian
            # cufe», «cufe dian consulta», «buscar cufe»). Queda la primera y el resto se
            # marca: si no, el productor puede gastar dos turnos en el mismo artículo.
            _clave = " ".join(sorted(set(_toks(_t.get("keyword_principal")
                                               or _t.get("titulo") or ""))))
            if _clave:
                if _clave in _temas_vistos:
                    _t["ya_producida"] = True
                    _t["razones"] = list(_t.get("razones") or []) + [
                        f"DESCARTADA: mismo tema que «{_temas_vistos[_clave]}» en este plan."]
                    _descartadas += 1
                    continue
                _temas_vistos[_clave] = _t.get("task_id")
            _dueno = _dueno_vivo(_t)
            if _dueno:
                _t["ya_producida"] = True
                _t["dueno_vivo"] = {"id": _dueno.get("id"), "slug": _dueno.get("slug")}
                _tit_dueno = (_dueno.get("titulo")
                              or (_dueno.get("title") or {}).get("rendered")
                              or _dueno.get("slug"))
                _t["razones"] = list(_t.get("razones") or []) + [
                    f"DESCARTADA: el tema ya tiene dueño vivo — «{_tit_dueno}» "
                    f"(/{_dueno.get('slug')}/). No se crea un vecino; el refresco, si hace "
                    f"falta, lo pide la cola de performance por su CTR."]
                _descartadas += 1
                continue
            _v = _canib.evaluar(_t.get("titulo") or _t.get("keyword_principal") or "",
                                _t.get("keyword_principal") or "",
                                _t.get("slug") or _t.get("slug_sugerido") or "",
                                corpus=_corpus)
            if _v["veredicto"] == "bloquear":
                _t["ya_producida"] = True
                _t["bloqueada_por_canibalizacion"] = _v["competidores"][:3]
                _t["razones"] = list(_t.get("razones") or []) + [
                    f"DESCARTADA: el tema ya lo cubre «{_v['competidores'][0]['titulo']}» "
                    f"({_v['competidores'][0]['puntaje']} puntos de solapamiento). "
                    f"Corresponde actualizar ese post, no crear otro."]
                _descartadas += 1
        if _descartadas:
            print(f"  canibalización: {_descartadas} tarea(s) CREAR descartada(s) "
                  f"porque el tema ya está publicado")
    except Exception as _e:
        print(f"  ! gate de canibalización no disponible: {_e}", file=sys.stderr)

    # El resumen se recalcula sobre las tareas que quedaron. Los contadores por cola se
    # llenaban por separado y quedaban mintiendo: decía «actualizar: 0» con 13 ACTUALIZAR
    # en la lista, y no contaba los CREAR de temporada. `redirigir` se conserva tal cual
    # porque cuenta los 301 apartados para decisión humana, no tareas de producción.
    resumen["crear"] = sum(1 for t in tareas if str(t.get("accion", "")).upper() == "CREAR")
    resumen["actualizar"] = sum(1 for t in tareas if str(t.get("accion", "")).upper() == "ACTUALIZAR")
    resumen["utilizables"] = sum(1 for t in tareas if not t.get("ya_producida"))
    resumen["ya_producidas"] = sum(1 for t in tareas if t.get("ya_producida"))

    plan = {
        "generado": datetime.now(timezone.utc).isoformat(),
        "universo": {"posts_analizados": len(posts), "urls_sitemap": len(urls)},
        "resumen": resumen,
        "tareas": tareas,
        # Decisiones que el equipo de SEO dejó marcadas para una persona: 301, 410,
        # reorientar a SAD y mantener. Se publican aparte para que no se confundan con
        # trabajo pendiente de producción ni se cuenten como tareas del día.
        "pendientes_humano": pendientes_humano + redirecciones_pendientes,
        "fuentes_pendientes": [
            "Ahrefs/GSC — caída de posiciones (GSC aún sin conectar en Ahrefs; "
            "solo afecta a esta señal, no a Cola 3)",
            "radar_latest.json — normativa nueva (Cola 1, aún sin primer ciclo)",
        ],
    }
    os.makedirs(os.path.join(HOME, "data"), exist_ok=True)
    # Escritura atómica: se vuelca a un temporal y se renombra. Si una corrida lenta termina
    # mientras alguien editó el plan a mano, el rename evita dejarlo a medias o pisarlo con
    # un archivo truncado. En Windows os.replace es atómico igual que en Linux.
    destino = os.path.join(HOME, "data", "plan_editorial.json")
    tmp = destino + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, destino)

    # --- Digest del dia ---------------------------------------------------------------------
    # El plan completo pesa ~750.000 caracteres (253 tareas de ~2.200 cada una) y el productor
    # usa el 5%: las primeras. Pero lo lee ENTERO, y eso se paga en cada una de las ~156 llamadas
    # al modelo de una corrida — el contexto llega a 148.000 tokens y cada respuesta tarda ~21 s.
    # Medido el 14-10-2026: el 91% del tiempo de la corrida es esperando al modelo, y la causa
    # principal es este archivo.
    #
    # Este digest lleva SOLO las tareas pendientes que de verdad pueden tocarle hoy, con los campos
    # que necesita para decidir y trabajar. El plan completo sigue existiendo para auditar.
    # Cada tarea trae campos que el productor NO usa y que pesan: `evidencia` (las señales crudas
    # de GSC/keywords) y `razones` (la explicación de por qué se eligió). Se recortan: para decidir
    # y escribir alcanza con esto. Baja el digest a la mitad otra vez.
    CAMPOS_QUE_SIRVEN = (
        "task_id", "cola", "origen", "accion", "accion_especifica", "urgencia", "slug",
        "slug_sugerido", "titulo", "keyword_principal", "contexto", "brief", "tipo",
        "con_plazo", "al_frente", "peso", "impacto", "orden_seo", "prioridad",
        # Sin estos dos el productor redactaba un artículo nuevo para una URL que ya
        # existe: `wp_post_id` es lo único que hace que la escritura vaya al post vivo
        # y no a un `<slug>-revision`. `modo` conserva la intensidad que pidió SEO.
        "wp_post_id", "modo", "url_objetivo",
        # Y sin estos el productor no sabe QUÉ tocar ni por qué: `palanca` decide si se
        # reescribe el cuerpo o solo el título/meta, y `motivo` es la medición que
        # justifica la tarea. Se perdían al adelgazar el digest (29-10-2026).
        "palanca", "palanca_detalle", "clics_recuperables", "motivo",
    )

    def _adelgazar(t):
        return {k: v for k, v in t.items() if k in CAMPOS_QUE_SIRVEN and v not in (None, "", [], {})}

    # --- CUPO POR CAMINO ---------------------------------------------------------------
    # El digest se cortaba en 8 tareas planas. Como hay 591 paretos pendientes, el corte
    # caia siempre dentro de Cola 0: el productor veia 8 paretos y NUNCA una tarea de
    # contenido nuevo (Cola 3) ni una novedad (Cola 1). Resultado del 27-10-2026: el
    # portal no recibio ni una pieza nueva y el camino NUEVO quedo muerto sin que nadie
    # lo viera. El recorte debe respetar los tres caminos, no llenarse del que tenga cola.
    PENDIENTES_EN_EL_DIGEST = 8
    CUPO_NUEVO, CUPO_ACTUALIZAR = 3, 5

    _pend = [t for t in tareas if not t.get("ya_producida")]

    def _camino(t):
        # El camino es la ACCION, no la cola: es lo que el productor tiene que hacer.
        return "nuevo" if str(t.get("accion", "")).upper() == "CREAR" else "actualizar"

    _nuevos = [t for t in _pend if _camino(t) == "nuevo"]
    _actual = [t for t in _pend if _camino(t) == "actualizar"]

    # Se respeta el orden ya calculado (urgentes y alternado): se toman de cada lista en
    # el orden en que quedaron, sin reordenar nada.
    _elegidos, _usados = [], {"nuevo": 0, "actualizar": 0}
    for _t in _pend:
        _c = _camino(_t)
        _tope = CUPO_NUEVO if _c == "nuevo" else CUPO_ACTUALIZAR
        if _usados[_c] < _tope:
            _elegidos.append(_t)
            _usados[_c] += 1
        if len(_elegidos) >= PENDIENTES_EN_EL_DIGEST:
            break
    # Si un camino no lleno su cupo, el otro ocupa el resto (no se desperdicia turno).
    if len(_elegidos) < PENDIENTES_EN_EL_DIGEST:
        for _t in _pend:
            if _t not in _elegidos:
                _elegidos.append(_t)
            if len(_elegidos) >= PENDIENTES_EN_EL_DIGEST:
                break

    # --- PISO DE PALABRAS PARA LO QUE SE REHACE ---------------------------------------
    # Las tareas en data/rehacer.json tienen un borrador rechazado y un piso medido contra
    # el articulo vivo. Si el digest no lleva ese piso, el productor vuelve a entregar algo
    # mas corto que el vivo y el QA lo rechaza otra vez: se paga la corrida dos veces por
    # el mismo motivo. El piso viaja con la tarea.
    _piso = {}
    try:
        _rh = os.path.join(HOME, "data", "rehacer.json")
        if os.path.exists(_rh):
            _piso = (json.load(open(_rh, encoding="utf-8")) or {}).get("tareas") or {}
    except Exception as _e:
        print(f"  ! no pude leer rehacer.json: {_e}", file=sys.stderr)

    pendientes = [_adelgazar(t) for t in _elegidos]
    for _p in pendientes:
        _r = _piso.get(str(_p.get("task_id")))
        if _r:
            _p["rehacer"] = {
                "motivo": _r.get("motivo"),
                "palabras_vivo": _r.get("palabras_vivo"),
                "minimo_exigido": _r.get("minimo_exigido"),
                "exige": _r.get("exige"),
            }
    print("  digest: %d NUEVO + %d ACTUALIZAR "
          "(hay %d NUEVO y %d ACTUALIZAR pendientes)"
          % (_usados["nuevo"], _usados["actualizar"], len(_nuevos), len(_actual)))
    digest = {
        "generado": plan["generado"],
        "resumen": plan.get("resumen"),
        "nota": ("Solo las primeras tareas pendientes y con los campos que hacen falta, para no "
                 "cargar el plan completo. El plan entero esta en data/plan_editorial.json: NO "
                 "hace falta leerlo."),
        "tareas": pendientes,
        "total_tareas_en_el_plan": len(tareas),
        "tareas_pendientes_en_total": sum(1 for t in tareas if not t.get("ya_producida")),
    }
    ruta_digest = os.path.join(HOME, "data", "plan_del_dia.json")
    with open(ruta_digest, "w", encoding="utf-8") as f:
        json.dump(digest, f, ensure_ascii=False, indent=2)
    print(f"\n  digest del dia: {os.path.getsize(ruta_digest):,} caracteres "
          f"({len(pendientes)} tareas) — el plan completo pesa "
          f"{os.path.getsize(os.path.join(HOME, 'data', 'plan_editorial.json')):,}")
    return plan

# ---------------------------------------------------------------- salida

def imprimir(plan):
    print("=" * 78)
    print("ESTACIÓN 2 — DECISIÓN (radar triple)")
    print("=" * 78)
    u = plan["universo"]
    print(f"Analizados: {u['posts_analizados']} posts  ·  sitemap: {u['urls_sitemap']} URLs")
    r = plan["resumen"]
    print(f"Decisión: {r['crear']} CREAR · {r['actualizar']} ACTUALIZAR · {r['redirigir']} REDIRIGIR")
    print()
    if not plan["tareas"]:
        print("Sin tareas.")
        return
    for i, t in enumerate(plan["tareas"]):
        if i >= 25:
            print(f"  … y {len(plan['tareas']) - 25} tareas más (ver data/plan_editorial.json)")
            break
        print(f"[{t['urgencia']:7s}] {t['accion']:11s} {t['slug']}")
        # Las tareas del plan de paretos vienen del Excel del equipo de SEO y no traen
        # `titulo` ni `sesiones_90d`: traen la acción pedida y el contexto. Se imprimen
        # con .get() para que un origen nuevo nunca tumbe el informe.
        if t.get("titulo"):
            print(f"          «{t['titulo']}»")
        if t.get("url_objetivo"):
            print(f"          URL del equipo: {t['url_objetivo']}")
        if t.get("sesiones_90d"):
            print(f"          tráfico 90 d: {t['sesiones_90d']:,} sesiones")
        # Se deduplican y se cortan las razones: el plan de paretos trae 200 tareas y las
        # consolidaciones repiten la misma frase. Volcar todo convierte el informe en algo
        # que nadie lee, y un informe ilegible no sirve para decidir.
        vistas, mostradas = set(), 0
        for rz in t.get("razones", []):
            clave = rz[:60]
            if clave in vistas:
                continue
            vistas.add(clave)
            print(f"          · {rz[:118]}")
            mostradas += 1
            if mostradas >= 6:
                break
        rd = t.get("redirect_301")
        if rd:
            print(f"          ↳ 301: {rd['de']}  →  {rd['a']}")
        print()

if __name__ == "__main__":
    p = decidir()
    if "--json" in sys.argv:
        print(json.dumps(p, ensure_ascii=False, indent=2))
    else:
        imprimir(p)
