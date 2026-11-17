#!/usr/bin/env python3
"""Chequeos puntuales 2: DGII NG 2026 y MinHacienda (fechas dd/mm/aa)."""
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def fetch(url, timeout=60):
    req = urllib.request.Request("https://r.jina.ai/" + url,
                                 headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return "ERR", str(e)[:120]


st, s = fetch("https://dgii.gov.do/legislacion/normasGenerales/Paginas/default.aspx")
print("== DGII NG:", st)
for m in re.finditer(r"Año:\s*2026", s):
    frag = s[max(0, m.start() - 260):m.start() + 40]
    print("  ...", re.sub(r"\s+", " ", frag))
    print("  ---")

st, s = fetch("https://www.minhacienda.gov.co/prensa/boletines-y-comunicados/boletines-2026")
print("\n== MinHacienda:", st, len(s))
for pat in (r"\d{2}/\d{2}/\d{2}\b", r"\d{1,2}\s+de\s+\w+\s+de\s+\d{4}", r"\b\d{1,2}\s+(?:ene|feb|mar|abr|may|jun|jul|ago|sep|oct|nov|dic)\w*\s+\d{4}"):
    print(" patron", pat, "->", re.findall(pat, s)[:8])
i = s.find("2026")
j = s.find("boletin", 2000)
print(" muestra:", re.sub(r"\s+", " ", s[-4000:-2000]))
