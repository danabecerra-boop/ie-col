#!/usr/bin/env python3
"""Guardia de las 8:30: garantiza que a esa hora ya haya algo publicado con la fecha del dia.

Por que existe: Dana pidio que por tardar a las 8:30 cada dia haya una pieza nueva con la fecha del
dia en el portal. El productor de la manana arranca a las 06:30 y publica cerca de las 07:15, asi
que normalmente esto ya se cumple. Esta guardia cubre los dias en que NO se cumplio: una corrida
que fallo, que se colgo, o un dia en que la pieza quedo en borrador por el semaforo.

Si falta la pieza, NO espera al horario siguiente: dispara al productor en el acto y avisa a
#ie-col. Si ya hay pieza del dia, no imprime nada — un job silencioso no manda mensaje.

Ojo con una sutileza que importa: un refresco NO cambia la fecha del post. Actualizar
`/regimen-simple-de-tributacion-en-colombia/` deja la fecha de julio. Para que el portal muestre la fecha del dia hace
falta un post NUEVO, y por eso esta guardia mira la fecha de publicacion, no la de modificacion.
"""
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp_publish as wp

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CO = timezone(timedelta(hours=-5))   # America/Bogota (UTC-5, sin horario de verano)
PRODUCTOR = "26b1d171403a"          # ie-col-producir
HERMES = os.path.expanduser("~/.local/bin/hermes")


def publicados_hoy(w):
    """Los posts publicados desde la medianoche de hoy (hora de Colombia)."""
    hoy = datetime.now(CO).replace(hour=0, minute=0, second=0, microsecond=0)
    desde = hoy.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    codigo, r = w._req("GET", f"/posts?status=publish&after={desde}&per_page=20&orderby=date&order=desc")
    if codigo != 200 or not isinstance(r, list):
        return None
    return r


def tocados_hoy(w):
    """Los posts MODIFICADOS hoy (aunque su fecha de publicación sea vieja).

    Red de seguridad. Desde el 15-10-2026 una actualización SÍ pone la fecha del día (decisión de
    Dana: «a los paretos se les deja la fecha del día que se actualiza»), así que un pareto ya
    aparece en `publicados_hoy`. Esto cubre el caso de una pieza que se tocó sin pasar por la
    aplicación de la fecha — una corrección a mano, o un cambio de portada. Sin esto, la guardia
    diría «no hubo trabajo» y dispararía una producción al pepe.
    """
    hoy = datetime.now(CO).replace(hour=0, minute=0, second=0, microsecond=0)
    desde = hoy.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    codigo, r = w._req("GET", f"/posts?status=publish&modified_after={desde}&per_page=20"
                              f"&orderby=modified&order=desc")
    if codigo != 200 or not isinstance(r, list):
        return None
    return r


def avisar(texto):
    try:
        import notificar
        env = wp.load_env(os.path.join(HOME, ".env"))
        notificar.enviar(texto, env, dry=False)
    except Exception as e:
        print(f"  (no se pudo avisar: {e})")


def main():
    revisar = "--revisar" in sys.argv
    env = wp.load_env(os.path.join(HOME, ".env"))
    usuario = env.get("WP_USER", "")
    w = wp.WordPress(env.get("WP_SITE_URL"), usuario,
                     wp.normalize_password(usuario, env.get("WP_APP_PASSWORD", "")))

    posts = publicados_hoy(w)
    tocados = tocados_hoy(w)
    if posts is None or tocados is None:
        print("  ⚠ no se pudo consultar WordPress; no se dispara nada a ciegas.")
        return 0

    hoy = datetime.now(CO).strftime("%Y-%m-%d")
    print(f"  hoy es {hoy} · {datetime.now(CO).strftime('%H:%M')} hora de Colombia")
    print(f"  artículos nuevos con fecha de hoy : {len(posts)}")
    for p in posts[:6]:
        print(f"    {p['date'][:16]}  {p['slug'][:52]}")
    print(f"  artículos actualizados hoy        : {len(tocados)}")
    for p in tocados[:6]:
        print(f"    {p['modified'][:16]}  {p['slug'][:52]}")

    if posts or tocados:
        if revisar:
            if posts:
                print(f"\n  ✓ hay pieza NUEVA con fecha del día ({len(posts)})")
            else:
                print(f"\n  ✓ el día se atendió con refrescos ({len(tocados)}) — la fecha del post")
                print("    no cambia al actualizar, así que no habrá artículo con fecha de hoy")
        return 0        # ya hubo trabajo: silencio, que es la buena noticia

    if revisar:
        print("\n  ⚠ NO hubo ninguna pieza hoy (ni nueva ni refrescada) — en producción esto")
        print("    dispararía al productor")
        return 0

    print(f"  ✗ a las {datetime.now(CO).strftime('%H:%M')} no hubo ninguna pieza publicada NI "
          f"actualizada con fecha {hoy}")

    # Se dispara al productor en el acto, sin esperar las 14:30.
    if os.path.exists(HERMES):
        r = subprocess.run([HERMES, "cron", "run", PRODUCTOR], capture_output=True, text=True,
                           timeout=120)
        salida = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
        ok = r.returncode == 0
        print(f"  {'✓' if ok else '✗'} productor disparado en el acto" + (f": {salida[-1][:90]}" if salida else ""))
    else:
        ok = False
        print(f"  ✗ no encontré el ejecutable de hermes en {HERMES}")

    avisar(f"*Sin pieza publicada a las 8:30*\n"
           f"A las {datetime.now(CO).strftime('%H:%M')} no había ningún artículo con fecha {hoy}.\n"
           + ("Se disparó al productor en el acto: la pieza sale en los próximos 40 minutos.\n"
              if ok else
              "⚠ No se pudo disparar al productor: hay que revisarlo a mano.\n")
           + "Si esto se repite varios días, la corrida de la mañana está fallando y hay que mirar "
             "por qué (el vigía avisa, pero conviene revisarlo).")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
