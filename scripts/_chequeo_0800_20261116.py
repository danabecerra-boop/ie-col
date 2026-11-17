#!/usr/bin/env python3
"""Chequeos puntuales: MinHacienda (fechas del listado) y DGII normas generales 2026."""
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def get(url, timeout=55, proxy=True):
    target = ("https://r.jina.ai/" + url) if proxy else url
    req = urllib.request.Request(target, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, len(r.read()), r.read() if False else None
    except urllib.error.HTTPError as e:
        return e.code, 0, None
    except Exception as e:  # noqa: BLE001
        return "ERR", 0, None


def fetch(url, timeout=55, proxy=True):
    target = ("https://r.jina.ai/" + url) if proxy else url
    req = urllib.request.Request(target, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:  # noqa: BLE001
        return "ERR", str(e)[:120]


st, s = fetch("https://www.minhacienda.gov.co/prensa/boletines-y-comunicados/boletines-2026")
print("== MinHacienda:", st, len(s))
fechas = re.findall(r"\d{1,2}\s+de\s+\w+\s+de\s+20\d\d|\d{2}/\d{2}/20\d\d", s)
print(" fechas:", fechas[:10])
i = s.find("Boletines")
print(" bloque:", re.sub(r"\s+", " ", s[i:i + 1400]) if i > 0 else s[:1200])

st, s = fetch("https://dgii.gov.do/legislacion/normasGenerales/Paginas/default.aspx")
print("\n== DGII Normas Generales:", st, len(s))
for m in re.findall(r"Norma\s+\d{2}-\d{2}[^\]]{0,120}", s)[:8]:
    print("  -", re.sub(r"\s+", " ", m)[:150])
print(" años 2026:", re.findall(r"Año:\s*2026", s)[:5])
