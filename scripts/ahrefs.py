#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ahrefs → `data/keywords_col.json`: triangulación de keywords del blog IE COL.

**Qué resuelve.** GSC dice qué pasa con lo que YA rankea: impresiones, CTR, posición.
No dice el tamaño real de la demanda ni la dificultad del término. Ahrefs aporta volumen,
KD, tráfico estimado y la URL que mejor posiciona. Sin las dos fuentes no se puede
priorizar: GSC solo ordena por lo que ya se ve, y el retorno grande está justo en lo que
se ve mal (mucho volumen, CTR bajo).

**Por qué REST y no el MCP.** El MCP de Ahrefs funciona en el VPS, pero un job de cron no
puede depender de que el modelo decida llamar una herramienta: necesita un resultado
determinista y cacheadо. Acá se llama la API v3 directamente, con la llave tomada del
entorno o de `/root/.hermes/.env`, y NUNCA se imprime.

**Caché.** Cada consulta se guarda fechada en `data/cache_ahrefs/` y no se repite dentro
del TTL (7 días por defecto). Ahrefs cobra por unidad de API: sin caché, una corrida
diaria agotaría la cuota del equipo.

**Salida.** `data/keywords_col.json`:
  · `keywords[]`   → una fila por keyword con volumen, KD, posición, URL y tráfico.
  · `por_url{}`    → agregado por URL (las que el pipeline usa para triangular).
  · `meta`         → fecha de la consulta, país, target, si vino de caché.

Uso:
    python3 scripts/ahrefs.py                     # consulta (o usa caché) y escribe el JSON
    python3 scripts/ahrefs.py --refrescar         # ignora la caché
    python3 scripts/ahrefs.py --limite 500        # cuántas keywords pedir (default 200)
    python3 scripts/ahrefs.py --resumen           # solo reporta, no escribe
"""
import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://api.ahrefs.com/v3/site-explorer/organic-keywords"
TARGET = "blog.alegra.com/colombia"
PAIS = "co"
TTL_DIAS = 7
SALIDA = os.path.join(HOME, "data", "keywords_col.json")
CACHE_DIR = os.path.join(HOME, "data", "cache_ahrefs")

# Columnas reales de la API v3. `url` NO existe: la URL de destino se llama
# `best_position_url`. Pedir `url` devuelve HTTP 400 y la lista de columnas válidas.
COLUMNAS = ",".join([
    "keyword", "volume", "keyword_difficulty", "best_position", "best_position_url",
    "sum_traffic", "cpc", "is_informational", "is_commercial", "is_transactional",
    "is_navigational", "is_branded", "last_update",
])


def _llave():
    """La llave de Ahrefs, desde el entorno o del .env de Hermes. Nunca se imprime."""
    for var in ("AHREFS_API_KEY", "MCP_AHREFS_API_KEY"):
        v = os.environ.get(var)
        if v:
            return v.strip()
    for ruta in (os.path.join(os.path.expanduser("~"), ".hermes", ".env"),
                 "/root/.hermes/.env"):
        if not os.path.exists(ruta):
            continue
        try:
            for linea in open(ruta, encoding="utf-8", errors="ignore"):
                if linea.strip().startswith(("MCP_AHREFS_API_KEY=", "AHREFS_API_KEY=")):
                    return linea.split("=", 1)[1].strip().strip('"').strip("'")
        except OSError:
            continue
    return ""


def _fecha_consulta():
    """El día que se consulta. Ahrefs expone datos con ~2 días de retraso."""
    return (datetime.now(timezone.utc)).strftime("%Y-%m-%d")


def _cache_path(fecha, limite):
    os.makedirs(CACHE_DIR, exist_ok=True)
    return os.path.join(CACHE_DIR, f"organic-{PAIS}-{fecha}-{limite}.json")


def _cache_vigente(limite, refrescar=False):
    """Devuelve el JSON cacheado más reciente que siga dentro del TTL, o None."""
    if refrescar or not os.path.isdir(CACHE_DIR):
        return None
    ahora = time.time()
    candidatos = []
    for nombre in os.listdir(CACHE_DIR):
        if not nombre.startswith(f"organic-{PAIS}-") or not nombre.endswith(f"-{limite}.json"):
            continue
        ruta = os.path.join(CACHE_DIR, nombre)
        edad_dias = (ahora - os.path.getmtime(ruta)) / 86400
        if edad_dias <= TTL_DIAS:
            candidatos.append((os.path.getmtime(ruta), ruta))
    if not candidatos:
        return None
    _, ruta = max(candidatos)
    try:
        d = json.load(open(ruta, encoding="utf-8"))
        d["_cache"] = os.path.basename(ruta)
        return d
    except Exception:
        return None


def consultar(limite=200, refrescar=False, fecha=None):
    """Pide las keywords orgánicas del blog COL. Devuelve (datos, de_cache)."""
    cacheado = _cache_vigente(limite, refrescar)
    if cacheado:
        return cacheado, True

    llave = _llave()
    if not llave:
        raise RuntimeError(
            "no hay llave de Ahrefs (AHREFS_API_KEY / MCP_AHREFS_API_KEY en el entorno "
            "o en ~/.hermes/.env)")

    fecha = fecha or _fecha_consulta()
    params = urllib.parse.urlencode({
        "target": TARGET, "mode": "prefix", "country": PAIS,
        "date": fecha, "limit": str(limite), "select": COLUMNAS,
    })
    req = urllib.request.Request(
        f"{BASE}?{params}",
        headers={"Authorization": f"Bearer {llave}", "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            datos = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        cuerpo = e.read().decode("utf-8", "ignore")[:400]
        raise RuntimeError(f"Ahrefs HTTP {e.code}: {cuerpo}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Ahrefs inalcanzable: {e.reason}")

    datos["_consultado"] = datetime.now(timezone.utc).isoformat()
    datos["_fecha_datos"] = fecha
    os.makedirs(CACHE_DIR, exist_ok=True)
    with open(_cache_path(fecha, limite), "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return datos, False


def _norm_url(u):
    return str(u or "").strip().split("?")[0].split("#")[0].rstrip("/").lower()


def construir(datos, gsc=None):
    """Normaliza la respuesta y agrega por URL, cruzando con GSC si está disponible."""
    filas = datos.get("keywords") or []
    keywords, por_url = [], {}

    for f in filas:
        kw = (f.get("keyword") or "").strip()
        if not kw:
            continue
        vol = f.get("volume") or 0
        kd = f.get("keyword_difficulty")
        pos = f.get("best_position")
        url = f.get("best_position_url") or ""
        fila = {
            "keyword": kw,
            "volumen": vol,
            "dificultad": -1 if kd is None else kd,
            "posicion": pos,
            "url": url,
            "trafico": f.get("sum_traffic") or 0,
            "cpc": f.get("cpc"),
            "intencion": next((i for i, k in (
                ("informacional", "is_informational"), ("comercial", "is_commercial"),
                ("transaccional", "is_transactional"), ("navegacional", "is_navigational"))
                if f.get(k)), ""),
            "marca": bool(f.get("is_branded")),
        }
        keywords.append(fila)

        u = _norm_url(url)
        if not u:
            continue
        agg = por_url.setdefault(u, {
            "url": url, "keywords": 0, "volumen_total": 0, "trafico_total": 0,
            "mejor_posicion": None, "keyword_principal": "", "volumen_principal": 0,
            "dificultad": None, "quick_wins": 0,
        })
        agg["keywords"] += 1
        agg["volumen_total"] += vol or 0
        agg["trafico_total"] += fila["trafico"] or 0
        if fila["trafico"] and fila["trafico"] >= agg["volumen_principal"]:
            # La keyword «principal» es la que más tráfico aporta, no la de más volumen:
            # una keyword gigante en posición 40 no explica el rendimiento de la URL.
            agg["keyword_principal"] = kw
            agg["volumen_principal"] = fila["trafico"]
            agg["dificultad"] = fila["dificultad"]
            agg["mejor_posicion"] = pos
        elige_pos = agg["mejor_posicion"]
        if pos and (elige_pos is None or pos < elige_pos):
            agg["mejor_posicion"] = pos
        # Quick win: volumen real con la URL entre las posiciones 4 y 15. Ahí un refresh
        # mueve la aguja; en posición 1 no hay nada que ganar y en 60 cuesta demasiado.
        if vol and pos and 4 <= pos <= 15:
            agg["quick_wins"] += 1

    out = {
        "meta": {
            "fuente": "ahrefs",
            "target": TARGET,
            "pais": PAIS,
            "fecha_datos": datos.get("_fecha_datos"),
            "consultado": datos.get("_consultado"),
            "cache": datos.get("_cache"),
            "total_keywords": len(keywords),
            "total_urls": len(por_url),
            "ttl_dias": TTL_DIAS,
        },
        "keywords": keywords,
        "por_url": por_url,
    }

    # --- Triangulación con GSC -------------------------------------------------------
    # GSC mide lo que el blog ya consigue (impresiones, CTR, posición media); Ahrefs mide
    # el tamaño de la demanda. La oportunidad aparece cuando las dos se contradicen:
    # mucho volumen con CTR bajo = se rankea mal un término grande.
    if gsc:
        CR_ESPERADO = {1: 0.28, 2: 0.15, 3: 0.10, 4: 0.07, 5: 0.05,
                       6: 0.04, 7: 0.03, 8: 0.025, 9: 0.02, 10: 0.015}
        for u, agg in out["por_url"].items():
            g = gsc.get(u) or gsc.get(u + "/")
            if not g:
                continue
            imp, clics, pos = g.get("impresiones") or 0, g.get("clics") or 0, g.get("pos") or 0
            agg["gsc"] = {"impresiones": imp, "clics": clics,
                          "ctr": g.get("ctr"), "posicion": pos}
            # Clics recuperables si el CTR subiera al esperado para su posición actual.
            tramo = int(round(pos)) if pos else 0
            ctr_obj = CR_ESPERADO.get(min(max(tramo, 1), 10), 0.01)
            ctr_act = (g.get("ctr") or 0)
            if ctr_act > 1:              # algunas fuentes lo entregan en porcentaje
                ctr_act = ctr_act / 100.0
            recuperables = max(0, int(imp * (ctr_obj - ctr_act)))
            agg["gsc"]["clics_recuperables"] = recuperables
            # Y si además Ahrefs dice que hay volumen grande con KD bajo, el techo real
            # es mucho más alto que el CTR actual: el problema es de título y snippet.
            if agg.get("volumen_total") and agg.get("dificultad") is not None:
                if agg["dificultad"] <= 20 and agg["volumen_total"] >= 5000:
                    agg["oportunidad"] = "alta"
                elif recuperables > 100 or agg.get("quick_wins", 0) >= 3:
                    agg["oportunidad"] = "media"
                else:
                    agg["oportunidad"] = "baja"
    return out


def escribir(out):
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    tmp = SALIDA + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, SALIDA)


def cargar_gsc():
    """Métricas por URL que dejó `decidir.py`. Si no están, se cruza sin GSC."""
    ruta = os.path.join(HOME, "data", "gsc_por_url.json")
    if not os.path.exists(ruta):
        return None
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser(description="Ahrefs → keywords del blog IE COL")
    ap.add_argument("--limite", type=int, default=200)
    ap.add_argument("--refrescar", action="store_true", help="ignora la caché")
    ap.add_argument("--resumen", action="store_true", help="solo reporta, no escribe")
    ap.add_argument("--fecha", help="fecha de los datos (YYYY-MM-DD); por defecto hoy")
    a = ap.parse_args()

    try:
        datos, de_cache = consultar(a.limite, a.refrescar, a.fecha)
    except Exception as e:
        print(f"✗ {e}")
        return 1

    out = construir(datos, cargar_gsc())
    m = out["meta"]
    print(f"\n【 Ahrefs · {TARGET} · {PAIS} 】")
    print(f"  datos: {m['fecha_datos']}  ·  {'CACHÉ ' + str(m['cache']) if de_cache else 'consulta nueva'}")
    print(f"  keywords: {m['total_keywords']}  ·  URLs: {m['total_urls']}")

    # Las 8 URL con más volumen, que es donde el refresh paga.
    top = sorted(out["por_url"].values(), key=lambda x: -(x.get("volumen_total") or 0))[:8]
    print("\n  Por volumen agregado:")
    for u in top:
        print(f"    {u['volumen_total']:>7,} vol · KD {u['dificultad'] if u['dificultad'] is not None else '?'}"
              f" · pos {u['mejor_posicion'] or '?'} · {u['url'].replace('https://blog.alegra.com/colombia/', '')[:44]}")

    con_op = [u for u in out["por_url"].values() if u.get("oportunidad")]
    if con_op:
        altas = sum(1 for u in con_op if u["oportunidad"] == "alta")
        print(f"\n  oportunidad triangulada con GSC: {altas} alta · "
              f"{sum(1 for u in con_op if u['oportunidad'] == 'media')} media")

    if a.resumen:
        return 0
    escribir(out)
    print(f"\n  escrito: {os.path.relpath(SALIDA, HOME)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
