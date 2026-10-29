#!/usr/bin/env python3
"""Lanzador del guardian de duplicados de IE COL.

Existe por la misma restriccion que el del vigia: los scripts del planificador tienen que vivir en
~/.hermes/scripts/ (Linux) o ~/AppData/Local/hermes/scripts/ (Windows) y se referencian por nombre
de archivo, sin ruta. Todo el trabajo lo hace scripts/guardian_duplicados.py del proyecto.

Si no encuentra el proyecto NO falla: un guardian sin proyecto no tiene nada que vigilar, y un
error aca generaria un aviso falso cada media hora.
"""
import os
import runpy
import sys

CANDIDATOS = [
    os.environ.get("IE_COL_HOME"),
    os.path.expanduser("~/ie-col"),
    "/opt/ie-col",
    os.path.expanduser("~/.hermes/ie-col"),
]


def main():
    for base in CANDIDATOS:
        if not base:
            continue
        objetivo = os.path.join(base, "scripts", "guardian_duplicados.py")
        if os.path.isfile(objetivo):
            os.chdir(base)
            sys.argv = [objetivo] + sys.argv[1:]
            runpy.run_path(objetivo, run_name="__main__")
            return
    # Silencio a proposito: sin proyecto no hay nada que vigilar.
    return


if __name__ == "__main__":
    main()
