#!/usr/bin/env python3
"""Sonda de fuentes — Colombia, pasada de las 08:00 del 16-11-2026 (sin navegador)."""
import re
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")


def get(url, timeout=50, proxy=False):
    target = ("https://r.jina.ai/" + url) if proxy else url
    req = urllib.request.Request(target, headers={"User-Agent": UA, "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            return r.status, r.headers.get("content-type", ""), len(body), body
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("content-type", ""), 0, b""
    except Exception as e:  # noqa: BLE001
        return "ERR", type(e).__name__, 0, str(e).encode()[:160]


def txt(body):
    s = body.decode("utf-8", "replace")
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"&nbsp;?", " ", s)
    return re.sub(r"\s+", " ", s)


print("== Actualicese feed ==")
st, ct, n, body = get("https://actualicese.com/feed/", timeout=40)
print(f"  {st} {n}b")
if n:
    s = body.decode("utf-8", "replace")
    for it in re.findall(r"<item>(.*?)</item>", s, re.S)[:8]:
        t = re.search(r"<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>", it, re.S)
        d = re.search(r"<pubDate>(.*?)</pubDate>", it, re.S)
        print("   -", (t.group(1).strip() if t else "?"), "|", (d.group(1).strip() if d else "?"))

print("== MinHacienda boletines 2026 (lector) ==")
st, ct, n, body = get("https://www.minhacienda.gov.co/prensa/boletines-y-comunicados/boletines-2026", proxy=True, timeout=60)
print(f"  {st} {n}b")
if n:
    t = txt(body)
    print("   fechas:", re.findall(r"\d{2}/\d{2}/\d{4}", t)[:6])
    print("   inicio:", t[:700])

print("== MinTrabajo portada (lector) ==")
st, ct, n, body = get("https://www.mintrabajo.gov.co", proxy=True, timeout=60)
print(f"  {st} {n}b")
if n:
    t = txt(body)
    print("   inicio:", t[:700])

print("== Presidencia /prensa (lector) ==")
st, ct, n, body = get("https://www.presidencia.gov.co/prensa/Paginas/default.aspx", proxy=True, timeout=60)
print(f"  {st} {n}b")
if n:
    print("   inicio:", txt(body)[:500])

print("== DANE portada (lector) ==")
st, ct, n, body = get("https://www.dane.gov.co", proxy=True, timeout=60)
print(f"  {st} {n}b")
if n:
    t = txt(body)
    print("   fechas:", re.findall(r"\d{2}/\d{2}/20\d\d|\d{1,2}\s+de\s+\w+\s+de\s+20\d\d", t)[:6])
    print("   inicio:", t[:500])

print("== UGPP ==")
st, ct, n, body = get("https://www.ugpp.gov.co", timeout=45)
print(f"  {st} {n}b")
if n:
    print("   ", txt(body)[:300])

print("== Supersociedades (lector) ==")
st, ct, n, body = get("https://www.supersociedades.gov.co", proxy=True, timeout=60)
print(f"  {st} {n}b")
if n:
    print("   ", txt(body)[:300])
