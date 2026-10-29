#!/usr/bin/env python3
"""El largo del articulo vivo se MIDE en WordPress, no lo declara el productor.

`palabras_original` lo escribia el modelo a mano. En col-pareto-035 declaro 3.370 cuando
el post 8842 tiene 2.402: con ese numero inventado el QA comparaba contra una ficcion y
el gate de "un refresh no puede recortar" quedaba ciego. En col-cola1-001 declaro 1.923
sobre un articulo que iba a CREAR (no habia original que medir).

Aqui se mide de verdad: se lee el `wp_post_id` del borrador y se cuentan las palabras del
contenido vivo.
"""
import argparse
import base64
import json
import os
import re
import sys
import urllib.request

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def cargar_env():
    env = {}
    ruta = os.path.join(HOME, ".env")
    for linea in open(ruta, encoding="utf-8"):
        linea = linea.strip()
        if "=" in linea and not linea.startswith("#"):
            k, v = linea.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env


def contar(html: str) -> int:
    """Mismo criterio que qa.py: se quita el marcado y se parte por espacios.

    OJO: hay que descartar `<style>`, `<script>` y los comentarios de bloque ANTES de
    quitar etiquetas. Si no, el CSS en línea del sistema `ie-num` se cuenta como texto y
    el artículo vivo "mide" ~130 palabras que no existen. Medido el 29-10-2026: el post
    231156 con el artículo nuevo y su hoja de estilos midió 3.056 palabras por esta vía
    contra 2.927 reales, y la compuerta «un refresh no puede recortar» marcó ROJO un
    borrador que no había recortado nada. qa.py ya descarta el `<style>` (texto_plano);
    esto empareja las dos medidas.
    """
    h = re.sub(r"<!--.*?-->", " ", html or "", flags=re.S)
    h = re.sub(r"<style[^>]*>.*?</style>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<script[^>]*>.*?</script>", " ", h, flags=re.S | re.I)
    txt = re.sub(r"<[^>]+>", " ", h)
    txt = re.sub(r"&[a-z]+;", " ", txt)
    return len(txt.split())


def medir(env, post_id: int):
    base = (env.get("WP_SITE_URL") or env.get("WP_URL") or "").rstrip("/")
    user = env.get("WP_USER")
    app = env.get("WP_APP_PASSWORD")
    if not (base and user and app):
        raise RuntimeError("faltan WP_SITE_URL / WP_USER / WP_APP_PASSWORD en .env")
    tok = base64.b64encode(f"{user}:{app}".encode()).decode()
    req = urllib.request.Request(
        f"{base}/wp-json/wp/v2/posts/{post_id}?context=edit",
        headers={"Authorization": f"Basic {tok}", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        p = json.load(r)
    raw = p.get("content", {}).get("raw") or ""
    return contar(raw), p.get("status"), p.get("slug"), p.get("link")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", help="nombre del borrador (task_col-pareto-035)")
    ap.add_argument("--todas", action="store_true", help="recorrer todos los borradores")
    ap.add_argument("--dry", action="store_true", help="no escribir los json")
    a = ap.parse_args()

    env = cargar_env()
    carpeta = os.path.join(HOME, "data", "drafts")
    if a.todas:
        objetivos = [f for f in sorted(os.listdir(carpeta))
                     if f.startswith("task_") and f.endswith(".json")
                     and not f[:-5].endswith(("_qa", "_hechos", "_verificacion"))]
    elif a.task:
        objetivos = [a.task if a.task.endswith(".json") else a.task + ".json"]
    else:
        print("✗ falta --task o --todas")
        return 2

    print("%-32s %-8s %-9s %-9s %s" % ("borrador", "post", "declarado", "medido", "veredicto"))
    print("-" * 90)
    problemas = 0
    for nombre in objetivos:
        ruta = os.path.join(carpeta, nombre)
        if not os.path.exists(ruta):
            print("%-32s  (no existe)" % nombre)
            continue
        d = json.load(open(ruta, encoding="utf-8"))
        pid = d.get("wp_post_id")
        decl = d.get("palabras_original")
        if not pid:
            # Un CREAR no tiene original: el campo debe estar vacio, no inventado.
            ver = "CREAR (sin original)"
            if decl:
                ver = "⚠ declaro %s sin original" % decl
                problemas += 1
                if not a.dry:
                    d.pop("palabras_original", None)
                    json.dump(d, open(ruta, "w", encoding="utf-8"),
                              ensure_ascii=False, indent=2)
            print("%-32s %-8s %-9s %-9s %s" % (nombre[:-5], "-", decl or "-", "-", ver))
            continue
        try:
            medido, status, slug, _ = medir(env, pid)
        except Exception as e:
            print("%-32s %-8s  ERROR %s" % (nombre[:-5], pid, str(e)[:40]))
            problemas += 1
            continue
        if decl != medido:
            ver = "⚠ corregido" if not a.dry else "⚠ difiere"
            problemas += 1
            if not a.dry:
                d["palabras_original"] = medido
                json.dump(d, open(ruta, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
        else:
            ver = "ok"
        print("%-32s %-8s %-9s %-9s %s" % (nombre[:-5], pid, decl or "-", medido, ver))

    print()
    print("problemas: %d" % problemas)
    if a.dry and problemas:
        print("(correr sin --dry para corregir los json)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
