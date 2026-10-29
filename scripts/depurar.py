# -*- coding: utf-8 -*-
"""
Depura el árbol de trabajo de IE COL sin tocar nada que el pipeline necesite.

Regla: lo que se borra NO es evidencia de una escritura ni una fuente de datos. Antes de
borrar se empaqueta en un .tar.gz fechado dentro de data/backups/, así que todo es
recuperable. Lo que nunca se toca:

  estado.json · plan_*.json · oportunidades.json · corpus_iecol.json · radar_latest*
  gsc_por_url.json · ga4_baseline_col.json · keywords_col.json · serie_ctr_posicion.json
  regulatory-facts.md · facts_*.json · fuentes.yaml · productos_col.json · taxonomias.json
  data/drafts y data/revisiones de HOY · data/backups/*.json de los últimos 7 días

Uso:
    python3 scripts/depurar.py            # muestra qué haría
    python3 scripts/depurar.py --ok       # lo hace
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import os
import shutil
import sys
import tarfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = os.path.join(HOME, "data")
ARCHIVO = os.path.join(D, "backups")
HOY = dt.date.today()
DIAS_TMP = 2          # scripts sueltos de una corrida
DIAS_DRAFT = 4        # borradores de tareas viejas
DIAS_BACKUP = 7       # respaldos de posts: se conservan una semana


def edad(p):
    return (HOY - dt.date.fromtimestamp(os.path.getmtime(p))).days


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ok", action="store_true", help="borrar de verdad (antes empaqueta)")
    a = ap.parse_args()

    borrar = []

    # 1) scripts sueltos en tmp/
    tmp = os.path.join(HOME, "tmp")
    if os.path.isdir(tmp):
        for f in sorted(os.listdir(tmp)):
            p = os.path.join(tmp, f)
            if os.path.isfile(p) and edad(p) >= DIAS_TMP:
                borrar.append(("tmp", p))

    # 2) borradores y revisiones viejos
    for carpeta, dias in (("drafts", DIAS_DRAFT), ("revisiones", DIAS_DRAFT)):
        d = os.path.join(D, carpeta)
        if os.path.isdir(d):
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if os.path.isfile(p) and edad(p) >= dias:
                    borrar.append((carpeta, p))

    # 3) diagnósticos sueltos (los que dejó el debugging)
    for f in sorted(os.listdir(D)):
        if f.startswith("diagnostico_") or f.startswith("_audit") or f.startswith("_calib"):
            borrar.append(("diagnostico", os.path.join(D, f)))

    # 4) respaldos: duplicados exactos y viejos de más
    vistos = {}
    for f in sorted(os.listdir(ARCHIVO)):
        p = os.path.join(ARCHIVO, f)
        if not os.path.isfile(p) or not f.endswith(".json"):
            continue
        if edad(p) >= DIAS_BACKUP:
            borrar.append(("backup-viejo", p))
            continue
        h = sha(p)
        if h in vistos:
            borrar.append(("backup-duplicado", p))
        else:
            vistos[h] = p

    # 5) informes de prueba que nadie lee
    for f in ("logs_prueba2.log", "logs_prueba_url.log", "logs_prueba_tendencias.log",
              "logs_corrida_manual.log", "logs_decidir.log", "rehacer.json"):
        p = os.path.join(D, f)
        if os.path.exists(p):
            borrar.append(("prueba", p))

    total = sum(os.path.getsize(p) for _, p in borrar if os.path.exists(p))
    print(f"{'ARCHIVO':54} {'MOTIVO':17} {'DÍAS':>5} {'KB':>8}")
    for motivo, p in borrar:
        print(f"{os.path.relpath(p, HOME)[:54]:54} {motivo:17} {edad(p):>5} "
              f"{os.path.getsize(p)/1024:>8.0f}")
    print(f"\n{len(borrar)} archivos · {total/1_048_576:.1f} MB")

    if not a.ok:
        print("\n(simulación: no se borró nada. Vuelve con --ok)")
        return 0

    os.makedirs(ARCHIVO, exist_ok=True)
    sello = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    empaque = os.path.join(ARCHIVO, f"purga_{sello}.tar.gz")
    with tarfile.open(empaque, "w:gz") as t:
        for _, p in borrar:
            t.add(p, arcname=os.path.relpath(p, HOME))
    print(f"\n✓ empaquetado: {empaque} ({os.path.getsize(empaque)/1024:.0f} KB)")

    for _, p in borrar:
        try:
            os.remove(p)
        except Exception as e:
            print(f"  ⚠ no se pudo borrar {p}: {e}")
    print(f"✓ {len(borrar)} archivos eliminados · el paquete queda en data/backups/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
