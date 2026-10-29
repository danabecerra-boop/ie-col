# -*- coding: utf-8 -*-
"""
Cliente GA4 del pipeline IE COL. stdlib puro, service account compartida con GSC.

No existia: `decidir.py` ya llamaba a `ga4_paginas()`, que leia
`data/ga4_baseline_col.json`, un archivo que **nunca se generaba**. Por eso todas las
tareas salian con `sesiones_90d: 0` y GA4 no participaba de ninguna decision.

Uso:
    python3 scripts/ga4.py                # 28 dias -> data/ga4_baseline_col.json
    python3 scripts/ga4.py --dias 90
    python3 scripts/ga4.py --dry          # imprime y no escribe

Escribe {meta, paginas:[{pagina, sesiones, usuarios, engagement, eventos_clave}]} con la
ruta normalizada (`/colombia/slug/` -> `slug`), que es como la consume decidir.py.
"""
from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import urllib.error
import urllib.request

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SALIDA = os.path.join(HOME, "data", "ga4_baseline_col.json")
PROPIEDAD = os.environ.get("IE_COL_GA4_PROPERTY", "337862810")   # Blog Alegra
PREFIJO = "/colombia/"
SCOPES = ["https://www.googleapis.com/auth/analytics.readonly"]


def _token():
    """Reusa la firma JWT de gsc.py: una sola service account para todo."""
    ruta = os.path.join(HOME, "scripts", "gsc.py")
    spec = importlib.util.spec_from_file_location("gsc_mod", ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.token(SCOPES)


def consultar(token, dias=28, limite=500):
    fin = dt.date.today() - dt.timedelta(days=1)
    ini = fin - dt.timedelta(days=dias - 1)
    cuerpo = {
        "dateRanges": [{"startDate": ini.isoformat(), "endDate": fin.isoformat()}],
        "dimensions": [{"name": "pagePath"}],
        "metrics": [{"name": "sessions"}, {"name": "totalUsers"},
                    {"name": "engagementRate"}, {"name": "keyEvents"}],
        "dimensionFilter": {"filter": {"fieldName": "pagePath",
                                       "stringFilter": {"matchType": "BEGINS_WITH",
                                                        "value": PREFIJO}}},
        "orderBys": [{"metric": {"metricName": "sessions"}, "desc": True}],
        "limit": limite,
    }
    url = f"https://analyticsdata.googleapis.com/v1beta/properties/{PROPIEDAD}:runReport"
    rq = urllib.request.Request(url, data=json.dumps(cuerpo).encode(),
                                headers={"Authorization": "Bearer " + token,
                                         "Content-Type": "application/json"})
    with urllib.request.urlopen(rq, timeout=90) as r:
        return json.load(r), (ini.isoformat(), fin.isoformat())


def normalizar(ruta):
    r = (ruta or "").strip()
    if r.startswith(PREFIJO):
        r = r[len(PREFIJO):]
    return r.strip("/")


def main():
    ap = argparse.ArgumentParser(description="Baja metricas de GA4 por pagina del blog COL")
    ap.add_argument("--dias", type=int, default=28)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()

    try:
        token = _token()
    except Exception as e:
        print(f"✗ no se pudo autenticar contra Google: {type(e).__name__}: {str(e)[:150]}")
        return 1

    try:
        data, ventana = consultar(token, a.dias)
    except urllib.error.HTTPError as e:
        print(f"✗ GA4 HTTP {e.code}: {e.read()[:200].decode('utf-8', 'ignore')}")
        return 1

    paginas = []
    for row in data.get("rows", []):
        dims = [x.get("value") for x in row.get("dimensionValues", [])]
        vals = [x.get("value") for x in row.get("metricValues", [])]
        if not dims:
            continue
        paginas.append({
            "pagina": dims[0],
            "slug": normalizar(dims[0]),
            "sesiones": int(float(vals[0] or 0)),
            "usuarios": int(float(vals[1] or 0)),
            "engagement": round(float(vals[2] or 0), 4),
            "eventos_clave": round(float(vals[3] or 0), 1),
        })

    salida = {"meta": {"fuente": "ga4", "propiedad": PROPIEDAD, "prefijo": PREFIJO,
                       "ventana": f"{ventana[0]}→{ventana[1]}", "dias": a.dias,
                       "paginas": len(paginas),
                       "consultado": dt.datetime.now().isoformat(timespec="seconds")},
              "paginas": paginas}

    print(f"GA4 · {len(paginas)} paginas · {ventana[0]}→{ventana[1]}")
    for p in paginas[:10]:
        print(f"  {p['sesiones']:>6} ses · {p['usuarios']:>6} usr · "
              f"eng {p['engagement']:.2f} · {p['eventos_clave']:>5} ev · {p['slug'][:50]}")

    if a.dry:
        print("\n(dry: no se escribio nada)")
        return 0
    if not paginas:
        print("✗ GA4 devolvio cero paginas: no se sobrescribe el archivo anterior")
        return 1
    os.makedirs(os.path.dirname(SALIDA), exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    print(f"\n✓ escrito {SALIDA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
