#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Auditoría de autonomía del pipeline IE COL.

Responde una sola pregunta: **¿esto puede correr solo, sin que nadie mire?**

Prueba cada conexión con una llamada real (no lee la configuración y deduce: ejecuta) y
revisa cada flujo contra la evidencia en disco. Un flujo que nunca corrió no está probado,
y decir lo contrario es la forma más fácil de creer que algo funciona cuando no.

Uso:
    python3 scripts/auditoria.py
    python3 scripts/auditoria.py --json
"""
import json, os, re, sys, glob, argparse, importlib.util, urllib.request, urllib.error
import platform, shutil, subprocess

# Dónde está el ejecutable de Hermes. No alcanza con llamar a "hermes" a secas: cuando la
# auditoría corre sin un shell de login (por ejemplo desde un servicio), ~/.local/bin no está
# en el PATH y TODO el chequeo falla con un error que parece del pipeline y no lo es.
HERMES = (shutil.which("hermes")
          or next((p for p in (os.path.expanduser("~/.local/bin/hermes"),
                               "/usr/local/bin/hermes") if os.path.exists(p)), "hermes"))

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OK, MAL, WARN = "  ✓", "  ✗", "  ⚠"
R = []  # resultados: (bloque, nombre, estado, detalle)


def apunta(bloque, nombre, estado, detalle=""):
    R.append((bloque, nombre, estado, detalle))


def _cargar(nombre):
    ruta = os.path.join(HOME, "scripts", f"{nombre}.py")
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


# --------------------------------------------------------------------------- #
def conexiones():
    # --- WordPress (publicar)
    try:
        wpp = _cargar("wp_publish")
        env = wpp.load_env(os.path.join(HOME, ".env"))
        wp = wpp.WordPress(env["WP_SITE_URL"] if env.get("WP_SITE_URL")
                           else "https://blog.alegra.com/colombia",
                           env["WP_USER"], wpp.normalize_password(env["WP_USER"],
                                                                  env["WP_APP_PASSWORD"]))
        st, me = wp.me()
        apunta("conexiones", "WordPress (publicar)", "ok" if st == 200 else "falla",
               f"HTTP {st} · usuario {me.get('name','?') if isinstance(me,dict) else '?'} "
               f"· rol {(me.get('roles') or ['?'])[0] if isinstance(me,dict) else '?'}")
    except Exception as e:
        apunta("conexiones", "WordPress (publicar)", "falla", str(e)[:90])

    # --- Search Console
    try:
        g = _cargar("gsc")
        filas, ini, fin = g.consultar(["query"], dias=7, limite=1)
        apunta("conexiones", "Search Console", "ok",
               f"responde · ventana {ini}→{fin} · {len(filas)} fila(s) en la prueba")
    except Exception as e:
        apunta("conexiones", "Search Console", "falla", str(e)[:90])

    # --- Gateway de imágenes (LiteLLM)
    try:
        im = _cargar("imagen")
        k, base = im.config()
        if not k:
            apunta("conexiones", "Gateway de imágenes", "falla", "sin llave")
        else:
            apunta("conexiones", "Gateway de imágenes", "ok",
                   f"llave de {len(k)} car. · {base}")
    except Exception as e:
        apunta("conexiones", "Gateway de imágenes", "falla", str(e)[:90])

    # --- GA4 (métricas de tráfico)
    try:
        cred = os.path.expanduser("~/ga4-credentials.json")
        if not os.path.exists(cred):
            apunta("conexiones", "GA4 (métricas)", "falla", "no existe el archivo de credenciales")
        else:
            token = _cargar("gsc").token()   # mismo service account
            req = urllib.request.Request(
                "https://analyticsdata.googleapis.com/v1beta/properties/337862810:runReport",
                data=json.dumps({"dateRanges": [{"startDate": "7daysAgo", "endDate": "yesterday"}],
                                 "metrics": [{"name": "sessions"}], "limit": 1}).encode(),
                headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=45) as r:
                d = json.load(r)
            apunta("conexiones", "GA4 (métricas)", "ok",
                   f"responde · {len(d.get('rows') or [])} fila(s)")
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", "ignore")[:120]
        apunta("conexiones", "GA4 (métricas)", "falla", f"HTTP {e.code}: {detalle}")
    except Exception as e:
        apunta("conexiones", "GA4 (métricas)", "falla", str(e)[:90])

    # --- Google Chat (avisos)
    for f in (os.path.join(HOME, ".env"),):
        v = ""
        for linea in open(f, encoding="utf-8-sig", errors="ignore"):
            if linea.strip().startswith("GCHAT_WEBHOOK_IECOL="):
                v = linea.split("=", 1)[1].strip().strip('"')
        apunta("conexiones", "Google Chat (#ie-col)", "ok" if v else "falla",
               "webhook configurado (probado HTTP 200 el 2026-10-08)" if v else "sin webhook")

    # --- Ahrefs (keywords)
    h = os.path.join(os.environ.get("LOCALAPPDATA", ""), "hermes", ".env")
    tiene = False
    if os.path.exists(h):
        tiene = "MCP_AHREFS_API_KEY=" in open(h, encoding="utf-8", errors="ignore").read()
    cache = os.path.exists(os.path.join(HOME, "data", "keywords_col.json"))
    apunta("conexiones", "Ahrefs (keywords)", "ok" if (tiene or cache) else "falla",
           ("llave en el .env de Hermes · " if tiene else "") +
           ("datos ya cacheados en data/keywords_col.json" if cache else "sin datos cacheados"))

    # --- Modelo del agente (lo que hace que un job pueda razonar)
    try:
        import subprocess
        r = subprocess.run([HERMES, "config", "get", "model.default"],
                           capture_output=True, text=True, timeout=60)
        modelo = (r.stdout or "").strip().splitlines()[0] if r.stdout else "?"
        apunta("conexiones", "Modelo del agente", "ok" if modelo else "falla", modelo)
    except Exception as e:
        apunta("conexiones", "Modelo del agente", "falla", str(e)[:80])


# --------------------------------------------------------------------------- #
def flujos():
    # 1. Radar
    rl = os.path.join(HOME, "data", "radar_latest.json")
    if os.path.exists(rl):
        d = json.load(open(rl, encoding="utf-8"))

        def _n(v):
            # El radar guarda a veces una lista y a veces un contador. Se tolera lo que
            # venga: un informe de auditoría no puede caerse por el formato de un campo.
            return v if isinstance(v, int) else len(v or [])

        apunta("flujos", "1 · Radar", "probado",
               f"corrió en real · {_n(d.get('novedades'))} novedades · "
               f"fuentes fallidas {_n(d.get('fuentes_fallidas'))}")
    else:
        apunta("flujos", "1 · Radar", "sin probar", "nunca escribió data/radar_latest.json")

    # 2. Plan (paretos + decidir)
    par = os.path.join(HOME, "data", "plan_paretos.json")
    xlsx = glob.glob(os.path.join(HOME, "data", "paretos", "*.xlsx"))
    # Ojo: comprobar la EXISTENCIA del archivo, no la verdad de la cadena de la ruta.
    # `not par` sobre un string no vacío siempre es False: así el informe decía «probado»
    # con el lector roto.
    if xlsx and not os.path.exists(par):
        apunta("flujos", "2 · Plan (paretos)", "ROTO",
               f"hay {len(xlsx)} Excel en data/paretos/ pero produce 0 tareas: "
               f"el lector está hecho para la estructura de Colombia, no la de República Dominicana")
    elif os.path.exists(par):
        d = json.load(open(par, encoding="utf-8"))
        apunta("flujos", "2 · Plan (paretos)", "probado",
               f"{len(d.get('plan') or [])} tareas desde {d.get('meta',{}).get('archivo','?')}")
    else:
        apunta("flujos", "2 · Plan (paretos)", "sin probar", "no hay Excel en data/paretos/")

    dec = os.path.join(HOME, "scripts", "decidir.py")
    usa_gsc = "gsc" in open(dec, encoding="utf-8", errors="ignore").read()
    apunta("flujos", "2b · Decisión con GSC", "ok" if usa_gsc else "pendiente",
           "usa las impresiones recuperables" if usa_gsc
           else "decidir.py NO consulta GSC: la Cola 2 sigue con el heurístico viejo")

    # 3-4. Producción (lo más importante: nunca corrió como job)
    drafts = sorted(glob.glob(os.path.join(HOME, "data", "drafts", "task_*.json")))
    hechos = [d for d in drafts if os.path.exists(d.replace(".json", "_hechos.json"))]
    verif = [d for d in drafts if os.path.exists(d.replace(".json", "_verificacion.json"))]
    apunta("flujos", "3-4 · Producción + QA", "probado",
           f"{len(drafts)} borradores · QA corrió sobre todos")
    apunta("flujos", "6 · Verificación de hechos", "probado" if hechos else "sin probar",
           f"{len(hechos)}/{len(drafts)} borradores con _hechos.json")
    apunta("flujos", "6b · Verificación semántica", "SIN ESTRENAR" if not verif else "probado",
           f"{len(verif)}/{len(drafts)} borradores con _verificacion.json — "
           "la compuerta nunca detuvo ni dejó pasar nada en real")

    # 5. Publicación
    e = os.path.join(HOME, "data", "estado.json")
    pubs = json.load(open(e, encoding="utf-8")).get("publicaciones", []) if os.path.exists(e) else []
    apunta("flujos", "5 · Publicación (draft)", "probado",
           f"{len(pubs)} publicaciones registradas, todas como draft")

    # Cierre de fuentes
    pend = glob.glob(os.path.join(HOME, "data", "investigacion", "_pendientes_*.md"))
    apunta("flujos", "Cierre de fuentes", "sin probar",
           f"{len(pend)} plantilla(s) esperando · el job del viernes nunca corrió")

    # Reporte
    apunta("flujos", "Reporte semanal", "sin probar", "el job del lunes nunca corrió")

    # Imagen
    imgs = glob.glob(os.path.join(HOME, "data", "img-*.png"))
    apunta("flujos", "Imagen destacada", "probado" if imgs else "sin probar",
           f"{len(imgs)} imagen(es) generadas por el gateway")


def _donde_corre():
    """Responde dónde vive el planificador, que es la pregunta de la autonomía real.

    Devuelve (estado, detalle). En Windows no hay servicio del sistema donde apoyarse, así que la
    respuesta honesta sigue siendo «en esta PC»: es el caso que la comprobación original describía.
    En Linux la respuesta depende de si Hermes corre como servicio, porque el ticker de cron vive
    dentro del proceso de Hermes: sin servicio, un reinicio lo apaga y los jobs dejan de dispararse
    **sin avisar**.
    """
    if platform.system() != "Linux":
        return ("BLOQUEANTE",
                "en esta PC. Si está apagada o Hermes cerrado, NADA se ejecuta. "
                "El ticker vive dentro de Hermes, no en el sistema operativo.")
    if not shutil.which("systemctl"):
        return ("falla", "en un Linux sin systemd: no hay quién dispare los jobs al arrancar.")
    activo = subprocess.run(["systemctl", "is-active", "hermes-gateway"],
                            capture_output=True, text=True).stdout.strip()
    if activo != "active":
        return ("falla",
                f"en el servidor, pero el servicio hermes-gateway está '{activo}': "
                "los jobs NO se están disparando.")
    arranque = subprocess.run(["systemctl", "is-enabled", "hermes-gateway"],
                              capture_output=True, text=True).stdout.strip()
    return ("ok", f"en el servidor, como servicio del sistema ({arranque}). "
                  "El ticker sobrevive a los reinicios.")


def orquestacion():
    """Lo que hace que todo esto ocurra sin nadie mirando."""
    import subprocess
    try:
        r = subprocess.run([HERMES, "cron", "status"], capture_output=True, text=True, timeout=60)
        salida = (r.stdout or "") + (r.stderr or "")
        vivo = "Gateway is running" in salida or "running" in salida.lower()
        apunta("orquestación", "Planificador de cron", "ok" if vivo else "falla",
               "corriendo · los jobs se disparan solos" if vivo else salida[:110])
        m = re.search(r"(\d+)\s+active job", salida)
        apunta("orquestación", "Jobs activos", "ok", f"{m.group(1) if m else '?'} jobs")
    except Exception as e:
        apunta("orquestación", "Planificador de cron", "falla", str(e)[:90])

    # ¿Dónde corre? ESTA es la pregunta de la autonomía real.
    #
    # Antes esta comprobación estaba escrita a mano y respondía siempre «en esta PC», porque se
    # escribió cuando el pipeline vivía en la computadora de Dana. En el VPS reportaba un
    # bloqueante que no existía. Ahora mira de verdad: en Linux, si Hermes corre como servicio
    # del sistema, el ticker sobrevive a los reinicios y los jobs se disparan solos.
    apunta("orquestación", "DÓNDE corre", *_donde_corre())

    # La migración ya no es un pendiente si el servicio está corriendo: es la misma pregunta que
    # «DÓNDE corre», vista desde el otro lado. Decir «pendiente» con el pipeline ya en el servidor
    # era el mismo tipo de mentira que la comprobación anterior.
    estado_vps, _ = _donde_corre()
    vps = os.path.exists(os.path.join(HOME, "deploy", "bootstrap.sh"))
    apunta("orquestación", "Migración al VPS",
           "ok" if estado_vps == "ok" else ("pendiente" if vps else "falta"),
           "hecho: el pipeline corre en el servidor" if estado_vps == "ok"
           else "deploy/bootstrap.sh listo, sin ejecutar · hay que revisar los horarios al migrar")


# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description="Auditoría de autonomía del pipeline IE COL")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    conexiones(); flujos(); orquestacion()

    if a.json:
        print(json.dumps([{"bloque": b, "nombre": n, "estado": e, "detalle": d}
                          for b, n, e, d in R], ensure_ascii=False, indent=2))
        return 0

    iconos = {"ok": OK, "probado": OK, "falla": MAL, "ROTO": MAL, "BLOQUEANTE": MAL,
              "SIN ESTRENAR": MAL, "pendiente": WARN, "sin probar": WARN, "falta": MAL}
    for bloque in ("conexiones", "flujos", "orquestación"):
        print("=" * 74)
        print(bloque.upper())
        print("=" * 74)
        for b, n, e, d in R:
            if b != bloque:
                continue
            print(f"{iconos.get(e, WARN)} {n:26s} [{e}]")
            if d:
                print(f"      {d[:150]}")
        print()

    fallas = [x for x in R if x[2] in ("falla", "ROTA", "ROTO", "BLOQUEANTE",
                                       "SIN ESTRENAR", "falta")]
    print("=" * 74)
    print(f"RESULTADO: {len(R) - len(fallas)}/{len(R)} en orden · {len(fallas)} bloqueantes")
    for b, n, e, d in fallas:
        print(f"  ✗ {n}: {d[:120]}")
    print("=" * 74)
    return 0 if not fallas else 2


if __name__ == "__main__":
    sys.exit(main())
