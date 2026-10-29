#!/usr/bin/env python3
"""Regenera data/corpus_iecol.json: el inventario de posts PUBLICADOS que usa el
gate de canibalizacion como referencia.

Por que existe: el guardian mandaba a ejecutar `python3 scripts/corpus.py --limite 700`
pero ese script nunca existio; el corpus se venia manteniendo a mano y por eso
envejecia. Un corpus viejo hace que el gate compare contra un inventario que ya no
es el real, y deje pasar temas que ya estan cubiertos.

Uso:
    python3 scripts/corpus.py            # todo lo publicado
    python3 scripts/corpus.py --limite 700

Escribe solo si la descarga fue completa: si WordPress falla a mitad de camino,
el corpus anterior queda intacto (mejor un corpus viejo que uno truncado).
"""
import argparse
import json
import os
import sys
import time

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, "scripts"))

DESTINO = os.path.join(HOME, "data", "corpus_iecol.json")
MAX_PAGINAS = 60


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0,
                    help="maximo de posts a incluir (0 = todos los publicados)")
    ap.add_argument("--dry-run", action="store_true", help="no escribe el archivo")
    args = ap.parse_args()

    import wp_publish as wp
    env = wp.load_env(os.path.join(HOME, ".env"))
    usuario = env.get("WP_USER", "")
    w = wp.WordPress(env.get("WP_SITE_URL"), usuario,
                     wp.normalize_password(usuario, env.get("WP_APP_PASSWORD", "")))

    entradas = []
    completo = False
    for pag in range(1, MAX_PAGINAS + 1):
        codigo, r = w._req(
            "GET",
            "/posts?status=publish&per_page=100&page=%d&_fields=id,slug,title,excerpt,date"
            % pag,
        )
        if codigo != 200 or not isinstance(r, list):
            print("ERROR en pagina %d: HTTP %s -> no se escribe el corpus" % (pag, codigo))
            return 2
        if not r:
            completo = True
            break
        for p in r:
            titulo = ((p.get("title") or {}).get("rendered") or "").strip()
            extracto = ((p.get("excerpt") or {}).get("rendered") or "").strip()
            # limpiar entidades y etiquetas del extracto
            extracto = _limpio(extracto)[:280]
            entradas.append({
                "id": p["id"],
                "slug": p.get("slug") or "",
                "titulo": _limpio(titulo),
                "extracto": extracto,
                "fecha": (p.get("date") or "")[:10],
            })
        if len(r) < 100:
            completo = True
            break
        time.sleep(0.3)   # no castigar la API

    if not completo:
        print("ERROR: se alcanzo el tope de %d paginas sin cerrar el inventario "
              "-> no se escribe" % MAX_PAGINAS)
        return 3
    if not entradas:
        print("ERROR: WordPress devolvio 0 publicados -> no se escribe")
        return 4

    if args.limite:
        entradas = entradas[: args.limite]

    print("publicados descargados: %d" % len(entradas))
    print("  mas reciente: %s" % max((e["fecha"] or "") for e in entradas))
    print("  mas antiguo : %s" % min((e["fecha"] or "9") for e in entradas))

    if args.dry_run:
        print("--dry-run: no se escribio nada")
        return 0

    tmp = DESTINO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(entradas, f, ensure_ascii=False, indent=1)
    os.replace(tmp, DESTINO)
    print("escrito: %s (%d bytes)" % (DESTINO, os.path.getsize(DESTINO)))
    return 0


def _limpio(s):
    import re
    s = re.sub(r"<[^>]+>", "", s or "")
    for a, b in (("&nbsp;", " "), ("&#8217;", "'"), ("&#8216;", "'"),
                 ("&#8220;", '"'), ("&#8221;", '"'), ("&#8211;", "-"),
                 ("&#8212;", "-"), ("&amp;", "&"), ("&quot;", '"'),
                 ("&#039;", "'"), ("&lt;", "<"), ("&gt;", ">")):
        s = s.replace(a, b)
    return " ".join(s.split())


if __name__ == "__main__":
    sys.exit(main())
