#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Estación 4 — QA de un borrador IE COL (Colombia).

Implementa el checklist de `prompts/qa.md` como código, para no depender de que
el productor se autoevalúe. Devuelve el semáforo real:
    VERDE    → todos los críticos pasan
    AMARILLO → falla algo importante (se publica draft con aviso)
    ROJO     → falla un crítico: NO se publica

Uso:
    python3 scripts/qa.py --task task_001

──────────────────────────────────────────────────────────────────────────────
LO QUE SE MIDIÓ ANTES DE REESCRIBIR ESTO (blog COL, 200 posts más recientes)
──────────────────────────────────────────────────────────────────────────────
Este archivo NO es el QA de República Dominicana: es el de Colombia. El blog
COL usa un sistema visual de clases (`ie-num`) y una paleta propia; el blog DOM
estiliza en línea con `data-ie`. Portar el QA de DOM sin mirar esto habría
bloqueado todo artículo COL correcto (y viceversa: habría marcado «DIAN» como
error de otro país).

Los tres errores que se evitan al no heredar el port literal:

1. **La voz no es tuteo exclusivo.** En 60 entradas recientes hay 38 de tuteo
   claro, 21 de usted y 1 mixta. La LÍNEA IE COL (los artículos `ie-num` de
   2026) tutea, pero el archivo histórico usa usted. Bloquear «usted» como
   crítico haría ROJO un artículo correcto. Se bloquea solo el voseo y se deja
   el tuteo como señal importante (la línea IE COL tutea).

2. **El sistema visual es de clases, no de estilos en línea.** Los componentes
   son `.box .head .tag .body .grid-* .card .big .alert .warning .danger
   .temporary .table-wrap .flow .decision .check .cta .related` dentro de un
   raíz `<div class="ie-num">`. Se detectan por clase, no por `data-ie`.

3. **La extensión está calibrada al estándar COL**: mediana 2.294 palabras
   (p25 1.867 · p75 2.883), mediana 10 H2, mediana 27.634 caracteres de HTML.
"""
import json, os, re, sys, argparse, html, unicodedata

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ------------------------------------------------------------ utilidades

def texto_plano(h):
    h = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<!--.*?-->\n?", " ", h, flags=re.S)
    h = re.sub(r"<[^>]+>", " ", h)
    return " ".join(html.unescape(h).split())


def sin_acentos(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s or "") if not unicodedata.combining(c))


# ------------------------------------------------------------ datos del sitio

def cargar_productos():
    """Landings de producto que Alegra tiene REALMENTE en Colombia (medidas con HTTP).

    Solo valen las de `valida:true` y `redirects:0`. Si falta el JSON se devuelve
    un set vacío: mejor no validar enlaces que bloquear contra una lista inventada.
    """
    ruta = os.path.join(HOME, "data", "productos_col.json")
    try:
        d = json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return set(), set()
    slugs, urls = set(), set()
    for x in d.get("landings_verificadas", []):
        if not x.get("valida") or x.get("redirects") not in (0, None):
            continue
        s = (x.get("slug") or "").strip("/")
        if s and s != "home":
            slugs.add(s)
        if x.get("url"):
            urls.add(x["url"].rstrip("/"))
    return slugs, urls


def cargar_dominios_oficiales():
    """Dominios que el artículo puede citar como fuente oficial de Colombia."""
    return {
        "dian.gov.co", "normograma.dian.gov.co", "muisca.dian.gov.co",
        "mintrabajo.gov.co", "minsalud.gov.co", "minhacienda.gov.co",
        "ugpp.gov.co", "presidencia.gov.co", "funcionpublica.gov.co",
        "dapre.presidencia.gov.co", "camara.gov.co", "senado.gov.co",
        "secretariasenado.gov.co", "suin-juriscol.gov.co", "dane.gov.co",
        "supersociedades.gov.co", "rues.org.co", "confecamaras.org.co",
        "banrep.gov.co", "mincit.gov.co",
    }


# ------------------------------------------------------------ patrones

# Voseo: el blog COL es colombiano; el voseo no existe en la línea editorial.
VOSEO = re.compile(r"\b(?:vos|tenés|podés|querés|sabés|hacés|decís|venís|"
                   r"contame|fijate|andá|mirá|añadí|poné|decime)\b", re.I)
TUTEO = re.compile(r"\b(?:tú|tu|tus|ti|tienes|puedes|quieres|debes|sabes|haces|necesitas|"
                   r"pagas|usas|empiezas|decides|controlas|evitas|tienes)\b", re.I)
USTED = re.compile(r"\b(?:usted|ustedes|descargue|ingrese|revise|consulte|presente|verifique|"
                   r"seleccione|complete|haga|considere|recuerde|tenga)\b", re.I)

# Términos de OTROS países. La lista de Colombia es la única permitida.
# OJO: «AFP» NO va en esta lista — en Colombia también se dice AFP (Porvenir,
# Protección, Colfondos). Marcarlo habría dado ROJO a artículos correctos.
OTRO_PAIS = re.compile(
    r"\b(?:SAT|DGII|SUNAT|AEAT|AFIP|IGV|CFDI|TRIBU-?CR|CCSS|MTSS|FODESAF|IMAS|IVM|"
    r"FCL|OPC|ATV|OVI|ITBIS|e-?CF|NCF|SFS|IDOPPRIL|INFOTEP|SDSS|CNS|"
    r"Hacienda\s+costarricense|ISSSTE|IMSS)\b", re.I)

# Moneda extranjera: el blog COL escribe pesos colombianos ($ / COP).
MONEDA_EXTRANJERA = re.compile(r"₡|\bCRC\b|\bcolones\b|RD\$|US\$|USD\b|\bquetzales\b|\bsoles\b|MXN", re.I)

# Formularios de OTROS países. En Colombia NO existen el D-101, IR-1, IT-1, etc.
FORMULARIOS_EXTRANJEROS = re.compile(r"\b(?:D-10[1-9]|D-15[0-9]|IR-1\b|IR-2\b|IR-17\b|IT-1\b|IT-2\b|"
                                     r"Formulario\s+(?:101|270))\b", re.I)

RE_UTM = re.compile(r"utm_campaign=(col-ie-[a-z0-9_-]+)", re.I)
# Campañas de OTROS países del grupo: si aparecen, el enlace se copió mal.
UTM_OTRO_PAIS = re.compile(r"utm_campaign=(dom_|cri_|mex_|ven_|col-ac-|col-af-)", re.I)
RE_WWW = re.compile(r"https://www\.alegra\.com/colombia/")

# ---------- componentes COL, por clase del sistema visual ie-num ----------
# El blog COL usa CLASES dentro de un raíz `<div class="ie-num">`. Cada
# componente es una clase concreta, no un `data-ie` ni un color suelto.
COMPONENTES = {
    "raiz_ie":         [r'class="ie-num"'],
    "dato_clave":      [r'class="[^"]*box[^"]*"', r'class="[^"]*big[^"]*"'],
    "alerta":          [r'class="[^"]*(alert|warning|danger|temporary)[^"]*"'],
    "tabla":           [r"<!--\s*wp:table", r'class="[^"]*table-wrap[^"]*"'],
    "pasos":           [r'class="[^"]*(flow|flow-card|num)[^"]*"'],
    "decision":        [r'class="[^"]*(decision|decision-item)[^"]*"'],
    "checklist":       [r'class="[^"]*check[^"]*"'],
    "cta":             [r'class="[^"]*cta[^"]*"'],
    "related":         [r'class="[^"]*related[^"]*"'],
    "faq":             [r"<!--\s*wp:rank-math/faq-block"],
}


def componentes_presentes(h):
    return {n: any(re.search(p, h, re.I) for p in pats) for n, pats in COMPONENTES.items()}


# ------------------------------------------------------------ keyword principal

HUECOS = 0   # 0 = coincidencia exacta, sin palabras intermedias


def patron_kw(kw, huecos=HUECOS):
    palabras = re.findall(r"[a-z0-9]+", sin_acentos((kw or "").lower()))
    if not palabras:
        return None
    sep = r"[\s\W]+(?:\w+[\s\W]+){0,%d}" % huecos
    return re.compile(sep.join(re.escape(w) for w in palabras), re.I)


def ubicaciones_kw(kw, draft, h, txt):
    pat = patron_kw(kw)
    if not pat:
        return {}
    h1 = sin_acentos(re.sub(r"<[^>]+>", " ", (draft.get("h1") or "")))
    h2s = [sin_acentos(re.sub(r"<[^>]+>", " ", x))
           for x in re.findall(r"<h2[^>]*>(.*?)</h2>", h, re.S)]
    primeros = sin_acentos(" ".join(txt.split()[:110]))
    slug_txt = sin_acentos((draft.get("slug") or "").replace("-", " "))
    return {
        "H1 (título visible)": bool(pat.search(h1)),
        "primeros párrafos":   bool(pat.search(primeros)),
        "H2 (al menos uno)":   sum(1 for x in h2s if pat.search(x)),
        "meta título":         bool(pat.search(sin_acentos(draft.get("meta_title") or ""))),
        "meta descripción":    bool(pat.search(sin_acentos(draft.get("meta_description") or ""))),
        "slug":                bool(pat.search(slug_txt)),
    }


# ------------------------------------------------------------ revisión

def revisar(draft, ruta_qa=None):
    h = draft.get("html", "") or ""
    txt = texto_plano(h)
    bajo = txt.lower()
    palabras = len(txt.split())

    criticos, importantes = [], []
    n_crit = n_imp = 0

    def C(ok, msg):
        nonlocal n_crit
        n_crit += 1
        if not ok:
            criticos.append(msg)
        return ok

    def I(ok, msg):
        nonlocal n_imp
        n_imp += 1
        if not ok:
            importantes.append(msg)
        return ok

    comp = componentes_presentes(h)

    # ================= CRÍTICOS =================

    # --- voz: no voseo (Colombia no vosea)
    voz_v = VOSEO.findall(txt)
    C(not voz_v, f"voseo detectado: {sorted(set(x.lower() for x in voz_v))[:6]}")

    # --- nada de otro país
    op = OTRO_PAIS.findall(txt)
    C(not op, f"referencia a otro país: {sorted(set(op))}")
    col = MONEDA_EXTRANJERA.findall(txt)
    C(not col, f"moneda extranjera: {sorted(set(col))} (el blog escribe $ colombiano)")
    frm = FORMULARIOS_EXTRANJEROS.findall(txt)
    C(not frm, f"formulario de otro país: {sorted(set(frm))} (en Colombia no existe)")

    # --- UTMs. Medido: la línea IE COL usa utm_campaign=col-ie-<slug>-tmd_blog.
    # Una campaña con prefijo de OTRO país (dom_, cri_, mex_, ven_) o de otra
    # línea (col-ac-, col-af-) significa que el enlace se copió mal.
    utm_mal = UTM_OTRO_PAIS.findall(h)
    C(not utm_mal, f"utm_campaign de otro país u otra línea: {sorted(set(utm_mal))}")
    camp = RE_UTM.findall(h)
    C(bool(camp), "ningún enlace de producto lleva utm_campaign=col-ie-… (la línea IE COL lo usa siempre)")
    if camp:
        C(bool(RE_WWW.search(h)), "hay UTMs pero la URL de producto no lleva 'www.alegra.com'")

    # --- guardián de enlaces: ningún CTA puede apuntar a una landing inexistente.
    # En Colombia no existen /erp/, /crm/, /software-contable/, etc. (soft 404).
    PRODUCTOS_COL, URLS_PRODUCTO = cargar_productos()
    if PRODUCTOS_COL:
        landings = set(re.findall(r"www\.alegra\.com/colombia/([a-z0-9-]+)/", h))
        malos = sorted(landings - PRODUCTOS_COL)
        C(not malos, f"enlaces a landings no verificadas en Colombia: {malos} "
                     f"(válidas: {sorted(PRODUCTOS_COL)})")

    # --- keyword exacta en los lugares estratégicos
    kw = draft.get("keyword_principal") or draft.get("focus_keyword") or ""
    ubi = ubicaciones_kw(kw, draft, h, txt)
    exceptuadas = {e.get("donde") for e in (draft.get("excepciones_aprobadas") or [])}
    for lugar, ok in ubi.items():
        if lugar.startswith("H2"):
            C(ok >= 1, f"la keyword «{kw}» no aparece en ningún H2 ({ok} H2 la contienen)")
        elif lugar == "slug":
            # La keyword puede omitir conectores en el slug.
            vacias = {"como", "para", "este", "esta", "sobre", "entre", "desde",
                      "cuando", "cuanto", "donde", "cual", "cuales", "pago", "hacer"}
            claves = [w for w in re.findall(r"[a-z0-9]+", sin_acentos(kw.lower()))
                      if len(w) > 4 and w not in vacias]
            slug_norm = sin_acentos((draft.get("slug") or "").lower())
            C(all(w in slug_norm for w in claves),
              f"la keyword «{kw}» no está en {lugar}")
        elif lugar in exceptuadas:
            continue
        else:
            C(bool(ok), f"la keyword «{kw}» no está en {lugar}")

    pat = patron_kw(kw)
    densidad = (len(pat.findall(sin_acentos(txt))) / max(palabras, 1) * 100) if pat else 0
    n_pal_kw = len(re.findall(r"[a-z0-9]+", sin_acentos(kw.lower()))) if kw else 0
    techo_dens = {0: 2.5, 1: 2.5, 2: 2.0, 3: 1.5}.get(n_pal_kw, 1.2)
    piso_dens = {0: 0.0, 1: 0.5, 2: 0.35, 3: 0.25}.get(n_pal_kw, 0.15)
    C(densidad <= techo_dens,
      f"densidad de keyword {densidad:.2f} % — por encima de {techo_dens} % es "
      f"señal de mala calidad (keyword de {n_pal_kw} palabras)")
    I(densidad >= piso_dens,
      f"densidad de keyword {densidad:.2f} % — por debajo de {piso_dens} % la keyword "
      f"queda diluida (keyword de {n_pal_kw} palabras)")

    # --- base normativa exigida SOLO si el artículo toca el tema.
    # La cifra exacta la persigue hechos.py contra data/regulatory-facts.md; acá se
    # exige que el artículo nombre su base legal, que es la señal de que no inventó.
    if re.search(r"\bIVA\b|impuesto\s+(?:al|sobre las)\s+ventas", txt, re.I):
        C(bool(re.search(r"DIAN|Estatuto\s+Tributario|art[íi]culo\s*468", txt, re.I)),
          "habla de IVA sin mencionar su base normativa (DIAN / Estatuto Tributario art. 468)")
    if re.search(r"impuesto\s+de\s+renta|declaraci[óo]n\s+de\s+renta|\brenta\b", txt, re.I):
        C(bool(re.search(r"DIAN|Estatuto\s+Tributario", txt, re.I)),
          "habla de renta sin mencionar la DIAN ni el Estatuto Tributario")
    if re.search(r"seguridad\s+social|aporte\s+patronal|carga\s+patronal|salud\s+y\s+pensi[óo]n|\bPILA\b|UGPP", txt, re.I):
        C(bool(re.search(r"Ley\s*100\s+de\s+1993", txt, re.I)),
          "trata seguridad social o aportes sin citar la Ley 100 de 1993")
    if re.search(r"facturaci[óo]n\s+electr[óo]nica", txt, re.I):
        C(bool(re.search(r"DIAN|Resoluci[óo]n", txt, re.I)),
          "trata facturación electrónica sin citar la DIAN ni una resolución")

    # --- la reforma tributaria 2026 es PROYECTO, no ley: presentarla como vigente es falso
    if re.search(r"reforma\s+tributaria", txt, re.I):
        es_proyecto = bool(re.search(r"proyecto|propone|de\s+aprobarse|en\s+tr[áa]mite|radicad", txt, re.I))
        C(es_proyecto,
          "menciona la reforma tributaria 2026 sin aclarar que es un PROYECTO de ley, "
          "no una ley vigente (P.L. 004 de 2026)")

    # --- el salario mínimo 2026 es TRANSITORIO (Decreto 159/2026, disputa judicial)
    if re.search(r"salario\s+m[íi]nimo", txt, re.I):
        C(bool(re.search(r"transitor|Decreto\s*159|Consejo\s+de\s+Estado|suspendi", txt, re.I)),
          "habla de salario mínimo sin aclarar que el de 2026 es transitorio "
          "(Decreto 159 de 2026, con el Decreto 1469 suspendido por el Consejo de Estado)")

    # --- fuentes oficiales de Colombia presentes y del dominio correcto
    DOM_OK = cargar_dominios_oficiales()
    urls = re.findall(r"https?://([a-z0-9.\-]+)", h.lower())
    oficiales = {u for u in urls if any(u == d or u.endswith("." + d) for d in DOM_OK)}
    C(bool(oficiales), "no cita ninguna fuente oficial colombiana (dian.gov.co, mintrabajo.gov.co…)")
    citadas_mal = {u for u in urls
                   if u.endswith(".do") or u.endswith(".cr") or "gob.do" in u or "go.cr" in u}
    C(not citadas_mal, f"cita fuentes de otro país: {sorted(citadas_mal)}")

    # --- fuentes: obligatorias cuando el artículo afirma algo normativo.
    hace_afirmacion_normativa = bool(re.search(
        r"Ley\s*\d|Decreto\s*\d|Resoluci[óo]n|\bDIAN\b|\bUGPP\b|Estatuto\s+Tributario|"
        r"\d{1,2}\s*%\s*(?:de\s+)?(?:IVA|renta|retenci[óo]n|salud|pensi[óo]n)|art[íi]culo\s*\d+",
        txt, re.I))
    pos_fuentes = bajo.find("fuentes oficiale")
    if hace_afirmacion_normativa:
        C(pos_fuentes > 0,
          "hace afirmaciones normativas (leyes, tasas, plazos) sin un bloque de "
          "«Fuentes oficiales»: un dato sin fuente verificable no se publica")
    if pos_fuentes > 0:
        for etq, marcador in (("el CTA de Alegra", 'class="[^"]*cta'),
                              ("los enlaces relacionados", "también puede interesarte")):
            pos = bajo.find(marcador)
            C(pos == -1 or pos < pos_fuentes,
              f"{etq} aparece DESPUÉS de «Fuentes oficiales» — las fuentes son el último bloque")

    # --- el wrapper de IE Costa Rica o RD no puede aparecer en un artículo COL
    C("ie-cri-" not in h and "ie-dom-" not in h,
      "usa un wrapper de otro país (ie-cri-* / ie-dom-*) en un artículo de Colombia")

    # --- año en el slug (perenne). Excepción: salario mínimo.
    # Excepción adicional: una tarea que ACTUALIZA un post vivo conserva su slug (que ya
    # rankea); migrarlo a perenne es un 301 que decide Dana, no el productor. Bloquearlo
    # aquí impediría el refresh sin resolver el año del slug.
    slug = draft.get("slug") or ""
    accion = str(draft.get("accion") or "").strip().lower()
    es_actualizar = accion in ("actualizar", "actualiza", "actualizar_seo", "optimizar",
                               "reescribir", "revisar", "refresh", "consolidar")
    if (re.search(r"20\d{2}", slug) and not re.match(r"salario-minimo", slug)
            and not es_actualizar):
        C(False, f"slug con año ({slug}): queda obsoleto el 1 de enero y pierde autoridad")

    # --- SEO: lo que viaja a Rank Math tiene que venir completo en el draft.
    # Antes no se revisaba NADA de SEO y por eso el borrador del 22-10-2026 salió
    # con seo_score 0, sin focus keyword, sin robots y sin snippet FAQ: el pipeline
    # solo escribía título y descripción. Un artículo sin focus keyword no tiene
    # contra qué medir la densidad y Rank Math lo puntúa en 0.
    meta_title = (draft.get("meta_title") or "").strip()
    meta_desc = (draft.get("meta_description") or "").strip()
    kw = (draft.get("keyword_principal") or draft.get("focus_keyword") or "").strip()
    C(bool(kw), "sin focus keyword: Rank Math no puede puntuar el artículo y "
                "queda en 0 (el pipeline la escribe con rank_math_focus_keyword)")
    C(bool(meta_title), "sin meta_title: Google inventa el título en el resultado")
    if meta_title:
        C(30 <= len(meta_title) <= 65,
          f"meta_title de {len(meta_title)} caracteres (Google corta alrededor de 60)")
    C(bool(meta_desc), "sin meta_description")
    if meta_desc:
        C(110 <= len(meta_desc) <= 165,
          f"meta_description de {len(meta_desc)} caracteres (Google corta alrededor de 155)")
    if kw:
        C(sin_acentos(kw.lower()) in sin_acentos((meta_title or "").lower()),
          f"la focus keyword «{kw}» no aparece en el meta_title")
        C(sin_acentos(kw.lower()) in sin_acentos((meta_desc or "").lower()),
          f"la focus keyword «{kw}» no aparece en la meta_description")
        # El slug no tiene que ser la keyword literal: los artículos del blog
        # quitan conectores («cómo calcular el pago de» → «calcular-el-pago-de»).
        # Se exige que estén las palabras con carga semántica (>4 letras), no
        # los artículos ni las preposiciones.
        vacias = {"como", "para", "este", "esta", "sobre", "entre", "desde",
                  "cuando", "cuanto", "donde", "cual", "cuales", "pago", "hacer"}
        claves = [w for w in re.sub(r"[^a-z0-9 ]", " ", kw.lower()).split()
                  if len(w) > 4 and w not in vacias]
        slug_norm = re.sub(r"[^a-z0-9]+", "-", slug.lower())
        faltan = [w for w in claves if w not in slug_norm]
        C(not faltan,
          f"la focus keyword «{kw}» no está en el slug ({slug}): faltan {faltan}")

    # ================= IMPORTANTES =================

    # --- voz: la línea IE COL tutea. No se bloquea «usted» (el archivo histórico
    # lo usa), pero un artículo sin tuteo y lleno de usted está fuera de la línea.
    n_usted = len(USTED.findall(txt))
    voz_t = TUTEO.findall(txt)
    I(len(voz_t) >= 5,
      f"solo {len(voz_t)} marcas de tuteo — la línea IE COL tutea")
    I(n_usted <= len(voz_t) + 3,
      f"{n_usted} marcas de tratamiento formal frente a {len(voz_t)} de tuteo: "
      f"la línea IE COL tutea; el usted se reserva para el archivo histórico")

    # --- estructura: los H2 se cuentan sobre <h2>, no sobre el comentario de bloque
    h2s = re.findall(r"<h2[^>]*>(.*?)</h2>", h, re.S)
    n_h2 = len(h2s)
    n_h3 = len(re.findall(r"<h3[^>]*>", h))
    n_html = len(re.findall(r"<!--\s*wp:html", h))

    I(5 <= n_h2 <= 13, f"{n_h2} H2 — el estándar medido del blog COL es 5-13 (mediana 10)")
    I(n_h3 <= 16, f"{n_h3} H3 — el máximo medido en el blog es 21, pero 16 ya es mucho")
    I(n_html >= 1, f"no hay bloques wp:html (el sistema visual ie-num vive ahí)")

    # --- componentes visuales ie-num, calibrados a lo que el blog COL usa.
    I(comp["raiz_ie"], "falta el raíz <div class=\"ie-num\"> que identifica el sistema visual")
    I(comp["dato_clave"], "falta el bloque de dato clave (.box + .big) con la cifra que "
                          "resuelve la duda al inicio")
    I(comp["tabla"], "no hay ninguna tabla (el blog COL usa tablas en 158/200 posts)")
    I(comp["cta"], "falta el bloque CTA de producto (.cta)")
    I(comp["alerta"], "no hay bloque de alerta o aviso (.alert/.warning/.danger/.temporary): "
                      "úsalo para el dato que el lector puede pasar por alto")
    I(comp["related"] or "también puede interesarte" in bajo,
      "no hay bloque de enlaces relacionados al cierre (.related)")

    # --- FAQ y schema
    nf = len(draft.get("faqs") or [])
    I(5 <= nf <= 8, f"{nf} FAQs en el JSON (deben ser 5-8)")
    I(bool(draft.get("faq_schema_jsonld") or draft.get("schema_faqpage")), "falta el schema FAQPage")
    I(comp["faq"] or bool(draft.get("faq_en_html")),
      "el FAQ no está en el bloque nativo de Rank Math (wp:rank-math/faq-block)")

    # --- CSS: el sistema ie-num lleva UNA hoja <style> acotada a .ie-num dentro
    # del primer wp:html. Más de una hoja es señal de HTML cosido a mano.
    n_css = len(re.findall(r"<style", h))
    I(n_css <= 1, f"declara <style> {n_css} veces (el sistema ie-num lleva una sola hoja acotada)")

    # --- metadatos
    mt, md = draft.get("meta_title") or "", draft.get("meta_description") or ""
    I(20 <= len(mt) <= 65, f"meta título de {len(mt)} caracteres (20-65)")
    I(70 <= len(md) <= 165, f"meta descripción de {len(md)} caracteres (70-165)")

    # --- extensión: el estándar MEDIDO de Colombia
    # Mediana 2.294 · p25 1.867 · p75 2.883 (200 posts).
    I(1800 <= palabras <= 3000,
      f"{palabras} palabras — el estándar medido del blog COL es 1.800-3.000 (mediana 2.294)")

    # --- un refresh no puede ser más corto que el artículo vivo que reemplaza.
    # Un refresh que ENTREGA MENOS que el articulo vivo es un downgrade, no una mejora:
    # se pierde contenido que ya posiciona. Antes era un aviso amarillo y el 27-10-2026
    # paso un borrador de 3.058 palabras sobre un vivo de 3.370 (col-pareto-035). Es
    # CRITICO: el pipeline no escribe una actualizacion mas pobre que el original.
    orig = draft.get("palabras_original")
    if isinstance(orig, int) and not isinstance(orig, bool) and orig > 0:
        C(palabras >= orig,
          f"{palabras} palabras contra {orig} del articulo vivo: un refresh no puede "
          f"recortar contenido que ya posiciona")

    semaforo = "ROJO" if criticos else ("AMARILLO" if importantes else "VERDE")
    return {
        "tarea_id": draft.get("tarea_id"),
        "semaforo_declarado_por_el_productor": draft.get("semaforo"),
        "semaforo": semaforo,
        "coincide_con_el_productor": (draft.get("semaforo") or "").upper() == semaforo,
        "palabras": palabras,
        "keyword_principal": kw,
        "ubicaciones_keyword": ubi,
        "excepciones_aprobadas": draft.get("excepciones_aprobadas") or [],
        "densidad_keyword": round(densidad, 2),
        "bloques": {"html": n_html, "h2": n_h2, "h3": n_h3},
        "componentes": comp,
        "criticos": {"ok": n_crit - len(criticos), "total": n_crit},
        "importantes": {"ok": n_imp - len(importantes), "total": n_imp},
        "fallos_criticos": criticos,
        "fallos_importantes": importantes,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="task_001")
    ap.add_argument("--guardar", action="store_true")
    a = ap.parse_args()
    p = os.path.join(HOME, "data", "drafts", f"{a.task}.json")
    if not os.path.exists(p):
        print(f"✗ no existe el borrador {p}")
        return 1
    d = json.load(open(p, encoding="utf-8"))
    r = revisar(d)
    if a.guardar:
        json.dump(r, open(p.replace(".json", "_qa.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
    ico = {"VERDE": "🟢", "AMARILLO": "🟡", "ROJO": "🔴"}[r["semaforo"]]
    print(f"{ico} SEMÁFORO REAL: {r['semaforo']}   "
          f"(el productor declaró {r['semaforo_declarado_por_el_productor']})")
    print(f"   {r['palabras']} palabras · bloques {r['bloques']} · "
          f"críticos {r['criticos']['ok']}/{r['criticos']['total']} · "
          f"importantes {r['importantes']['ok']}/{r['importantes']['total']}")
    if r.get("ubicaciones_keyword"):
        print(f"\n  🔑 Keyword principal: «{r['keyword_principal']}» · "
              f"densidad {r['densidad_keyword']} %")
        for lugar, ok in r["ubicaciones_keyword"].items():
            if lugar.startswith("H2"):
                print(f"     {'✓' if ok >= 1 else '✗'} H2: {ok} la contienen")
            else:
                print(f"     {'✓' if ok else '✗'} {lugar}")
    faltan = [k for k, v in r.get("componentes", {}).items() if not v]
    if faltan:
        print(f"\n  ⬜ componentes no detectados: {faltan}")
    if r["fallos_criticos"]:
        print("\n  🔴 CRÍTICOS:")
        for f in r["fallos_criticos"]:
            print(f"     · {f}")
    if r["fallos_importantes"]:
        print("\n  🟡 IMPORTANTES:")
        for f in r["fallos_importantes"]:
            print(f"     · {f}")
    if r["semaforo"] == "VERDE":
        print("\n  Todo limpio: el borrador puede ir a WordPress como draft.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
