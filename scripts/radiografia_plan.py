#!/usr/bin/env python3
"""Radiografia del plan: que hay pendiente, por cola y por accion.

Sirve para responder una pregunta concreta: de donde salen temas NUEVOS. Un refresco actualiza una
URL que ya existe y conserva su fecha, asi que para que el portal tenga todos los dias una pieza con
la fecha del dia hace falta al menos un CREAR por dia.
"""
import collections
import json
import os

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
plan = json.load(open(os.path.join(HOME, "data", "plan_editorial.json"), encoding="utf-8"))
tareas = plan.get("tareas", [])
pend = [x for x in tareas if not x.get("ya_producida")]

print(f"  {len(tareas)} tareas · {len(pend)} pendientes\n")

print("  === por accion ===")
for k, n in collections.Counter(str(x.get("accion")) for x in pend).most_common():
    print(f"    {n:4d}  {k}")

print("\n  === por cola ===")
for k, n in collections.Counter(str(x.get("cola")) for x in pend).most_common():
    print(f"    {n:4d}  {k}")

print("\n  === las tareas CREAR (las unicas que producen fecha nueva) ===")
crear = [x for x in pend if str(x.get("accion")) == "CREAR"]
if not crear:
    print("    (ninguna)")
for x in crear:
    print(f"    {str(x.get('task_id')):20s} {str(x.get('slug'))[:50]}")

print("\n  === fuentes de temas nuevos disponibles ===")
for clave, ruta in (("keywords_col.json", "data/keywords_col.json"),
                    ("plan_paretos.json", "data/plan_paretos.json"),
                    ("radar_latest.json", "data/radar_latest.json")):
    camino = os.path.join(HOME, ruta)
    if not os.path.exists(camino):
        print(f"    {clave:20s} (no existe)")
        continue
    try:
        d = json.load(open(camino, encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"    {clave:20s} (no se pudo leer: {e})")
        continue
    if isinstance(d, list):
        print(f"    {clave:20s} lista de {len(d)}")
    elif isinstance(d, dict):
        print(f"    {clave:20s} claves: {list(d.keys())[:8]}")
