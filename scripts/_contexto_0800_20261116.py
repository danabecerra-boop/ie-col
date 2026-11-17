#!/usr/bin/env python3
"""Contexto de las marcas de fecha encontradas en MinSalud y UGPP."""
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=50) as r:
        return r.read().decode("utf-8", "replace")


for nombre, url, pat in (
    ("MinSalud", "https://www.minsalud.gov.co", r"16\s+Nov"),
    ("UGPP", "https://www.ugpp.gov.co", r"2026-11-1[456]"),
):
    s = fetch(url)
    t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))
    print("==", nombre)
    for m in list(re.finditer(pat, t, re.I))[:4]:
        print("  ...", t[max(0, m.start() - 180):m.start() + 120])
