#!/usr/bin/env python3
"""Radar unico - pasada de las 05:05 del 11-11-2026 sobre CO.
Ventana corta: ie-col-radar (job diario 04:30) escribio a las 04:40 y cubre de las 20:00
del 10-11 a las 04:30 de hoy. Esta pasada solo cierra el tramo 04:30 -> 05:05 y verifica
que las fuentes que fechan no se hayan movido en la media hora."""
import json, os, fcntl

AHORA = "2026-11-11T05:05:00-04:00"
DESDE = "2026-11-11T04:30:00-04:00"
HASTA = "2026-11-11T05:05:00-04:00"

col = {
    "estacion": "1 · Radar (Colombia)",
    "pais": "CO",
    "corrida": AHORA,
    "ventana_desde": DESDE,
    "ventana_hasta": HASTA,
    "total_fuentes": 17,
    "fuentes_revisadas": 5,
    "fuentes_ok": 3,
    "fuentes_degradadas": 1,
    "fuentes_fallidas": 1,
    "fuentes_no_consultadas": 12,
    "fuentes_no_verificables": 0,
    "novedades_registradas": 0,
    "novedades_conservadas": 0,
    "novedades_descartadas": 0,
    "novedades_normativas_nuevas": 0,
    "escalado": False,
    "escalado_motivo": (
        "Tramo de 04:30 a 05:05 -0400 (35 minutos) sin acto normativo nuevo. No es una pasada "
        "completa: ie-col-radar, el job diario de las 04:30, escribió su corrida a las 04:40 y ya "
        "cubre de las 20:00 del 10/11 a las 04:30 de hoy con sus 17 fuentes, así que esta pasada solo "
        "releyó las cinco fuentes colombianas que fechan y que pueden moverse de madrugada. DIAN no "
        "publicó resolución: su listado de /normatividad/Paginas/Resoluciones.aspx, leído en el "
        "navegador porque la tabla es JS, sigue encabezado por la 001409 del 04/11, por delante de las "
        "cuatro del 03/11 (000034, 001713, 004347, 001345) y de la 015621 y la 000033 del 30/10. Su "
        "histórico de comunicados de prensa sigue en 194 entradas para 2026 (2025 en 173): el pie dice "
        "«Última actualización: 11 de noviembre de 2026», pero el conteo no se movió desde las 20:00 de "
        "ayer, o sea que es regeneración del sitio y no publicación. Actualícese no sumó nada: su feed "
        "se regeneró a las 05:00:17 UTC y el ítem más reciente sigue siendo el del artículo 640 del ET "
        "de las 19:57 UTC del 10/11, ya registrado ayer. MinTrabajo y MinHacienda se leyeron por el "
        "lector público (el acceso directo falla por DNS y por redirección): ninguno de los dos sumó "
        "entradas; el primer boletín de Hacienda sigue siendo el de la «Operación Rescate» del 10/11, "
        "que es propuesta dentro del proyecto de Ley de Rescate Económico, no norma vigente. Las otras "
        "doce fuentes no se releyeron en esta pasada porque el job de las 04:30 las cubrió hace 35 "
        "minutos: se anotan como NO CONSULTADAS, no como ausencia. Cero novedades, cero escalados."
    ),
    "novedades": [],
    "revisadas_y_descartadas": [],
    "notas": [
        "Pasada de cierre del tramo 04:30-05:05; el grueso de la madrugada lo cubrió ie-col-radar a las 04:40 (corrida 04:30, ventana 20:00-04:30).",
        "DIAN se leyó en el navegador: /normatividad/Paginas/Resoluciones.aspx es tabla JS y el acceso directo no la sirve.",
        "Actualícese se fecha por su feed (05:00:17 UTC de regeneración, último ítem 19:57 UTC del 10/11).",
        "MinTrabajo y MinHacienda solo abren por el lector público desde el VPS (r.jina.ai).",
        "No se escala y no se dispara producción: cero novedades, cero normativas.",
    ],
    "resumen": (
        "Tramo de 35 minutos (04:30-05:05) sin nada nuevo en las cinco fuentes colombianas que fechan. "
        "DIAN sigue encabezada por la resolución 001409 del 04/11 y su histórico de comunicados sigue en "
        "194 para 2026; Actualícese no publicó después de las 19:57 UTC del 10/11; MinTrabajo y "
        "MinHacienda no sumaron entradas y el primer boletín de Hacienda sigue siendo el de la "
        "«Operación Rescate», que es proyecto de ley. La madrugada completa la cubrió ie-col-radar a las "
        "04:40 con sus 17 fuentes. No se escala."
    ),
}


def escribir(pais_dir, data):
    base = "/root/ie-" + pais_dir
    latest = os.path.join(base, "data", "radar_latest.json")
    hist = os.path.join(base, "data", "radar_history.jsonl")
    lockp = os.path.join(base, "data", "radar.lock")
    with open(lockp, "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        ya = False
        if os.path.exists(hist):
            with open(hist, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        o = json.loads(line)
                    except Exception:
                        continue
                    if o.get("pais") == data["pais"] and str(o.get("corrida", "")).startswith("2026-11-11T05:"):
                        ya = True
                        break
        if ya:
            print(pais_dir, "YA ESCRITO en esta hora: no se toca")
            return
        with open(latest, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
        with open(hist, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")
        print(pais_dir, "escrito:", os.path.getsize(latest), "b latest;", os.path.getsize(hist), "b history")


escribir("col", col)
