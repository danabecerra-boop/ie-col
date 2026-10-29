#!/usr/bin/env python3
"""Aplica una revision local a su post vivo. Solo se corre cuando Dana da el OK.

    python3 scripts/aplicar_revision.py --task col-pareto-035            # ver que haria
    python3 scripts/aplicar_revision.py --task col-pareto-035 --ok       # aplicar

Reglas:
  - Nunca crea un post nuevo: escribe en el `wp_post_id` de la tarea.
  - Conserva slug y estado del post vivo (la URL no cambia).
  - Respalda el post completo en data/backups/ antes de escribir (lo hace wp_publish).
  - Exige que la revision exista y que el post destino siga vivo.
"""
import argparse
import json
import os
import subprocess
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(HOME, "scripts")


def leer_json(rel):
    ruta = os.path.join(HOME, rel)
    if not os.path.exists(ruta):
        return None
    try:
        return json.load(open(ruta, encoding="utf-8"))
    except Exception:
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True, help="task_id de la tarea (col-pareto-035)")
    ap.add_argument("--ok", action="store_true",
                    help="aplicar de verdad; sin este flag solo muestra que haria")
    a = ap.parse_args()

    rev = leer_json(os.path.join("data", "revisiones", a.task + ".json"))
    if not rev:
        print(f"✗ no hay revision guardada para {a.task}")
        print("  Se crea cuando el pipeline procesa una tarea ACTUALIZAR.")
        return 1

    destino = rev.get("wp_post_id")
    if not destino:
        print(f"✗ la revision {a.task} no trae wp_post_id: no se puede aplicar sin URL destino")
        return 1

    ruta = os.path.join(HOME, "data", "revisiones", a.task + ".json")
    print(f"revision : {a.task}")
    print(f"titulo   : {rev.get('h1') or rev.get('titulo')}")
    print(f"post     : {destino}")
    print(f"accion   : {rev.get('accion')}")
    palabras = len((rev.get("html") or "").split())
    print(f"palabras : ~{palabras}")

    orden = [sys.executable, os.path.join(SCRIPTS, "wp_publish.py"),
             "--draft", os.path.relpath(ruta, HOME), "--aplicar", str(destino)]
    if not a.ok:
        orden.append("--dry-run")

    r = subprocess.run(orden, capture_output=True, text=True, cwd=HOME,
                       env={**os.environ, "IE_COL_HOME": HOME})
    print((r.stdout or "") + (r.stderr or ""))
    if r.returncode != 0:
        print(f"✗ no se aplicó (exit {r.returncode})")
        return r.returncode

    if not a.ok:
        print()
        print("Para aplicarla de verdad, vuelve a correr con --ok")
    else:
        print()
        print("✓ revisión aplicada al post vivo (slug y URL conservados)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
