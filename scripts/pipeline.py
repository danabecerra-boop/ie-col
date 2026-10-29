#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pipeline IE COL — orquestador de las 5 estaciones.

Encadena los scripts que antes se corrían a mano, con las compuertas en su sitio.
Una estación que falla detiene el flujo y avisa; nunca se publica algo que no pasó
el control de calidad.

    python3 scripts/pipeline.py --decidir            # Estación 2: qué escribir
    python3 scripts/pipeline.py --tarea task_001     # Estaciones 4 y 5 sobre un borrador
    python3 scripts/pipeline.py --tarea task_001 --sin-publicar
    python3 scripts/pipeline.py --estado

Estación 1 (radar) y Estación 3 (redacción) las ejecuta el agente con las skills:
este orquestador cubre todo lo determinista entre medio.
"""
import argparse, importlib.util, json, os, subprocess, sys, time
from datetime import datetime

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(HOME, "scripts")


def log(estacion, msg):
    print(f"[{datetime.now():%H:%M:%S}] [{estacion:>10}] {msg}")


def cargar(nombre):
    """Carga un script hermano como módulo (no hay paquete instalado)."""
    ruta = os.path.join(SCRIPTS, f"{nombre}.py")
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def leer(rel, defecto=None):
    p = os.path.join(HOME, rel)
    if os.path.exists(p):
        return json.load(open(p, encoding="utf-8"))
    return defecto


# Acciones que significan «escribir en el post que ya existe», no «crear uno nuevo».
# El plan de paretos de SEO entrega intensidades distintas (ACTUALIZAR_SEO, OPTIMIZAR,
# REESCRIBIR, REVISAR) y todas ellas son actualizaciones: si alguna se queda fuera de esta
# lista, el pipeline cae por la rama de artículo nuevo y crea un `<slug>-revision` al lado
# del artículo que hay que defender. Es el bug del 15-10-2026 y del 22-10-2026.
ACCIONES_DE_ACTUALIZACION = ("actualizar", "actualiza", "refresh", "actualizar_seo",
                            "optimizar", "reescribir", "revisar", "consolidar")


# ---------------------------------------------------------------- estaciones

def estacion2():
    log("EST 2", "selección: leyendo sitemap, contenido del blog y GA4…")
    decidir = cargar("decidir")
    plan = decidir.decidir()
    r = plan["resumen"]
    log("EST 2", f"decisión: {r['crear']} CREAR · {r['actualizar']} ACTUALIZAR · "
                 f"{r['redirigir']} REDIRIGIR")
    for t in plan["tareas"][:3]:
        log("EST 2", f"  → [{t['urgencia']}] {t['accion']} {t.get('slug') or t.get('keyword_principal')}")
    if plan.get("fuentes_pendientes"):
        for f in plan["fuentes_pendientes"]:
            log("EST 2", f"  ⏳ pendiente: {f}")
    return plan


def estaciones_4_y_5(nombre, publicar=True, espera=45, hasta_qa=False):
    """Cierra el borrador, lo audita, lo publica como draft y avisa.

    `espera` existe por una razón medida: en este sitio una escritura puede leerse
    correcta al instante y ser revertida unos segundos después (autoguardado del
    editor abierto). Verificar en el acto no prueba nada; hay que verificar después.
    """
    ruta = os.path.join(HOME, "data", "drafts", f"{nombre}.json")
    if not os.path.exists(ruta):
        log("EST 3", f"✗ no existe el borrador {ruta}")
        return 1

    # --- COMPUERTA 0: CANIBALIZACIÓN -------------------------------------------------------
    # Va PRIMERO, antes del cierre, del QA y de los hechos, porque es la más barata y la más
    # decisiva: si el tema ya tiene dueño, nada de lo que venga después importa. Antes esta
    # compuerta estaba al final y el 22-10-2026 se pagó la corrida entera (QA, 30 hechos,
    # verificación semántica) para descubrir en el último paso que el artículo competía con
    # el 231164. Un gate que se descubre al final es un gate que ya gastó el dinero.
    #
    # La excepción es ACTUALIZAR con destino: ahí el artículo ES el post existente y no
    # compite consigo mismo.
    draft = json.load(open(ruta, encoding="utf-8"))
    _destino = draft.get("wp_post_id")
    _accion = str(draft.get("accion") or "").strip().lower()
    # Cualquier acción que NO sea CREAR y traiga destino es una actualización del post
    # existente: ACTUALIZAR, ACTUALIZAR_SEO, OPTIMIZAR, REESCRIBIR, REVISAR. Antes solo se
    # exceptuaban las tres variantes de «actualizar», así que una tarea de SEO/AEO con
    # `wp_post_id` se evaluaba como artículo nuevo y el gate la bloqueaba contra sí misma.
    # La compuerta de canibalizacion corre SIEMPRE, tambien en las actualizaciones.
    #
    # Antes decia: «si hay destino y la accion no es CREAR, no compite consigo mismo» y se
    # saltaba la compuerta entera. Eso es cierto para el post destino, pero falso para el resto
    # del blog: el 26-10-2026 la tarea col-pareto-022 pedia actualizar 228855 (retencion 2025)
    # mientras 23227 ya cubria «retencion en la fuente» con 63,6 puntos. Nadie lo vio, se pago
    # la investigacion, el QA y la verificacion, y quedo un borrador duplicado.
    #
    # Ahora se pasa `destino` y la compuerta excluye SOLO a ese post. Si otro articulo publicado
    # cubre el tema, bloquea y dice cual hay que actualizar en su lugar.
    canib = cargar("canibalizacion")
    _ver = canib.evaluar(draft.get("h1") or draft.get("titulo") or "",
                         draft.get("keyword_principal") or draft.get("focus_keyword") or "",
                         draft.get("slug") or "", destino=_destino)
    log("EST 0", f"canibalización: {_ver['veredicto'].upper()} — {_ver['motivo']}")
    if _ver["veredicto"] == "sin_corpus":
        log("EST 0", "✗ NO se escribe el post: no hay corpus publicado contra el cual validar.")
        draft["canibalizacion"] = _ver
        json.dump(draft, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        notificar = cargar("notificar")
        texto = notificar.mensaje(
            None, draft, {"semaforo": "ROJO", "criticos": {"ok": 0, "total": 0},
                          "importantes": {"ok": 0, "total": 0}, "fallos_criticos": [],
                          "fallos_importantes": []},
            leer("data/estado.json"), "error",
            "No se escribió el artículo porque falta el corpus de artículos publicados "
            "(`data/corpus_iecol.json`). Sin ese archivo el gate de canibalización no "
            "puede verificar si el tema ya tiene dueño.\n\nRegeneralo con:\n"
            "  `python3 scripts/corpus.py --limite 700`")
        notificar.enviar(texto, notificar.cargar_env(), dry=False)
        return 6
    if _ver["veredicto"] == "bloquear":
        _es_borrador = (_ver["competidores"][0].get("estado") == "draft") if _ver["competidores"] else False
        log("EST 0", "✗ NO se escribe: el tema ya está cubierto por "
                     + ("un BORRADOR pendiente." if _es_borrador
                        else "un artículo publicado."))
        for _c in _ver["competidores"][:3]:
            log("EST 0", f"   {_c['puntaje']:5.1f}  [{_c['id']}] {str(_c['titulo'])[:70]}")
        draft["canibalizacion"] = _ver
        json.dump(draft, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        notificar = cargar("notificar")
        texto = notificar.mensaje(
            None, draft, {"semaforo": "ROJO", "criticos": {"ok": 0, "total": 0},
                          "importantes": {"ok": 0, "total": 0}, "fallos_criticos": [],
                          "fallos_importantes": []},
            leer("data/estado.json"), "error",
            "El artículo NO se escribió porque canibaliza un tema ya publicado:\n"
            + "\n".join(f"· {_c['puntaje']} pts — [{_c['id']}] {_c['titulo']}"
                        for _c in _ver["competidores"][:4])
            + "\n\nLa tarea pide un tema que ya tiene dueño. Hay que actualizar "
              "ese post (el de la lista) o elegir otro ángulo. No crear una URL nueva.")
        notificar.enviar(texto, notificar.cargar_env(), dry=False)
        return 6
    draft["canibalizacion"] = _ver
    json.dump(draft, open(ruta, "w", encoding="utf-8"), ensure_ascii=False, indent=2)


    # --- EST 4a: remates que el productor suele olvidar
    log("EST 4", "cerrando el borrador (bloque related + schema FAQPage)…")
    cerrar = cargar("cerrar_draft")
    sys.argv = [sys.argv[0], "--task", nombre]
    cerrar.main()

    # --- EST 4b: control de calidad
    # El largo del articulo vivo se MIDE en WordPress antes de comparar. `palabras_original`
    # lo escribia el modelo a mano y lo inventaba: col-pareto-020 declaro 1.437 sobre un post
    # de 4.617 y el gate de "un refresh no puede recortar" comparaba contra una ficcion.
    log("EST 4", "control de calidad…")
    qa = cargar("qa")
    draft = json.load(open(ruta, encoding="utf-8"))
    _dest = draft.get("wp_post_id")
    if _dest:
        try:
            _mv = cargar("medir_vivo")
            _env_mv = _mv.cargar_env()
            _n, _st, _sl, _lk = _mv.medir(_env_mv, int(_dest))
            if draft.get("palabras_original") != _n:
                log("EST 4", f"largo del vivo medido: {_n} palabras "
                             f"(el borrador declaraba {draft.get('palabras_original')})")
                draft["palabras_original"] = _n
                json.dump(draft, open(ruta, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
        except Exception as _e:
            log("EST 4", f"⚠ no se pudo medir el post {_dest}: {_e}")
    informe = qa.revisar(draft)
    json.dump(informe, open(ruta.replace(".json", "_qa.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=2)
    c, i = informe["criticos"], informe["importantes"]
    log("EST 4", f"semáforo {informe['semaforo']} · críticos {c['ok']}/{c['total']} · "
                 f"importantes {i['ok']}/{i['total']}")
    for f in informe["fallos_criticos"]:
        log("EST 4", f"  🔴 {f}")
    for f in informe["fallos_importantes"]:
        log("EST 4", f"  🟡 {f}")

    # --- EST 6: verificación de HECHOS
    # La forma ya está validada; falta el dato. `qa.py` no distingue un 12 % (pensión del
    # empleador) de uno inventado, y una cifra falsa en un artículo fiscal hace más daño que veinte
    # errores de estilo. Aquí cada cifra se persigue contra los archivos fuente.
    log("EST 6", "verificando que cada cifra tenga fuente…")
    hechos = cargar("hechos")
    h_inf = hechos.revisar(draft, verbose=False)
    log("EST 6", f"afirmaciones {h_inf['total_afirmaciones']} · "
                 f"con respaldo {h_inf['respaldadas']} · "
                 f"SIN RESPALDO {h_inf['sin_respaldo']}")
    for a in h_inf["detalle_sin_respaldo"][:10]:
        log("EST 6", f"  ⚠ [{a['tipo']}] «{a['afirmacion']}»")
    if h_inf["sin_respaldo"] > 10:
        log("EST 6", f"  … y {h_inf['sin_respaldo'] - 10} más (ver "
                     f"data/drafts/{nombre}_hechos.json)")

    # Corte limpio entre lo que hace un script y lo que necesita criterio.
    # El agente toma el relevo acá: verifica contra la fuente primaria y escribe el veredicto.
    if hasta_qa:
        log("EST 6b", "⏸ acá termina lo determinista. Falta la capa semántica:")
        log("EST 6b", "  1. sigue prompts/verificacion-hechos.md sobre este borrador")
        log("EST 6b", f"  2. escribe data/drafts/{nombre}_verificacion.json")
        log("EST 6b", "  3. vuelve a correr sin --hasta-qa para publicar")
        if h_inf["sin_respaldo"]:
            log("EST 6b", f"  · y cierra las {h_inf['sin_respaldo']} afirmaciones sin fuente con "
                          f"`hechos.py --task {nombre} --plantilla`")
        return 0

    notificar = cargar("notificar")
    env = notificar.cargar_env()

    # --- COMPUERTA: un crítico fallado detiene la publicación
    if informe["semaforo"] == "ROJO":
        log("EST 5", "✗ NO se publica: falló un control crítico.")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  "El borrador no pasó el control de calidad:\n"
                                  + "\n".join(f"· {x}" for x in informe["fallos_criticos"]))
        notificar.enviar(texto, env, dry=False)
        return 2

    # --- COMPUERTA 2: una cifra sin fuente también detiene la publicación
    # Un número inventado no se ve a simple vista: hay que impedir que salga. La única
    # salida es autorizarlo de forma explícita y con motivo (`excepcion_hechos`), nunca
    # saltarse el control en silencio.
    if h_inf["sin_respaldo"] and not draft.get("excepcion_hechos"):
        log("EST 6", f"✗ NO se publica: {h_inf['sin_respaldo']} afirmaciones sin fuente.")
        log("EST 6", "  Cada una necesita la fuente que la respalde en data/regulatory-facts.md "
                     "o en data/investigacion/<tema>.md.")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  f"Verificación de hechos: {h_inf['sin_respaldo']} afirmaciones "
                                  f"sin respaldo en ninguna fuente.\n"
                                  + "\n".join(f"· [{a['tipo']}] {a['afirmacion']}"
                                              for a in h_inf["detalle_sin_respaldo"][:10]))
        notificar.enviar(texto, env, dry=False)
        return 3

    # --- COMPUERTA 3: el veredicto semántico (capa adversaria del agente)
    # La capa determinista persigue la cifra que no está en ninguna fuente. Esta persigue
    # lo que aquella no puede ver: la cifra correcta con la conclusión equivocada —el
    # caso de una obligación interpretada incorrectamente, donde el número estaba bien pero la lectura era errónea.
    ruta_ver = os.path.join(HOME, "data", "drafts", f"{nombre}_verificacion.json")
    if not os.path.exists(ruta_ver):
        log("EST 6b", "✗ NO se publica: falta la verificación semántica.")
        log("EST 6b", "  El agente debe seguir prompts/verificacion-hechos.md y escribir "
                      f"data/drafts/{nombre}_verificacion.json")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  "Falta la verificación semántica de hechos. "
                                  "Sigue prompts/verificacion-hechos.md y escribe "
                                  f"data/drafts/{nombre}_verificacion.json, después "
                                  "vuelve a correr el pipeline.")
        notificar.enviar(texto, env, dry=False)
        return 4

    try:
        ver = json.load(open(ruta_ver, encoding="utf-8"))
    except Exception as e:
        log("EST 6b", f"✗ el archivo de verificación no se pudo leer: {e}")
        return 4

    # --- COMPUERTA 3b: las citas existen LITERALMENTE en su fuente -------------------------
    # El 28-10-2026 el articulo de exogena salio VERDE con 12/12 "CONFIRMADO" y una de esas
    # afirmaciones invertia las reducciones del art. 651 (decia 10/50/70 cuando la ley dice
    # 10 para la subsanacion voluntaria antes del pliego, 50 antes de la notificacion y 70
    # dentro de los 2 meses siguientes). La verificacion semantica la "confirmo" con una cita
    # que el Estatuto Tributario no contiene: el modelo escribio una parafrasis que suena a
    # cita, no texto leido. Se paso la compuerta y el error llego al articulo publicado.
    #
    # Un veredicto VERDE solo vale si cada cita existe en la pagina que dice citar. Esto es
    # mecanico y no negociable: si la cita no esta, la fuente no respalda nada.
    try:
        _citas = importlib.import_module("citas")
        importlib.reload(_citas)
        _rc = _citas.verificar(ruta_ver)
        if not _rc["ok"]:
            log("EST 6b", f"✗ NO se publica: {len(_rc['problemas'])} citas no existen en su fuente.")
            for _p in _rc["problemas"][:8]:
                log("EST 6b", f"  · {_p[:150]}")
            log("EST 6b", "  Cita LITERAL: bin/py scripts/citas.py --fuente <URL> --grep \"<clave>\"")
            log("EST 6b", "  y copia la frase tal como aparece. Una parafrasis no es una cita.")
            _txt = ("Verificación de citas: {n} afirmaciones se apoyan en una cita que no "
                    "existe en la fuente que declaran.\n\n{m}\n\n"
                    "Para cada una: abre la fuente real con "
                    "`bin/py scripts/citas.py --fuente <URL> --grep \"<clave>\"`, copia la "
                    "frase LITERAL, y corrige el artículo si la fuente dice otra cosa. "
                    "Una cita que no está en la fuente es una cita inventada."
                    ).format(n=len(_rc["problemas"]),
                             m="\n".join("· " + p[:220] for p in _rc["problemas"][:8]))
            _t = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error", _txt)
            notificar.enviar(_t, env, dry=False)
            return 5
        log("EST 6b", f"citas literales: {len(_rc['detalle'])} de {len(_rc['detalle'])} "
                      f"existen en su fuente")
    except ImportError:
        log("EST 6b", "⚠ no se encontro scripts/citas.py: se omite la verificacion de citas")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  "Falta scripts/citas.py: la compuerta de citas no pudo "
                                  "correr. Sin ella un VERDE no garantiza nada.")
        notificar.enviar(texto, env, dry=False)
        return 5

    res = ver.get("resumen") or {}
    log("EST 6b", f"verificación semántica: {ver.get('veredicto')} · "
                  f"confirmadas {res.get('confirmadas', 0)} · matizadas {res.get('matizadas', 0)} · "
                  f"contradichas {res.get('contradichas', 0)} · "
                  f"no verificables {res.get('no_verificables', 0)}")

    if ver.get("veredicto") != "VERDE":
        pendientes = [a for a in ver.get("afirmaciones", [])
                      if a.get("veredicto") not in (None, "CONFIRMADO")]
        log("EST 6b", f"✗ NO se publica: hay {len(pendientes)} afirmaciones sin confirmar.")
        for a in pendientes[:8]:
            log("EST 6b", f"  ⚠ [{a.get('veredicto')}] {str(a.get('afirmacion'))[:74]}")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  f"Verificación semántica: "
                                  f"{ver.get('veredicto')}.\n"
                                  + "\n".join(f"· [{a.get('veredicto')}] {a.get('afirmacion')}"
                                              for a in pendientes[:8])
                                  + "\nCada una: reescribir la frase, corregir el dato, "
                                    "o quitar la afirmación.")
        notificar.enviar(texto, env, dry=False)
        return 4

    if not publicar:
        log("EST 5", "⏸ publicación omitida (--sin-publicar). El borrador quedó listo en local.")
        return 0

    # --- Red de seguridad: un ACTUALIZAR sin destino no puede seguir -----------------------
    # Si el modelo entrega `accion: actualizar` sin `wp_post_id`, antes el flujo caía por la
    # rama de artículo nuevo y creaba un `<slug>-revision`: dos URLs vivas compitiendo por la
    # misma keyword (pasó con el ISR el 22-10-2026). Un `actualizar` sin destino es un error
    # del borrador, no una licencia para inventar una URL.
    _accion_prev = str(draft.get("accion") or "").strip().lower()
    if _accion_prev in ACCIONES_DE_ACTUALIZACION and not draft.get("wp_post_id"):
        log("EST 5", "✗ el borrador dice ACTUALIZAR pero no trae wp_post_id — no se publica nada.")
        texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                  "El borrador pide ACTUALIZAR un artículo vivo pero no trae "
                                  "`wp_post_id`. Se detiene aquí: sin ese id el contenido "
                                  "terminaría en una URL nueva (`-revision`) al lado del "
                                  "artículo que hay que defender.")
        notificar.enviar(texto, env, dry=False)
        return 5

    # --- EST 5: decidir si se publica o queda como borrador ---------------------------------
    # La regla de oro sigue en pie: no se publica sin control. Lo que cambia es QUIEN aprueba
    # cuando el control YA pasó. Se llega acá solo con las tres compuertas en verde:
    #   1. QA sin fallos críticos          2. ninguna cifra sin fuente
    #   3. verificación semántica CONFIRMADO en todas las afirmaciones
    # A partir de ahí, el umbral del .env decide:
    #   IE_COL_AUTOPUBLICAR_HASTA = NUNCA     -> siempre borrador (interruptor de pánico)
    #   IE_COL_AUTOPUBLICAR_HASTA = VERDE     -> publica solo lo impecable; lo demás espera
    #   IE_COL_AUTOPUBLICAR_HASTA = AMARILLO  -> publica también lo que trae fallos menores
    # La decisión es de Dana (14-10-2026): quiere las piezas publicadas, no en borrador. El
    # umbral existe para que eso valga solo cuando la calidad lo permite, y para poder apagarlo
    # sin tocar una línea de código.
    RANGO = {"VERDE": 0, "AMARILLO": 1, "ROJO": 2}
    umbral = (env.get("IE_COL_AUTOPUBLICAR_HASTA") or "NUNCA").strip().upper()
    if umbral in RANGO and RANGO.get(informe["semaforo"], 9) <= RANGO[umbral]:
        estado = "publish"
        log("EST 5", f"→ se PUBLICA en vivo: el semáforo {informe['semaforo']} está dentro "
                     f"del umbral «{umbral}» y las tres compuertas pasaron.")
    else:
        estado = "draft"
        if umbral not in RANGO:
            log("EST 5", f"→ queda como BORRADOR: la autopublicación está apagada "
                         f"(IE_COL_AUTOPUBLICAR_HASTA={umbral}).")
        else:
            log("EST 5", f"→ queda como BORRADOR: semáforo {informe['semaforo']} supera "
                         f"el umbral «{umbral}». Hay algo que revisar antes de que salga.")

    # --- EST 5: ¿se crea un post nuevo, o se refresca uno que YA existe? ---------------------
    # Esto se pasó por alto y tuvo consecuencias el 15-10-2026: la tarea col-pareto-003 era
    # ACTUALIZAR `.../regimen-simple-de-tributacion-en-colombia/` (3.248 clics y posición 5.14 en el semestre), el
    # borrador lo declaraba bien (`accion: actualizar`, `wp_post_id: 227331`), y el paso de
    # publicación creó un post NUEVO con slug `-revision`. Resultado: dos URLs vivas compitiendo
    # por la misma keyword, la original intacta y el trabajo sin defender nada.
    #
    # El borrador manda: si dice «actualizar» y trae el id del post vivo, el contenido va AHÍ,
    # conservando su URL, su antigüedad y sus enlaces. Un post nuevo solo cuando la tarea CREA.
    accion = str(draft.get("accion") or "").strip().lower()
    destino = draft.get("wp_post_id")
    # ACTUALIZAR solo escribe en el post vivo si el semáforo alcanzó el umbral. Antes esta
    # rama no miraba `estado`, así que una actualización con ROJO (o con la autopublicación
    # en NUNCA) reemplazaba igual el artículo vivo: el umbral no protegía nada en las
    # actualizaciones, solo en los artículos nuevos. Si no alcanza, se deja la revisión
    # como borrador para que la owner la revise antes de que toque el vivo.
    # El semaforo NO decide si una actualizacion va a su URL o no: eso solo decide si un
    # articulo NUEVO puede publicarse solo. Una ACTUALIZAR con destino SIEMPRE escribe en
    # ese post, porque la alternativa (`slug-revision`) crea una segunda URL compitiendo
    # por la misma keyword, que es justo lo que hay que evitar. Con
    # IE_COL_AUTOPUBLICAR_HASTA=NUNCA `estado` nunca valia "publish" y toda actualizacion
    # caia al else: el 27-10-2026 col-pareto-035 dejo el 233667 al lado del 8842 vivo.
    if accion in ACCIONES_DE_ACTUALIZACION and destino:
        # ACTUALIZAR = escribir en SU URL, como CRI y DOM.
        #
        # Hasta el 29-10-2026 esta rama dejaba la pieza en data/revisiones/ esperando un
        # `aplicar_revision.py --ok` manual. El resultado fue el contrario del buscado: el
        # aviso enlazaba al post vivo con el contenido viejo, Dana abria el enlace, no veia
        # cambios y concluia —con razon— que el agente no habia actualizado nada.
        #
        # La escritura la hace `wp_publish.py --aplicar`, el mismo script de CRI y DOM:
        # respaldo JSON ANTES de tocar nada, y solo contenido, titulo, extracto y SEO. El
        # slug, el estado, el autor y la portada los manda el post de destino.
        if informe["semaforo"] == "ROJO":
            log("EST 5", f"ACTUALIZAR con QA ROJO: el post {destino} NO se toca. "
                         f"La revision queda local para revisar.")
            try:
                _rev = os.path.join(HOME, "data", "revisiones")
                os.makedirs(_rev, exist_ok=True)
                _base = os.path.join(_rev, str(draft.get("tarea_id") or nombre))
                json.dump(draft, open(_base + ".json", "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
                _html = draft.get("html") or ""
                _tit = draft.get("h1") or draft.get("titulo") or ""
                open(_base + ".html", "w", encoding="utf-8").write(
                    "<!doctype html><meta charset=\"utf-8\">"
                    f"<title>{_tit}</title>"
                    "<style>body{max-width:760px;margin:40px auto;font:17px/1.65 system-ui;"
                    "color:#1a1a1a;padding:0 20px}h2{margin-top:2em}table{border-collapse:collapse;"
                    "width:100%}td,th{border:1px solid #ddd;padding:8px}</style>"
                    f"<h1>{_tit}</h1>{_html}")
                draft["revision_local"] = {"post_destino": destino,
                                           "json": _base + ".json", "html": _base + ".html"}
                json.dump(draft, open(ruta, "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
                log("EST 5", f"  revision guardada: {_base}.html")
            except Exception as _e:
                log("EST 5", f"⚠ no se pudo guardar la revision local: {_e}")
            pid = destino
        else:
            log("EST 5", f"ACTUALIZAR: escribiendo en el post {destino} "
                         f"({draft.get('url_canonica') or 'URL existente'}), misma URL y "
                         f"mismo slug. Semáforo {informe['semaforo']}.")
            orden = [sys.executable, os.path.join(SCRIPTS, "wp_publish.py"),
                     "--draft", ruta, "--aplicar", str(destino)]
            r = subprocess.run(orden, capture_output=True, text=True,
                               cwd=HOME, env={**os.environ, "IE_COL_HOME": HOME})
            salida = (r.stdout or "") + (r.stderr or "")
            for linea in salida.strip().splitlines():
                log("EST 5", "  " + linea.strip())
            if r.returncode != 0:
                log("EST 5", f"✗ falló la aplicación al post {destino} (exit {r.returncode})")
                texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"),
                                          "error",
                                          f"La actualización del post {destino} falló "
                                          f"(exit {r.returncode}).\n{salida.strip()[-600:]}")
                notificar.enviar(texto, env, dry=False)
                return 1
            pid = destino
            # Copia de la pieza aplicada, como registro de qué se escribió y cuándo.
            try:
                _rev = os.path.join(HOME, "data", "revisiones")
                os.makedirs(_rev, exist_ok=True)
                _base = os.path.join(_rev, str(draft.get("tarea_id") or nombre))
                json.dump(draft, open(_base + ".json", "w", encoding="utf-8"),
                          ensure_ascii=False, indent=2)
            except Exception:
                pass
    elif accion in ACCIONES_DE_ACTUALIZACION:
        log("EST 5", "ACTUALIZAR sin destino: no se toca ningun post vivo.")
        return 5
    else:
        log("EST 5", f"escribiendo en WordPress como {estado}…")
        r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "wp_publish.py"),
                            "--draft", ruta, "--estado", estado], capture_output=True, text=True,
                           cwd=HOME, env={**os.environ, "IE_COL_HOME": HOME})
        salida = (r.stdout or "") + (r.stderr or "")
        for linea in salida.strip().splitlines():
            log("EST 5", "  " + linea.strip())
        if r.returncode != 0:
            log("EST 5", f"✗ falló la publicación (exit {r.returncode})")
            texto = notificar.mensaje(None, draft, informe, leer("data/estado.json"), "error",
                                      f"La publicación falló (exit {r.returncode}).\n"
                                      f"{salida.strip()[-500:]}")
            notificar.enviar(texto, env, dry=False)
            return 1

    # --- verificación CON RETARDO (lo aprendido a golpes)
    # Para ACTUALIZAR la revisión queda LOCAL (no se escribió nada en WordPress): no hay
    # nada que verificar ni puntuar en el sitio. Sin este guard, el pid se sobrescribía
    # con la última publicación de estado.json y la verificación comparaba el borrador
    # contra un post ajeno, mandando un aviso de error falso (medido el 28-10-2026).
    es_actualizacion = accion in ACCIONES_DE_ACTUALIZACION
    if es_actualizacion:
        pid = None
    else:
        estado = leer("data/estado.json", {})
        pubs = estado.get("publicaciones") or []
        pid = pubs[-1]["wp_post_id"] if pubs else None

    # --- SCORE DE RANK MATH: umbral >81, igual que CRI y DOM ---------------
    # El score lo calcula Rank Math en el editor; acá se LEE el que ya existe y se
    # revisan los criterios objetivos. No se aprueba un número que no existe: si
    # todavía no se calculó, el veredicto es «sin confirmar» y el aviso lo dice.
    if pid:
        try:
            sc = cargar("score_seo")
            import wp_publish as _wp
            _env = _wp.load_env(os.path.join(HOME, ".env"))
            _c = _wp.WordPress(_env["WP_SITE_URL"], _env["WP_USER"],
                               _wp.normalize_password(_env["WP_USER"],
                                                      _env["WP_APP_PASSWORD"]))
            r_sc = sc.evaluar(_c, pid, draft)
            draft["seo_score"] = r_sc["score"]
            draft["seo_veredicto"] = r_sc["veredicto"]
            icono = {"cumple": "🟢", "bloquea": "🔴", "sin_confirmar": "🟡"}[r_sc["veredicto"]]
            log("EST 7", f"{icono} score Rank Math: {r_sc['veredicto'].upper()} — "
                         f"{r_sc['score']} (mínimo {r_sc['score_minimo']})")
            for _m in r_sc["motivos"]:
                log("EST 7", f"   · {_m}")
            for _x in r_sc["criticos_fallados"][:4]:
                log("EST 7", f"   ✗ {_x}")
        except Exception as _e:
            log("EST 7", f"⚠ no se pudo evaluar el score: {_e}")

    if pid:
        log("EST 5", f"verificando de verdad en {espera}s "
                     f"(una escritura puede revertirse)...")
        time.sleep(espera)
        ver = cargar("verificar")
        rc = ver.revisar(pid, nombre)
        if rc != 0:
            log("EST 5", "⚠ la verificación diferida encontró discrepancias — "
                         "revisar antes de darlo por bueno")
            # El texto anterior decía «El post se publicó pero…» para un borrador, y
            # «No se publicó nada» en el mismo mensaje: se contradecía. Además, si la
            # discrepancia era un falso positivo del verificador (pasó con el slug y la
            # categoría del 233623), mandaba una alarma roja por un artículo perfecto.
            # Ahora el aviso dice el estado REAL del post y qué campos discrepan.
            estado_real = (estado.get("publicaciones") or [{}])[-1].get("estado", "draft")
            palabras = {"draft": "BORRADOR", "publish": "PUBLICADO",
                        "pending": "PENDIENTE", "future": "PROGRAMADO"}.get(
                            estado_real, estado_real.upper())
            texto = notificar.mensaje(None, draft, informe, estado, "error",
                                      f"El artículo quedó como *{palabras}* en WordPress "
                                      f"(post {pid}), pero la verificación diferida encontró "
                                      f"discrepancias entre el borrador local y lo guardado.\n"
                                      f"Detalle: `python3 scripts/verificar.py --post {pid} "
                                      f"--draft {nombre}`\n"
                                      f"Suele ser el autoguardado del editor abierto, un plugin "
                                      f"del sitio, o un falso positivo del comparador.")
            notificar.enviar(texto, env, dry=False)
            return 3

    # --- aviso de éxito
    log("EST 5", "avisando a #ie-col…")
    tarea = next((t for t in (leer("data/plan_editorial.json", {}) or {}).get("tareas", [])
                  if t["task_id"] == draft.get("tarea_id")), None)
    texto = notificar.mensaje(tarea, draft, informe, leer("data/estado.json"))
    notificar.enviar(texto, env, dry=False)
    log("EST 5", "✓ ciclo completo")
    return 0


def estado():
    plan = leer("data/plan_editorial.json", {}) or {}
    r = plan.get("resumen", {})
    print("=" * 70)
    print("ESTADO DEL PIPELINE IE COL")
    print("=" * 70)
    if plan:
        print(f"  Decisión vigente : {r.get('crear',0)} CREAR · {r.get('actualizar',0)} "
              f"ACTUALIZAR · {r.get('redirigir',0)} REDIRIGIR  ({plan.get('generado','')[:16]})")
    for etq, rel in [("Radar (Est 1)", "data/radar_latest.json"),
                     ("Plan (Est 2)", "data/plan_editorial.json"),
                     ("Estado (Est 5)", "data/estado.json")]:
        existe = os.path.exists(os.path.join(HOME, rel))
        print(f"  {etq:18s}: {'✓' if existe else '— sin generar'}")
    pubs = (leer("data/estado.json", {}) or {}).get("publicaciones") or []
    print(f"\n  Borradores publicados: {len(pubs)}")
    for p in pubs[-5:]:
        print(f"    {p.get('fecha','')[:16]}  post {p.get('wp_post_id')}  "
              f"{p.get('semaforo','')}  {p.get('slug','')}")
    # El estado de Search Console se leía de un texto fijo que decía «✗ (falta conectar)»
    # aunque GSC estuviera entregando datos (29-10-2026: 473 páginas medidas). Se mira el
    # archivo: si existe y es reciente, la fuente está viva.
    def _fresco(rel, dias=7):
        ruta = os.path.join(HOME, rel)
        return os.path.exists(ruta) and (time.time() - os.path.getmtime(ruta)) < dias * 86400

    gsc = "✓" if _fresco("data/gsc_por_url.json") else "— sin datos frescos"
    print(f"\n  Conexiones: WordPress ✓ · GA4 ✓ · Ahrefs ✓ · Google Chat ✓ · "
          f"Search Console {gsc}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--decidir", action="store_true", help="Estación 2")
    ap.add_argument("--tarea", help="nombre del borrador (sin .json) para las estaciones 4 y 5")
    ap.add_argument("--sin-publicar", action="store_true")
    ap.add_argument("--hasta-qa", action="store_true",
                    help="corre solo lo determinista (cerrar + QA + hechos) y se detiene: "
                         "deja el borrador listo para la verificación semántica del agente")
    ap.add_argument("--espera", type=int, default=45, help="segundos antes de verificar")
    ap.add_argument("--estado", action="store_true")
    a = ap.parse_args()

    if a.decidir:
        estacion2(); sys.exit(0)
    if a.tarea:
        sys.exit(estaciones_4_y_5(a.tarea, not a.sin_publicar, a.espera, a.hasta_qa))
    if a.estado:
        sys.exit(estado())
    ap.print_help()
