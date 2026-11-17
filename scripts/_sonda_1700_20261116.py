#!/usr/bin/env python3
"""Sonda de fuentes — Colombia, pasada de las 17:00 del 16-11-2026. Solo lectura."""
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")
UA_LECTOR = "Mozilla/5.0"

FUENTES = [
    ("DIAN normograma", "https://normograma.dian.gov.co/dian/"),
    ("Presidencia prensa", "https://www.presidencia.gov.co/prensa/Paginas/default.aspx"),
    ("MinTrabajo", "https://www.mintrabajo.gov.co"),
    ("MinHacienda boletines", "https://www.minhacienda.gov.co/prensa/boletines-y-comunicados/boletines-2026"),
    ("DANE", "https://www.dane.gov.co"),
    ("UGPP", "https://www.ugpp.gov.co"),
    ("MinSalud", "https://www.minsalud.gov.co"),
    ("MinCIT", "https://www.mincit.gov.co"),
    ("Confecamaras", "https://www.confecamaras.org.co"),
    ("Supersociedades", "https://www.supersociedades.gov.co"),
    ("SUIN-Juriscol", "https://www.suin-juriscol.gov.co"),
    ("Funcion Publica", "https://www.funcionpublica.gov.co/eva/gestornormativo/"),
    ("RUES", "https://www.rues.org.co"),
    ("CCB", "https://www.ccb.org.co"),
    ("Actualicese", "https://actualicese.com/feed/"),
]

FECHAS = re.compile(r"(1[3-6] de noviembre de 2026|2026-11-1[3-6]|1[3-6]/11/2026|"
                    r"noviembre 1[3-6], 2026|1[3-6] nov 2026)", re.I)


def bajar(url, timeout=45, proxy=False):
    if proxy:
        req = urllib.request.Request("https://r.jina.ai/" + url,
                                     headers={"User-Agent": UA_LECTOR, "Accept": "text/plain"})
    else:
        req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                  "Accept-Language": "es-CO,es;q=0.9"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            try:
                return r.status, raw.decode("utf-8"), "proxy" if proxy else "directo"
            except UnicodeDecodeError:
                return r.status, raw.decode("latin-1", "replace"), "proxy" if proxy else "directo"
    except urllib.error.HTTPError as e:
        return e.code, "", "HTTP %s" % e.code
    except Exception as e:  # noqa: BLE001
        return 0, "", "%s: %s" % (type(e).__name__, str(e)[:80])


for nombre, url in FUENTES:
    st, t, via = bajar(url)
    if st != 200 or len(t) < 400:
        st2, t2, via2 = bajar(url, proxy=True)
        if st2 == 200 and len(t2) > len(t):
            st, t, via = st2, t2, "proxy->" + str(via2)
    print("\n=== %s | %s | %s | %s car." % (nombre, st, via, len(t)))
    if st != 200:
        print("  SIN LECTURA")
        continue
    lineas = [l.strip() for l in t.splitlines() if FECHAS.search(l)]
    if lineas:
        print("  FECHAS 13-16/11:")
        for l in lineas[:12]:
            print("   -", l[:240])
    else:
        print("  sin marca de fecha 13-16/11")
    if "actualicese" in url:
        items = re.findall(r"<item>(.*?)</item>", t, re.S)
        for it in items[:5]:
            ti = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
            dt = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
            print("   *", (dt.group(1) if dt else "?"), "|", (ti.group(1)[:110] if ti else "?"))
    if "minhacienda" in url:
        for l in t.splitlines():
            if re.search(r"Comunicado|Boletin|13/11|16-11", l):
                print("   H:", l.strip()[:200])
