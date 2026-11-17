#!/usr/bin/env python3
"""Verificacion CO: detalle de fuentes y ultima linea del historico."""
import json

base = "/root/ie-col"
d = json.load(open(base + "/data/radar_latest.json", encoding="utf-8"))
lineas = [json.loads(l) for l in open(base + "/data/radar_history.jsonl", encoding="utf-8") if l.strip()]
ult = lineas[-1]
det = d["fuentes_revisadas_detalle"]
print("corrida:", d["corrida"], "| pais:", d["pais"], "| novedades:", len(d["novedades"]), "| escalado:", d["escalado"])
print("fuentes_revisadas (int):", d["fuentes_revisadas"], "| detalle en JSON:", len(det), "| total declarado:", d["total_fuentes"])
from collections import Counter
print("estados:", Counter(f["estado"] for f in det))
print("historico:", len(lineas), "lineas | ultima:", ult["corrida"], ult["pais"])
print("entradas esta pasada:", sum(1 for l in lineas if l.get("corrida") == "2026-11-16T08:00:00-04:00" and l.get("pais") == "CO"))
