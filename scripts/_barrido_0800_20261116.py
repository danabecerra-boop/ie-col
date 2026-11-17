#!/usr/bin/env python3
"""Barrido compacto: busca marcas de fecha del 14, 15 o 16 de noviembre de 2026
en un conjunto de fuentes. Sirve para cerrar las fuentes semanales sin volcar
el HTML entero a la salida.
"""
import re
import sys
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

COL = [
    ("SUIN-Juriscol", "https://www.suin-juriscol.gov.co", True),
    ("Funcion Publica", "https://www.funcionpublica.gov.co/eva/gestornormativo/", True),
    ("Confecamaras", "https://www.confecamaras.org.co", False),
    ("MinCIT", "https://www.mincit.gov.co", False),
    ("MinSalud", "https://www.minsalud.gov.co", False),
    ("RUES", "https://www.rues.org.co", True),
    ("UGPP", "https://www.ugpp.gov.co", False),
    ("Supersociedades", "https://www.supersociedades.gov.co", True),
    ("DIAN normograma", "https://normograma.dian.gov.co/dian/", False),
]


def fetch(url, timeout=55, proxy=False):
    target = ("https://r.jina.ai/" + url) if proxy else url
    req = urllib.request.Request(target, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return "ERR", type(e).__name__


PATRONES = [
    r"\b1[456]/11/2026\b", r"\b1[456]/11/26\b",
    r"\b1[456]\s+de\s+noviembre\s+de\s+2026\b",
    r"\bnoviembre\s+1[456],?\s+2026\b",
    r"\b2026-11-1[456]\b",
    r"\b1[456]\s+(?:nov|Nov)\b",
]

for nombre, url, proxy in COL:
    st, s = fetch(url, proxy=proxy)
    hits = []
    for p in PATRONES:
        hits += re.findall(p, s, re.I)
    print(f"{nombre:22} {str(st):4} {len(s):7}b  fechas14-16: {sorted(set(hits))[:6]}")
