#!/usr/bin/env python3
"""Lanzador de la guardia de las 8:30 de IE COL.

Mismo motivo que los otros lanzadores: los scripts del planificador viven en ~/.hermes/scripts/ y
se referencian por nombre, sin ruta. Todo el trabajo lo hace scripts/guardia_830.py del proyecto.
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
        objetivo = os.path.join(base, "scripts", "guardia_830.py")
        if os.path.isfile(objetivo):
            os.chdir(base)
            sys.argv = [objetivo] + sys.argv[1:]
            runpy.run_path(objetivo, run_name="__main__")
            return


if __name__ == "__main__":
    main()
