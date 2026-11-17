#!/usr/bin/env python3
"""Presidencia CO: lista de comunicados con fecha (portada /prensa)."""
import re
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
req = urllib.request.Request("https://www.presidencia.gov.co/prensa/Paginas/default.aspx",
                             headers={"User-Agent": UA})
s = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace")
print("bytes", len(s))
# bloques de noticias: buscar titulares con enlace y fecha
for m in re.finditer(r'<a[^>]+href="([^"]*Noticia[^"]*)"[^>]*>(.*?)</a>', s, re.S | re.I):
    tit = re.sub(r"<[^>]+>", " ", m.group(2))
    tit = re.sub(r"\s+", " ", tit).strip()
    if len(tit) > 25:
        print("A |", tit[:130], "|", m.group(1)[:90])
print("---- fechas explicitas ----")
for m in re.finditer(r"(1[0-9]|0[1-9])/(1[0-2])/2026", s):
    ini = max(0, m.start() - 220)
    frag = re.sub(r"<[^>]+>", " ", s[ini:m.end() + 20])
    print("F |", re.sub(r"\s+", " ", frag)[-160:])
