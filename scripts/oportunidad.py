# -*- coding: utf-8 -*-
"""
QUE ACTUALIZAR EN IE COL, decidido por performance real. Reemplaza el plan de paretos.

El plan de paretos era una lista de Excel del equipo de SEO: decia QUE tocar y mandaba sobre
todo lo demas. El problema no era la intencion sino el criterio: la prioridad venia de una
hoja, no de lo que el blog consigue en Google. Una URL con 18.000 impresiones y 0,5 % de CTR
quedaba detras de otra marcada "critica" a mano.

Este script ordena por lo unico que se puede medir:

    clics_recuperables = impresiones x (CTR esperado de su posicion - CTR real)

y despues corrige ese numero por tres cosas mas:

  · VALOR DE NEGOCIO (GA4): una pagina con 5.600 sesiones vale mas que una con 40, aunque
    las dos tengan las mismas impresiones. Multiplica por sesiones y por eventos clave.
  · OBSOLESCENCIA: año vencido en el titulo o slug, y meses sin tocarse. Una guia de 2025
    que dice 2025 pierde clics aunque su posicion aguante.
  · DEMANDA AHREFS: quick wins, keywords y caidas. Detecta paginas que rankean con una
    keyword menor cuando la grande esta a tiro.

El CTR esperado NO es el 8 % fijo que usaba `decidir.py`: ese numero es una suposicion
inventada. Se calcula del propio GSC del blog, ponderado por impresiones y por tramo de
posicion (1-3, 4-10, 11+). Es un liston entre paginas del mismo sitio, no una meta de salud:
si el blog entero esta bajo, el liston esta bajo tambien, y eso se dice en el reporte.

Uso:
    python3 scripts/oportunidad.py                # muestra el ranking
    python3 scripts/oportunidad.py --escribir     # ademas escribe data/oportunidades.json
    python3 scripts/oportunidad.py --top 25 --min-clics 50
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(HOME, "data", "corpus_iecol.json")
GSC = os.path.join(HOME, "data", "gsc_por_url.json")
GA4 = os.path.join(HOME, "data", "ga4_baseline_col.json")
AHREFS = os.path.join(HOME, "data", "keywords_col.json")
SALIDA = os.path.join(HOME, "data", "oportunidades.json")
ANIO = dt.date.today().year
MES = dt.date.today().month


def _modulo(nombre, archivo):
    import importlib.util
    spec = importlib.util.spec_from_file_location(nombre, os.path.join(HOME, "scripts", archivo))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def tendencias():
    """Delta de clics por URL: 28 días contra los 28 anteriores (GSC). {} si falla."""
    try:
        g = _modulo("gsc_mod", "gsc.py")
        ca, _, _ = g.consultar(["page"], dias=28, limite=1000)
        cb, _, _ = g.consultar(["page"], dias=28, desplazamiento=1, limite=1000)
        ahora, _ = g.agrupar_por_pagina(ca)
        antes, _ = g.agrupar_por_pagina(cb)
    except Exception as e:
        print(f"  ⚠ tendencia no disponible: {type(e).__name__}")
        return {}
    out = {}
    for url in set(ahora) | set(antes):
        a, b = ahora.get(url, {}), antes.get(url, {})
        c1, c0 = a.get("clics", 0), b.get("clics", 0)
        if max(c1, c0) < 3:
            continue
        out[url] = {"clics_ahora": c1, "clics_antes": c0, "delta": c1 - c0}
    return out


def leer(ruta, default=None):
    try:
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}


def slug_de(url):
    return (url or "").rstrip("/").split("/")[-1]


def tramo(pos):
    try:
        p = float(pos)
    except Exception:
        return "11+"
    if p <= 3:
        return "1-3"
    if p <= 10:
        return "4-10"
    return "11+"


def ctr_frac(v):
    """CTR como fraccion.

    GSC lo entrega en porcentaje y el resto del script razona en fraccion; mezclar las dos
    escalas produce cifras que parecen razonables y estan mal por un factor de 100.
    """
    try:
        return float(v or 0) / 100.0
    except Exception:
        return 0.0


def ctr_esperado_por_tramo(gsc):
    """CTR objetivo por tramo de posicion: la MEDIANA de las paginas de ese tramo.

    Por que mediana y no promedio: el promedio ponderado por impresiones lo mueven dos o
    tres URLs de marca con CTR altisimo, y usarlo como meta para el resto promete miles de
    clics que no existen. La mediana es lo que una pagina normal de ese puesto ya consigue
    en este mismo blog: un liston alcanzable, medido, no una curva de manual.
    """
    grupos = {}
    for v in gsc.values():
        if (v.get("impresiones") or 0) < 300:
            continue
        grupos.setdefault(tramo(v.get("pos")), []).append(ctr_frac(v.get("ctr")))
    salida = {}
    for t, vals in grupos.items():
        vals = sorted(vals)
        if not vals:
            continue
        n = len(vals)
        salida[t] = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    return salida


def anio_vencido(texto):
    """Año viejo en titulo o slug. Solo cuenta si es un año reconocible y menor al actual."""
    if not texto:
        return None
    anios = [int(a) for a in re.findall(r"\b(20[0-9]{2})\b", str(texto))]
    viejos = [a for a in anios if 2015 <= a < ANIO]
    return max(viejos) if viejos else None


def dias_desde(fecha):
    if not fecha:
        return None
    try:
        f = dt.date.fromisoformat(str(fecha)[:10])
    except Exception:
        return None
    return (dt.date.today() - f).days


def evaluar(min_clics=40.0):
    corpus = leer(CORPUS, [])
    gsc = leer(GSC, {})
    ga4 = leer(GA4, {})
    ahrefs = leer(AHREFS, {})

    if not gsc:
        return {"error": ("sin data/gsc_por_url.json: no hay performance que medir.\n"
                          "  Generalo con:  python3 scripts/gsc.py --paginas --dias 28")}
    if not corpus:
        return {"error": ("sin data/corpus_iecol.json: no se puede cruzar con los posts.\n"
                          "  Generalo con:  python3 scripts/corpus.py")}

    # corpus: slug -> {id, titulo, fecha}
    por_slug = {}
    for p in (corpus if isinstance(corpus, list) else corpus.get("posts", [])):
        s = (p.get("slug") or "").strip()
        if s:
            por_slug[s] = p

    # GA4 y Ahrefs normalizados por slug
    ga4_slug = {}
    for p in ga4.get("paginas", []):
        s = (p.get("slug") or "").strip()
        if s:
            ga4_slug[s] = p
    ahrefs_slug = {}
    for url, v in (ahrefs.get("por_url") or {}).items():
        ahrefs_slug[slug_de(url)] = v

    esperado = ctr_esperado_por_tramo(gsc)
    try:
        temp = _modulo("temporada_mod", "temporada.py")
        temas_mes = temp.temas_del_mes()
    except Exception as e:
        print(f"  ⚠ temporada no disponible: {type(e).__name__}")
        temp, temas_mes = None, []
    tend = tendencias()
    if tend:
        bajando = sum(1 for v in tend.values() if v["delta"] < 0)
        print(f"  tendencia: {len(tend)} URLs con dato · {bajando} venían cayendo")
    filas = []
    for url, g in gsc.items():
        s = slug_de(url)
        if not s or s == "colombia":
            continue
        post = por_slug.get(s)
        impr = g.get("impresiones", 0) or 0
        clics = g.get("clics", 0) or 0
        ctr = ctr_frac(g.get("ctr"))
        pos = g.get("pos", 99) or 99
        if impr < 300:
            continue        # menos de 300 impresiones al mes: no hay nada que recuperar

        ctr_obj = esperado.get(tramo(pos), 0.0)
        recuperables = max(0.0, impr * ctr_obj - clics)
        if recuperables < min_clics:
            continue

        # --- valor de negocio (GA4) ---
        a = ga4_slug.get(s, {})
        sesiones = a.get("sesiones", 0) or 0
        eventos = a.get("eventos_clave", 0) or 0
        engagement = a.get("engagement", 0) or 0
        # 1.0 sin datos; hasta 2.5x para una pagina con trafico y conversion reales
        valor = 1.0 + min(1.2, sesiones / 900.0) + min(0.3, eventos / 60.0) + min(0.2, engagement)

        # --- obsolescencia ---
        titulo = (post or {}).get("titulo") or ""
        av = anio_vencido(titulo) or anio_vencido(s)
        d = dias_desde((post or {}).get("fecha"))
        factor_edad = 1.0
        notas = []
        if av:
            factor_edad += 0.25 if av <= ANIO - 2 else 0.15
            notas.append(f"año {av} en el título/slug")
        if d is not None:
            if d >= 300:
                factor_edad += 0.2
                notas.append(f"{d} días sin actualizar")
            elif d >= 150:
                factor_edad += 0.1
                notas.append(f"{d} días sin actualizar")

        # --- demanda Ahrefs ---
        h = ahrefs_slug.get(s, {})
        quick = h.get("quick_wins") or 0
        vol = h.get("volumen_total") or 0
        kws = h.get("keywords") or 0
        if quick >= 5:
            factor_edad += 0.05
        if vol and vol >= 5000:
            factor_edad += 0.05

        # --- temporada: ¿es un tema que se busca ESTE mes? ---
        factor_temp = 1.0
        temas_cubiertos = []
        if temp:
            for tm in temas_mes:
                if temp.coincide(titulo, s, tm):
                    temas_cubiertos.append(tm["tema"])
            if temas_cubiertos:
                factor_temp = 1.25
                notas.append("tema de temporada: " + ", ".join(temas_cubiertos))

        # --- tendencia: ¿venía perdiendo clics? ---
        factor_tend = 1.0
        tr = tend.get(url) or {}
        if tr and tr["delta"] < 0:
            base = max(tr["clics_antes"], 1)
            caida = abs(tr["delta"]) / base
            if caida >= 0.2:
                factor_tend = 1.15
            notas.append(f"venía cayendo {abs(tr['delta'])} clics "
                         f"({tr['clics_antes']}→{tr['clics_ahora']} en 28 días)")

        score = recuperables * valor * factor_edad * factor_temp * factor_tend

        filas.append({
            "slug": s, "url": url, "wp_post_id": (post or {}).get("id"),
            "titulo": titulo, "impresiones": impr, "clics": clics, "ctr": ctr, "pos": pos,
            "ctr_esperado": round(ctr_obj, 4),
            "clics_recuperables": round(recuperables, 1),
            "sesiones_ga4": sesiones, "eventos_clave": eventos,
            "valor_negocio": round(valor, 2),
            "factor_edad": round(factor_edad, 2),
            "temporada": temas_cubiertos,
            "tendencia": tr or None,
            "score": round(score, 1),
            "notas": notas,
            "ahrefs": {"keywords": kws, "volumen": vol, "quick_wins": quick,
                       "mejor_posicion": h.get("mejor_posicion"),
                       "keyword_principal": h.get("keyword_principal")},
        })

    filas.sort(key=lambda x: -x["score"])
    cobertura = temp.cobertura(MES, corpus) if temp else []
    return {"filas": filas, "esperado": esperado,
            "temporada": {"mes": MES, "cobertura": cobertura,
                          "faltan": [c["tema"] for c in cobertura if c["faltan"]]}}


def _slug_tema(tema):
    import unicodedata
    t = unicodedata.normalize("NFKD", tema)
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:50]


def palanca(fila):
    """Que trabajo pide la pagina, segun donde este su problema."""
    pos, ctr, obj = fila["pos"], fila["ctr"], fila["ctr_esperado"]
    if pos <= 3:
        return ("TÍTULO Y META", "ya está en el top 3 y aun así cosecha poco: el clic se "
                                 "pierde en el resultado, no en el contenido")
    if pos <= 10:
        return ("CONTENIDO + EXTRACTOS", "posición media con CTR bajo: gana el fragmento "
                                         "destacado con respuesta directa y tabla")
    return ("PROFUNDIDAD", "aparece pero lejos: falta cubrir la intención completa para "
                           "subir de posición")


def main():
    ap = argparse.ArgumentParser(description="Ranking de actualizaciones por performance")
    ap.add_argument("--escribir", action="store_true")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--min-clics", type=float, default=40.0)
    a = ap.parse_args()

    r = evaluar(a.min_clics)
    if r.get("error"):
        print("✗ " + r["error"])
        return 1

    filas = r["filas"]
    esp = r["esperado"]
    print(f"CTR real del blog por tramo (ponderado por impresiones): "
          f"1-3 {esp.get('1-3', 0)*100:.2f} % · 4-10 {esp.get('4-10', 0)*100:.2f} % · "
          f"11+ {esp.get('11+', 0)*100:.2f} %")
    print(f"{len(filas)} URLs con clics recuperables ≥ {a.min_clics:.0f}\n")

    print(f"{'#':>2} {'score':>7} {'recup':>6} {'impr':>9} {'ctr':>6} {'obj':>6} "
          f"{'pos':>5} {'ses':>6}  slug")
    for i, f in enumerate(filas[:a.top], 1):
        print(f"{i:>2} {f['score']:>7.0f} {f['clics_recuperables']:>6.0f} "
              f"{f['impresiones']:>9,} {f['ctr']*100:>5.2f}% {f['ctr_esperado']*100:>5.2f}% "
              f"{f['pos']:>5.1f} {f['sesiones_ga4']:>6}  {f['slug'][:44]}")

    fal = (r.get("temporada") or {}).get("faltan") or []
    if fal:
        print(f"\nTemas de temporada sin artículo propio ({len(fal)}): " + ", ".join(fal))

    total_recup = sum(f["clics_recuperables"] for f in filas)
    print(f"\nTotal recuperable del universo: {total_recup:,.0f} clics/mes en {len(filas)} URLs")

    if a.escribir:
        plan = []
        hoy = dt.date.today().isoformat()
        for i, f in enumerate(filas, 1):
            pal, porque = palanca(f)
            sc = f["score"]
            prioridad = "Crítica" if sc >= 500 else ("Alta" if sc >= 200 else
                                                    ("Media" if sc >= 80 else "Baja"))
            urgencia = "URGENTE" if sc >= 500 else ("ALTA" if sc >= 200 else "MEDIA")
            motivo = (f"{f['impresiones']:,} impresiones en posición {f['pos']:.1f} con "
                      f"CTR {f['ctr']*100:.2f} % frente a {f['ctr_esperado']*100:.2f} % "
                      f"del tramo: {f['clics_recuperables']:.0f} clics/mes recuperables")
            if f["notas"]:
                motivo += " · " + "; ".join(f["notas"])
            plan.append({
                # El id se ancla al SLUG, no al numero de orden: si mañana cambia el
                # ranking, col-perf-001 no puede pasar a ser otra URL. Los reclamos y la
                # deduplicacion de ya-producidas se buscan por task_id.
                "task_id": f"col-perf-{f['slug']}",
                "origen": "performance",
                "accion": "ACTUALIZAR",
                "modo": "ACTUALIZAR",
                "requiere_humano": False,
                "revision_humana": None,
                "url_objetivo": f["url"],
                "slug": f["slug"],
                "wp_post_id": f["wp_post_id"],
                "titulo": f["titulo"],
                "prioridad": prioridad,
                "puntaje": sc,
                "urgencia": urgencia,
                "motivo": motivo,
                "palanca": pal,
                "palanca_detalle": porque,
                "clics_recuperables": f["clics_recuperables"],
                "score": sc,
                "keyword_principal": (f.get("ahrefs") or {}).get("keyword_principal"),
                "cola": "Cola 0 · Performance (GSC + GA4 + Ahrefs)",
                "generado": hoy,
                "evidencia": {
                    "gsc": {"impresiones": f["impresiones"], "clics": f["clics"],
                            "ctr": round(f["ctr"], 4), "pos": round(f["pos"], 2),
                            "ctr_tramo": f["ctr_esperado"]},
                    "ga4": {"sesiones": f["sesiones_ga4"], "eventos_clave": f["eventos_clave"]},
                    "ahrefs": f["ahrefs"],
                    "obsolescencia": f["notas"],
                    "temporada": f.get("temporada") or [],
                    "tendencia": f.get("tendencia"),
                },
            })
        # --- temas del mes que no tienen artículo propio: CREAR ---
        faltan = (r.get("temporada") or {}).get("faltan") or []
        for tema in faltan:
            plan.append({
                "task_id": f"col-temp-{_slug_tema(tema)}",
                "origen": "temporada",
                "accion": "CREAR",
                "modo": "CREAR",
                "requiere_humano": False,
                "revision_humana": None,
                "url_objetivo": None,
                "slug": None,
                "wp_post_id": None,
                "titulo": tema.capitalize()[:110],
                "prioridad": "Alta",
                "puntaje": 250.0,
                "urgencia": "ALTA",
                "motivo": (f"tema de temporada de este mes ({tema}): el blog no tiene un "
                           f"artículo propio, solo menciones dentro de otros"),
                "palanca": "ARTÍCULO NUEVO",
                "palanca_detalle": ("el mes lo pide y nadie lo cubre con una pieza que "
                                    "pueda rankear sola"),
                "cola": "Cola 0 · Performance (GSC + GA4 + Ahrefs)",
                "generado": hoy,
                "evidencia": {"gsc": None, "ga4": None, "ahrefs": None,
                              "temporada": [tema]},
            })

        salida = {"meta": {"fuente": "performance", "generado": hoy,
                           "criterio": "clics recuperables x valor de negocio x obsolescencia",
                           "ctr_esperado_por_tramo": {k: round(v, 5) for k, v in esp.items()},
                           "urls": len(plan), "clics_recuperables_totales": round(total_recup),
                           "min_clics": a.min_clics,
                           "temporada_mes": MES,
                           "temporada_faltan": faltan,
                           "temporada_mes": MES,
                           "temporada_faltan": faltan,
                           "nota": ("El CTR esperado es el del propio blog, no una curva "
                                    "de manual: sirve para ordenar entre páginas, no como "
                                    "meta de salud del sitio.")},
                  "plan": plan}
        with open(SALIDA, "w", encoding="utf-8") as f:
            json.dump(salida, f, ensure_ascii=False, indent=1)
        print(f"✓ escrito {SALIDA} · {len(plan)} tareas")
    return 0


if __name__ == "__main__":
    sys.exit(main())
