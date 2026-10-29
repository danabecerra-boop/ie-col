# -*- coding: utf-8 -*-
"""
Lee una fuente oficial desde el VPS, que tiene media internet bloqueada.

El radar revisa 9 fuentes y solo 4 responden desde 46.224.56.201: Ministerio del Trabajo no
resuelve DNS, DANE y Función Pública devuelven 403 por IP, Hacienda entra en un bucle de
redirecciones y las rutas .aspx de la DIAN ya no existen. El radar reportaba «0 novedades»
igual, que es la peor forma de estar ciego: parece que no pasó nada.

Este lector intenta el acceso directo y, si falla, pasa por un lector público (r.jina.ai),
que sí entrega el texto. El encabezado `Accept: text/plain` no es cosmético: sin él el lector
responde distinto y urllib falla donde curl pasa.

Uso:
    python3 scripts/leer_fuente.py --url https://www.dane.gov.co/
    python3 scripts/leer_fuente.py --url <url> --max 8000 --guardar /tmp/fuente.txt
"""
from __future__ import annotations

import argparse
import html as _html
import os
import re
import sys
import urllib.error
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")
LECTOR = "https://r.jina.ai/"
# El UA largo de Chrome hace que el lector responda 403; uno corto pasa. Medido 29-10-2026.
UA_LECTOR = "Mozilla/5.0"


def _limpiar(t):
    t = re.sub(r"<script.*?</script>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = _html.unescape(t)
    t = re.sub(r"[ \t\xa0]+", " ", t)
    return re.sub(r"\n{3,}", "\n\n", t).strip()


def bajar(url, timeout=45):
    """Devuelve (texto, via, error). via ∈ {'directo', 'lector', None}."""
    error = None
    try:
        rq = urllib.request.Request(url, headers={"User-Agent": UA,
                                                  "Accept-Language": "es-CO,es;q=0.9"})
        with urllib.request.urlopen(rq, timeout=timeout) as r:
            datos = r.read()
        texto = _limpiar(datos.decode("utf-8", "ignore"))
        if len(texto) > 500:
            return texto, "directo", None
        error = "texto muy corto (%d car.)" % len(texto)
    except urllib.error.HTTPError as e:
        error = "HTTP %d" % e.code
    except Exception as e:
        error = type(e).__name__

    # Segundo intento: el mismo documento servido por otra IP.
    #
    # Va por `curl` y no por urllib: medido el 29-10-2026, contra r.jina.ai el mismo pedido
    # devuelve 200 con curl y falla con urllib (HTTPError/URLError). No vale la pena
    # averiguar por qué cuando curl está en la caja y es lo que funciona.
    texto, err2 = _por_curl(LECTOR + url)
    if texto and len(texto) > 300:
        return texto, "lector", error
    return "", None, "%s · lector: %s" % (error, err2)


def _por_curl(url, timeout=90):
    """GET con curl. Devuelve (texto, error)."""
    import shutil
    import subprocess
    if not shutil.which("curl"):
        return "", "curl no está instalado"
    try:
        r = subprocess.run(["curl", "-sS", "-L", "--max-time", str(timeout),
                            "-A", UA_LECTOR, "-H", "Accept: text/plain", url],
                           capture_output=True, text=True, timeout=timeout + 15)
        if r.returncode != 0:
            return "", "curl exit %d" % r.returncode
        return r.stdout, None
    except Exception as e:
        return "", type(e).__name__


def main():
    ap = argparse.ArgumentParser(description="Lee una fuente oficial saltando bloqueos de IP")
    ap.add_argument("--url", required=True)
    ap.add_argument("--max", type=int, default=6000)
    ap.add_argument("--guardar")
    a = ap.parse_args()

    texto, via, error = bajar(a.url)
    if not texto:
        print("✗ no se pudo leer %s: %s" % (a.url, error))
        return 1

    if a.guardar:
        carpeta = os.path.dirname(a.guardar)
        if carpeta:
            os.makedirs(carpeta, exist_ok=True)
        open(a.guardar, "w", encoding="utf-8").write(texto)

    aviso = " (directo falló: %s)" % error if error else ""
    print("=== %s · vía %s%s · %d caracteres ===" % (a.url, via, aviso, len(texto)))
    print(texto[:a.max])
    if len(texto) > a.max:
        print("\n[... %d caracteres más; --max para ampliar]" % (len(texto) - a.max))
    return 0


if __name__ == "__main__":
    sys.exit(main())
