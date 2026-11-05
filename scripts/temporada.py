# -*- coding: utf-8 -*-
"""
Calendario editorial de temporada para el blog de Colombia.

Qué es y qué NO es: esto NO afirma fechas legales. Las fechas viven en los artículos y las
verifica la compuerta de citas contra la fuente oficial. Lo que hace este módulo es decir
**qué familias de temas se buscan cada mes** —el ciclo tributario y laboral colombiano— para
que el priorizador sepa qué contenido es fundamental ahora y lo revise antes que lo demás.

Uso:
    python3 scripts/temporada.py                 # el mes en curso
    python3 scripts/temporada.py --mes 11
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(HOME, "data", "corpus_iecol.json")

# mes -> familias de temas que el empresario colombiano busca ese mes.
# 'claves' se compara contra título + slug del artículo. Sin años ni fechas: el año lo pone
# el artículo, no esta tabla.
TEMPORADA = {
    1: [
        {"tema": "calendario tributario del año", "claves": ["calendario tributario"]},
        {"tema": "UVT del año", "claves": ["uvt"]},
        {"tema": "salario mínimo", "claves": ["salario minimo", "salario mínimo"]},
        {"tema": "retención en la fuente", "claves": ["retencion en la fuente"]},
        {"tema": "actualización del RUB", "claves": ["registro unico de beneficiarios", "rub"]},
    ],
    2: [
        {"tema": "actualización del RUB", "claves": ["registro unico de beneficiarios", "rub"]},
        {"tema": "industria y comercio", "claves": ["industria y comercio", "ica"]},
        {"tema": "renovación de matrícula mercantil", "claves": ["matricula mercantil",
                                                               "camara de comercio"]},
        {"tema": "impuesto predial", "claves": ["predial"]},
    ],
    3: [
        {"tema": "asamblea de socios y estados financieros",
         "claves": ["asamblea", "estados financieros"]},
        {"tema": "renta de personas jurídicas", "claves": ["renta", "personas juridicas"]},
        {"tema": "aportes al sistema de seguridad social", "claves": ["seguridad social", "pila"]},
    ],
    4: [
        {"tema": "renta de personas jurídicas — grandes contribuyentes",
         "claves": ["renta", "personas juridicas", "grandes contribuyentes"]},
        {"tema": "información exógena", "claves": ["exogena"]},
        {"tema": "IVA", "claves": ["iva"]},
    ],
    5: [
        {"tema": "renta de personas jurídicas por NIT", "claves": ["renta", "personas juridicas"]},
        {"tema": "anticipo de renta", "claves": ["anticipo"]},
        {"tema": "información exógena", "claves": ["exogena"]},
    ],
    6: [
        {"tema": "cierre de renta de personas jurídicas", "claves": ["renta", "personas juridicas"]},
        {"tema": "nómina electrónica", "claves": ["nomina electronica", "nomina"]},
        {"tema": "parafiscales", "claves": ["parafiscales", "aportes"]},
    ],
    7: [
        {"tema": "renta de personas jurídicas — resto", "claves": ["renta", "personas juridicas"]},
        {"tema": "prima de servicios", "claves": ["prima"]},
        {"tema": "vacaciones y liquidación", "claves": ["vacaciones", "liquidacion"]},
    ],
    8: [
        {"tema": "declaración de renta de personas naturales",
         "claves": ["renta", "personas naturales"]},
        {"tema": "deducciones de renta", "claves": ["deducciones"]},
        {"tema": "RUB", "claves": ["registro unico de beneficiarios", "rub"]},
    ],
    9: [
        {"tema": "renta de personas naturales", "claves": ["renta", "personas naturales"]},
        {"tema": "IVA bimestral", "claves": ["iva"]},
        {"tema": "sanciones tributarias", "claves": ["sancion"]},
    ],
    10: [
        {"tema": "cierre de renta de personas naturales",
         "claves": ["renta", "personas naturales"]},
        {"tema": "sanción por extemporaneidad",
         "claves": ["extemporaneidad"]},
        {"tema": "intereses moratorios", "claves": ["intereses moratorios"]},
        {"tema": "RUB", "claves": ["registro unico de beneficiarios", "rub"]},
    ],
    11: [
        {"tema": "IVA", "claves": ["iva"]},
        # «cierre contable» solo: exigir además «estados financieros» dejaba fuera el post 22040
        # («Cierre contable 2025 en Colombia: guía práctica») aunque el tema sí está cubierto —
        # y el plan emitía un CREAR para una familia que ya tenía dueño (05-11-2026).
        {"tema": "cierre contable del año", "claves": ["cierre contable"]},
        {"tema": "preparación de información exógena", "claves": ["exogena"]},
        {"tema": "RUB", "claves": ["registro unico de beneficiarios", "rub"]},
    ],
    12: [
        {"tema": "salario mínimo del año siguiente", "claves": ["salario minimo"]},
        {"tema": "UVT del año siguiente", "claves": ["uvt"]},
        {"tema": "cierre contable", "claves": ["cierre contable"]},
        {"tema": "prima y cesantías", "claves": ["prima", "cesantias"]},
    ],
}

MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def _norm(t):
    t = unicodedata.normalize("NFKD", str(t or ""))
    t = "".join(c for c in t if not unicodedata.combining(c)).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", t)).strip()


def temas_del_mes(mes=None):
    mes = mes or dt.date.today().month
    return TEMPORADA.get(mes, [])


def coincide(titulo, slug, tema):
    """¿El artículo cubre esta familia de temas? Todas las claves deben aparecer."""
    texto = _norm(f"{titulo} {slug}")
    return all(_norm(c) in texto for c in tema.get("claves", []))


def cobertura(mes=None, corpus=None):
    """Por cada tema del mes: los posts publicados que lo cubren y si falta el tema."""
    mes = mes or dt.date.today().month
    if corpus is None:
        if not os.path.exists(CORPUS):
            raise SystemExit(
                "✗ falta data/corpus_iecol.json (no se versiona: es estado de trabajo).\n"
                "  Generalo con:  python3 scripts/corpus.py")
        corpus = json.load(open(CORPUS, encoding="utf-8"))
    posts = corpus if isinstance(corpus, list) else corpus.get("posts", [])
    salida = []
    for tema in temas_del_mes(mes):
        cubren = [{"id": p.get("id"), "slug": p.get("slug"), "titulo": p.get("titulo")}
                  for p in posts
                  if coincide(p.get("titulo"), p.get("slug"), tema)]
        salida.append({"tema": tema["tema"], "cubierto": bool(cubren),
                       "posts": cubren[:8], "faltan": len(cubren) == 0})
    return salida


def main():
    ap = argparse.ArgumentParser(description="Temas que el blog debe cubrir este mes")
    ap.add_argument("--mes", type=int, default=None)
    a = ap.parse_args()
    mes = a.mes or dt.date.today().month
    print(f"Temporada editorial · {MESES[mes-1]} {dt.date.today().year}\n")
    for f in cobertura(mes):
        marca = "✓" if f["cubierto"] else "✗ FALTA"
        print(f"  {marca:8} {f['tema']}")
        for p in f["posts"][:4]:
            print(f"           · [{p['id']}] {str(p['titulo'])[:66]}")
    faltan = [f["tema"] for f in cobertura(mes) if f["faltan"]]
    print(f"\n{len(faltan)} tema(s) del mes sin artículo: {', '.join(faltan) if faltan else '—'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
