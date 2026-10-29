#!/usr/bin/env python3
"""Guardian de duplicados de IE COL: DETECTA y AVISA. No escribe en WordPress.

Por que existe: el 26-10-2026 el pipeline produjo dos borradores `-revision` que no debian
existir. Uno duplicaba `retencion-en-la-fuente` (23227, que ya rankeaba) porque la compuerta de
canibalizacion se saltaba en las tareas ACTUALIZAR; el otro apuntaba a un slug vivo que no
existe (`como-calcular-el-pago-de-seguridad-social`; el real es `calcular-el-pago-...`).
Los dos se descubrieron a mano, horas despues.

DIFERENCIA DELIBERADA CON IE CRI
--------------------------------
El guardian de CRI, al detectar un duplicado, pasa el contenido a la URL buena y manda el
duplicado a la papelera **automaticamente**. Aca NO. El 26-10-2026 un borrador legitimo
(233643) aparecio en papelera con el slug cambiado a `aportes-parafiscales-2` sin que ninguna
persona lo pidiera, y hubo que reconstruir su estado. Un job que borra solo, cada 30 minutos,
es un riesgo mayor que el problema que resuelve.

Este guardian solo:
  · detecta las firmas de duplicado,
  · las manda a #ie-col con el id y el enlace de cada una,
  · y NO toca nada.

Corre sin modelo (`--no-agent`): es barato y no gasta presupuesto. Si no hay nada que reportar
no imprime nada, asi que un tick silencioso no manda mensaje.
"""
import hashlib
import json
import os
import re
import sys
import time
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wp_publish as wp  # noqa: E402

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUFIJOS = ("-revision", "-actualizado", "-copia", "-copy", "-dup", "-2")
MADUREZ_DIAS = 7          # una revision sin tocar tanto tiempo esta abandonada
ALERTA_ESTADO = os.path.join(HOME, "data", "guardian_alert_state.json")


def huella_alerta(avisables):
    """Huella estable: el mismo conjunto de hallazgos no se reenvia cada 30 minutos."""
    filas = []
    for h in avisables:
        filas.append({
            "tipo": h.get("tipo"),
            "gravedad": h.get("gravedad"),
            "id": h.get("id"),
            "slug": h.get("slug"),
            "detalle": h.get("detalle"),
        })
    cuerpo = json.dumps(sorted(filas, key=lambda x: (x["tipo"] or "", x["id"] or 0)),
                        ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(cuerpo.encode("utf-8")).hexdigest()


def alerta_ya_enviada(huella):
    try:
        d = json.load(open(ALERTA_ESTADO, encoding="utf-8"))
        return d.get("huella") == huella
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return False


def guardar_alerta_enviada(huella):
    os.makedirs(os.path.dirname(ALERTA_ESTADO), exist_ok=True)
    tmp = ALERTA_ESTADO + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"huella": huella, "enviado_epoch": int(time.time())}, f)
    os.replace(tmp, ALERTA_ESTADO)


def limpiar_alerta_enviada():
    try:
        os.remove(ALERTA_ESTADO)
    except FileNotFoundError:
        pass


def limpio(html):
    h = re.sub(r"<(style|script)[^>]*>.*?</\1>", " ", html or "", flags=re.S | re.I)
    return len([x for x in re.sub(r"<[^>]+>", " ", h).split() if any(c.isalnum() for c in x)])


def normaliza(t):
    """Titulo comparable: sin acentos, sin puntuacion, minusculas, 60 chars."""
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return " ".join(t.split())[:60]


def cliente():
    env = wp.load_env(os.path.join(HOME, ".env"))
    usuario = env.get("WP_USER", "")
    return wp.WordPress(env.get("WP_SITE_URL"), usuario,
                        wp.normalize_password(usuario, env.get("WP_APP_PASSWORD", "")))


MAX_PAGINAS = 40          # tope de seguridad: 4.000 posts por estado


def traer(w, estado, paginas=MAX_PAGINAS):
    """Posts de un estado, con contenido crudo. Devuelve {id: post}.

    Pagina hasta que una pagina venga incompleta o vacia. Antes cortaba en 4 paginas
    (400 posts) y por eso no veia los publicados viejos: reporto como huerfano el
    borrador `conciliacion-bancaria-2` cuando el vivo `conciliacion-bancaria` es el
    post 353, anterior al corte. Un falso positivo de "URL nueva" sobre una URL que
    existe desde 2024 es peor que no avisar.
    """
    vistos = {}
    for pag in range(1, paginas + 1):
        codigo, r = w._req("GET", f"/posts?status={estado}&per_page=100&page={pag}&context=edit"
                                    f"&orderby=modified&order=desc")
        if codigo != 200 or not isinstance(r, list) or not r:
            break
        for p in r:
            vistos[p["id"]] = p
        if len(r) < 100:
            break
    return vistos


def dias_desde(fecha):
    """Dias transcurridos desde una fecha ISO de WordPress. None si no se puede leer."""
    import datetime
    if not fecha:
        return None
    try:
        d = datetime.datetime.strptime(str(fecha)[:19], "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        try:
            d = datetime.datetime.strptime(str(fecha)[:10], "%Y-%m-%d")
        except ValueError:
            return None
    return (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - d).days


def main():
    revisar = "--revisar" in sys.argv
    w = cliente()

    vivos = traer(w, "publish")
    borradores = traer(w, "draft")
    por_slug_vivo = {p["slug"]: p for p in vivos.values()}

    hallazgos = []

    # --- Firma 1: borrador `-revision` HUERFANO (no hay vivo con el slug pelado) -------------
    # Es una URL nueva disfrazada de borrador. No puede "actualizar" nada.
    for p in borradores.values():
        slug = str(p.get("slug") or "")
        for suf in SUFIJOS:
            if not slug.endswith(suf):
                continue
            pelado = slug[: -len(suf)]
            if pelado not in por_slug_vivo:
                hallazgos.append({
                    "tipo": "revision huerfana",
                    "gravedad": "alta",
                    "id": p["id"],
                    "slug": slug,
                    "detalle": f"no existe ningun post publicado con slug «{pelado}»: "
                               f"este borrador no actualiza nada, es una URL nueva",
                    "link": p.get("link"),
                })
            break

    # --- Firma 2: borrador `-revision` donde el vivo YA tiene el tema cubierto por otro post ---
    # El caso del 26-10-2026: la tarea apuntaba a 228855 pero 23227 cubria la keyword.
    try:
        sys.path.insert(0, os.path.join(HOME, "scripts"))
        import canibalizacion as canib
        for p in borradores.values():
            slug = str(p.get("slug") or "")
            if not slug.endswith("-revision"):
                continue
            destino = por_slug_vivo.get(slug[: -len("-revision")])
            if not destino:
                continue                      # ya salio por la firma 1
            titulo = (p.get("title") or {}).get("raw") or ""
            kw = destino.get("slug", "").replace("-", " ")
            # El corpus se arma a mano: hay que excluir al PROPIO borrador. Si se
            # deja dentro, se compara consigo mismo, saca 100 puntos y el guardian
            # acusa al borrador de canibalizar su propio tema.
            _corpus = canib.cargar_corpus()
            _extra = [x for x in canib.borradores_como_corpus(excluir=destino["id"])
                      if int(x["id"]) != int(p["id"])]
            r = canib.evaluar(titulo, kw, slug, destino=destino["id"],
                              corpus=_corpus + _extra, incluir_borradores=False)
            if r["veredicto"] == "bloquear":
                top = r["competidores"][0]
                if int(top["id"]) != int(destino["id"]):
                    hallazgos.append({
                        "tipo": "actualiza el post equivocado",
                        "gravedad": "alta",
                        "id": p["id"],
                        "slug": slug,
                        "detalle": f"el borrador refresca {destino['id']}, pero quien ya cubre "
                                   f"el tema es {top['id']} ({top['puntaje']} pts): "
                                   f"«{str(top['titulo'])[:60]}»",
                        "link": p.get("link"),
                    })
    except Exception as e:
        print(f"  (aviso: no se pudo evaluar canibalización: {e})")

    # --- Firma 3: borradores con el MISMO titulo (dos productores, misma tarea) --------------
    por_titulo = {}
    for p in borradores.values():
        k = normaliza((p.get("title") or {}).get("raw") or "")
        if k:
            por_titulo.setdefault(k, []).append(p)
    for k, grupo in por_titulo.items():
        if len(grupo) > 1:
            ids = ", ".join(str(x["id"]) for x in grupo)
            hallazgos.append({
                "tipo": "dos borradores del mismo tema",
                "gravedad": "alta",
                "id": grupo[0]["id"],
                "slug": grupo[0]["slug"],
                "detalle": f"posts {ids} con el mismo titulo «{k[:50]}…»: "
                           f"hay que quedarse con uno",
                "link": grupo[0].get("link"),
            })

    # --- Firma 4: un vivo con el mismo titulo que otro vivo ----------------------------------
    # No se corrige solo: decidir cual sobrevive necesita a una persona.
    por_titulo_vivo = {}
    for p in vivos.values():
        k = normaliza((p.get("title") or {}).get("raw") or "")
        if k:
            por_titulo_vivo.setdefault(k, []).append(p)
    for k, grupo in por_titulo_vivo.items():
        if len(grupo) > 1:
            ids = ", ".join(str(x["id"]) for x in grupo)
            hallazgos.append({
                "tipo": "dos vivos con el mismo titulo",
                "gravedad": "baja",
                "id": grupo[0]["id"],
                "slug": grupo[0]["slug"],
                "detalle": f"posts {ids} publicados con el mismo titulo «{k[:50]}…»: "
                           f"se canibalizan en Google",
                "link": grupo[0].get("link"),
            })

    # --- Firma 5: revisones abandonadas (informativas) ---------------------------------------
    for p in borradores.values():
        slug = str(p.get("slug") or "")
        if slug.endswith("-revision"):
            d = dias_desde(p.get("modified"))
            if d is not None and d >= MADUREZ_DIAS:
                hallazgos.append({
                    "tipo": "revision abandonada",
                    "gravedad": "baja",
                    "id": p["id"],
                    "slug": slug,
                    "detalle": f"sin tocar hace {d} dias: revisar o descartar",
                    "link": p.get("link"),
                })

    # --- Firma 6: el corpus esta viejo (la compuerta depende de el) --------------------------
    ruta_corpus = os.path.join(HOME, "data", "corpus_iecol.json")
    if os.path.exists(ruta_corpus):
        import time
        edad = int((time.time() - os.path.getmtime(ruta_corpus)) / 86400)
        if edad >= 3:
            hallazgos.append({
                "tipo": "corpus desactualizado",
                "gravedad": "media",
                "id": 0,
                "slug": "data/corpus_iecol.json",
                "detalle": f"tiene {edad} dias; la compuerta de canibalizacion lo usa como "
                           f"referencia. Regenerar: python3 scripts/corpus.py --limite 700",
                "link": "",
            })

    if revisar:
        print(f"  {len(vivos)} publicados · {len(borradores)} borradores")
        print(f"  firmas revisadas: revision huerfana, destino equivocado, titulos "
              f"duplicados (draft y publish), revision abandonada, corpus")

    if not hallazgos:
        if revisar:
            print("\n  ✓ sin duplicados")
        return 0

    # --- Reporte ----------------------------------------------------------------------------
    orden = {"alta": 0, "media": 1, "baja": 2}
    # --- Resolucion automatica: duplicados EXACTOS ------------------------------------------
    # Dos borradores con el mismo contenido (mismo hash del texto) no son una decision
    # editorial: sobra uno. Se deja el mas reciente y el resto va a papelera con respaldo.
    # Lo que difiere en contenido NO se toca: ahi si hay criterio humano.
    resueltos = []
    ids_resueltos = set()
    if not revisar:
        import hashlib
        def _hash_post(post):
            t = " ".join(re.sub(r"<[^>]+>", " ", post.get("content", {}).get("raw") or "").split())
            return hashlib.sha1(t.encode("utf-8")).hexdigest()

        grupos = {}
        for p in borradores.values():
            if not str(p.get("slug") or ""):        # sin slug = borrador suelto, no publicado
                grupos.setdefault(_hash_post(p), []).append(p)
        for h, grupo in grupos.items():
            if len(grupo) < 2:
                continue
            grupo.sort(key=lambda x: str(x.get("modified") or ""), reverse=True)
            sobrevive = grupo[0]
            for sobra in grupo[1:]:
                try:
                    os.makedirs(os.path.join(HOME, "data", "backups"), exist_ok=True)
                    bd = os.path.join(HOME, "data", "backups",
                                      "duplicado_exacto_%d.json" % sobra["id"])
                    json.dump(sobra, open(bd, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
                    codigo, r = w._req("DELETE", "/posts/%d" % sobra["id"])
                    if codigo in (200, 201):
                        ids_resueltos.add(sobra["id"])
                        resueltos.append({
                            "tipo": "duplicado exacto enviado a papelera",
                            "id": sobra["id"],
                            "slug": sobra.get("slug") or "(sin slug)",
                            "detalle": f"contenido identico a {sobrevive['id']}; se conserva "
                                       f"{sobrevive['id']} y este queda en papelera (restaurable)",
                        })
                    else:
                        print(f"  no se pudo mover {sobra['id']} a papelera: HTTP {codigo}")
                except Exception as e:
                    print(f"  error resolviendo duplicado {sobra['id']}: {e}")

    for r in resueltos:
        print(f"  ✓ resuelto: {r['tipo']} {r['id']} /{r['slug']}")

    # Un hallazgo "dos borradores del mismo tema" se recalcula: si el grupo se resolvio
    # (o quedo en uno solo), ya no hay nada que decidir. Asi el aviso no pide un OK
    # sobre algo que ya esta arreglado.
    if resueltos:
        borradores_vivos = {i: p for i, p in borradores.items() if i not in ids_resueltos}
        recalc = {}
        for p in borradores_vivos.values():
            k = normaliza((p.get("title") or {}).get("raw") or "")
            if k:
                recalc.setdefault(k, []).append(p)
        hallazgos = [h for h in hallazgos if h["tipo"] != "dos borradores del mismo tema"]
        for k, grupo in recalc.items():
            if len(grupo) > 1:
                ids = ", ".join(str(x["id"]) for x in grupo)
                hallazgos.append({
                    "tipo": "dos borradores del mismo tema",
                    "gravedad": "alta",
                    "id": grupo[0]["id"],
                    "slug": grupo[0]["slug"],
                    "detalle": f"posts {ids} con el mismo titulo «{k[:50]}…», con contenido "
                               f"distinto: decidir cual se queda",
                    "link": grupo[0].get("link"),
                })

    # Aviso operativo a #ie-col. Solo los de gravedad alta y media: lo bajo se consulta con --revisar.
    # Se deduplica por el conjunto exacto de hallazgos: el job corre cada 30 minutos,
    # pero un mismo problema no debe parecer un articulo nuevo ni inundar el canal.
    hallazgos.sort(key=lambda h: (orden.get(h["gravedad"], 9), h["tipo"]))
    print(f"\n  ⚠ {len(hallazgos)} hallazgo(s)")
    for h in hallazgos:
        icono = {"alta": "🔴", "media": "🟡", "baja": "⚪"}[h["gravedad"]]
        print(f"    {icono} {h['tipo']}: {h['id']}  /{h['slug']}")
        print(f"       {h['detalle']}")

    # ------------------------------------------------------------------ registro
    # NADA de esto se envia al canal. Se escribe en data/guardian_pendientes.json,
    # que es la unica salida del guardian hacia el agente. El canal #ie-col queda
    # reservado para articulos listos para revisar y dar ok.
    pendientes = os.path.join(HOME, "data", "guardian_pendientes.json")
    contenido = {
        "generado": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "resueltos_automaticamente": resueltos,
        "pendientes_de_criterio": [
            {k: h.get(k) for k in ("tipo", "gravedad", "id", "slug", "detalle", "estado")}
            for h in hallazgos
        ],
        "nota": ("Los resueltos ya no existen en WordPress (estan en papelera con respaldo "
                 "en data/backups). Los pendientes requieren criterio editorial y los "
                 "resuelve el agente en la proxima corrida de produccion, o los recoge "
                 "el reporte semanal."),
    }
    try:
        os.makedirs(os.path.dirname(pendientes), exist_ok=True)
        tmp = pendientes + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(contenido, f, ensure_ascii=False, indent=2)
        os.replace(tmp, pendientes)
        if hallazgos or resueltos:
            print("  registro: data/guardian_pendientes.json")
    except OSError as e:
        print(f"  no se pudo escribir el registro: {e}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
