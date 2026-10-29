#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Estación 5 (paso 6) — Notificación a #ie-col.

Construye y envía el mensaje que avisa que una pieza quedó lista.
Por invariante del pipeline NUNCA se publica en `publish`: el resultado es
siempre un **borrador** que espera la aprobación de Dana en WordPress.

Uso:
    python3 scripts/notificar.py --task col-cola2-001            # muestra el mensaje
    python3 scripts/notificar.py --task col-cola2-001 --send     # lo envía a #ie-col
    python3 scripts/notificar.py --task col-cola2-001 --tipo error --detalle "..."

Variables de entorno:
    GCHAT_WEBHOOK_IECOL   webhook de Google Chat del canal #ie-col
"""
import json
import os
import time, os, sys, argparse, urllib.request, urllib.error
from datetime import datetime, timezone

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://blog.alegra.com/colombia"

SEMAFORO = {
    "VERDE":    ("🟢", "VERDE", "todos los controles pasaron"),
    "AMARILLO": ("🟡", "AMARILLO", "hay que revisar puntos importantes"),
    "ROJO":     ("🔴", "ROJO", "no se publica: falló un control crítico"),
}

def cargar_env():
    env = dict(os.environ)
    p = os.path.join(HOME, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip().strip('"').strip("'"))
    return env

def leer_json(rel):
    p = os.path.join(HOME, rel)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

# ------------------------------------------------------------------ mensaje

def mensaje(tarea, draft, qa, estado, tipo="ok", detalle=None):
    """Devuelve el texto exacto del aviso a #ie-col."""
    L = []
    if tipo == "error":
        L.append("🔴 *IE COL · Error en el pipeline*")
        L.append("")
        L.append(detalle or "Fallo sin detalle.")
        L.append("")
        L.append("_No se publicó nada. El borrador, si existía, sigue en `data/drafts/`._")
        return "\n".join(L)

    sem = (draft.get("semaforo") or "AMARILLO").upper()
    ico, nombre, nota = SEMAFORO.get(sem, SEMAFORO["AMARILLO"])
    accion = (draft.get("accion") or "").lower()
    # ── ¿el aviso dice la verdad sobre lo que pasó en WordPress? ──────────────────
    # Antes esto se decidía por la INTENCIÓN de la tarea (accion == "actualizar"),
    # así que una tarea de actualizar que terminó creando un BORRADOR nuevo se
    # anunciaba igual como «PUBLICADO — el contenido nuevo ya está en la URL de
    # siempre». Pasó el 22-10-2026 con la tarea col-cola2-021: el post vivo (231164)
    # quedó intacto y el nuevo (233617) quedó en draft, pero el canal dijo PUBLICADO.
    # Un aviso que afirma que algo se publicó cuando no se publicó es el peor error
    # posible en este pipeline: la owner deja de revisar porque cree que ya está.
    #
    # La verdad no está en la intención, está en lo que WordPress devolvió. Se lee de
    # estado.json, que es lo que escribe la publicación real.
    estado_wp = None
    registro_wp = {}
    if estado and estado.get("publicaciones"):
        for x in estado["publicaciones"]:
            if str(x.get("task_id")) == str(draft.get("tarea_id")):
                estado_wp = (x.get("estado") or "").lower()
                registro_wp = x
    pid_original = draft.get("wp_post_id") or (tarea or {}).get("wp_post_id")
    # Se aplicó al vivo SOLO si la tarea era de actualizar Y el resultado quedó publicado
    # sobre el post que ya existía. Cualquier otra combinación es un borrador.
    # Estados que escribe `wp_publish` cuando la escritura fue al post vivo. `cmd_aplicar`
    # registra "actualizado"; la rama de publicación normal registra "publish". Aceptar solo
    # uno de los dos hace que el aviso contradiga a WordPress en la mitad de los casos.
    APLICADO = ("publish", "actualizado", "actualizada", "aplicado")
    aplicado_vivo = (
        accion in ("actualizar", "actualiza", "refresh")
        and bool(pid_original)
        and estado_wp in APLICADO
    )
    # Cuarto estado, que faltaba: la tarea es ACTUALIZAR, hay post destino, y NO se aplico.
    # El 28-10-2026 el aviso de col-pareto-039 dijo «Borrador listo para su revisión» y enlazó
    # al editor del post 231921, que seguia con el texto de 2025. Dana entro, no vio cambios y
    # concluyo —con razón— que el agente no habia actualizado nada. El aviso tiene que decir
    # que hay una version nueva EN LOCAL esperando su OK, no que hay un borrador en WordPress.
    revision_pendiente = (
        accion in ("actualizar", "actualiza", "refresh")
        and bool(pid_original)
        and not aplicado_vivo
    )
    titulo = draft.get("h1") or tarea.get("titulo") or "(sin título)"
    slug = draft.get("slug") or tarea.get("slug") or ""
    # en una revisión el slug real lleva sufijo; se muestra el que quedó en WordPress
    if estado and estado.get("publicaciones"):
        ult = estado["publicaciones"][-1]
        if str(ult.get("task_id")) == str(draft.get("tarea_id")) and ult.get("slug"):
            slug = ult["slug"]
    if slug.startswith("http"):
        slug = slug.rstrip("/").split("/")[-1]
    pid = draft.get("wp_post_id") or tarea.get("wp_post_id")
    # Si la publicación ya ocurrió, el id real está en estado.json
    if estado and estado.get("publicaciones"):
        ult = estado["publicaciones"][-1]
        if str(ult.get("task_id")) == str(draft.get("tarea_id")):
            pid = ult.get("wp_post_id") or pid

    if aplicado_vivo:
        L.append(f"{ico} *IE COL · Artículo actualizado en vivo*")
    elif revision_pendiente:
        L.append("🟡 *IE COL · Actualización lista — NO aplicada todavía*")
    else:
        L.append(f"{ico} *IE COL · Borrador listo para su revisión*")
    L.append("")
    L.append(f"*{titulo}*")
    L.append(f"Slug: `{slug}`")
    if aplicado_vivo:
        L.append("Estado: *PUBLICADO* — el contenido nuevo ya está en la URL de siempre")
    elif revision_pendiente:
        L.append(f"Estado: *NO APLICADO* — el artículo vivo sigue igual. "
                 f"La versión nueva está en local esperando tu OK.")
    else:
        L.append("Estado: *DRAFT* — nada se publicó, la decisión final es suya")
    L.append(f"Semáforo QA: {ico} {nombre} — {nota}")

    # Rank Math: mostrar el estado REAL, nunca un número escrito a mano.
    score = draft.get("seo_score") or registro_wp.get("score_rankmath")
    veredicto_score = draft.get("seo_veredicto")
    MIN_RM = 82
    if score is None:
        L.append("Rank Math: 🟡 score aún no confirmado — se calcula al abrir el editor; "
                 "no se considera aprobado")
    elif float(score) >= MIN_RM:
        L.append(f"Rank Math: 🟢 score real *{score}/100* (mínimo {MIN_RM})")
    else:
        L.append(f"Rank Math: 🔴 score real *{score}/100* por debajo del mínimo {MIN_RM} "
                 f"— conviene abrirlo en el editor")

    # por qué este artículo
    if tarea:
        L.append("")
        L.append("_Por qué este artículo y no otro:_")
        L.append(f"· Cola: {tarea.get('cola') or tarea.get('accion')} · urgencia {tarea.get('urgencia','—')}")
        if tarea.get("sesiones_90d"):
            L.append(f"· {tarea['sesiones_90d']:,} sesiones en los últimos 90 días".replace(",", "."))
        for rz in (tarea.get("razones") or []):
            L.append(f"· {rz}")
        rd = tarea.get("redirect_301")
        if rd:
            L.append("")
            L.append(f"⚠️ *Requiere redirect 301* (no automático, coordinar con Dana):")
            L.append(f"{rd['de']}  →  {rd['a']}")

    # qué cambió
    if accion == "actualizar" and draft.get("cambios"):
        L.append("")
        L.append("_Qué cambió:_")
        for c in draft["cambios"]:
            L.append(f"· {c}")

    # QA
    if qa:
        c, i = qa.get("criticos", {}), qa.get("importantes", {})
        L.append("")
        L.append(f"_Control de calidad:_ {c.get('ok',0)}/{c.get('total',0)} críticos · "
                 f"{i.get('ok',0)}/{i.get('total',0)} importantes")
        for f in (qa.get("fallos_criticos") or [])[:4]:
            L.append(f"  🔴 {f}")
        for f in (qa.get("fallos_importantes") or [])[:4]:
            L.append(f"  🟡 {f}")

    # enlace
    L.append("")
    if aplicado_vivo:
        L.append(f"✅ *Actualización aplicada al artículo vivo, sin URL nueva.* "
                 f"El slug `{slug}` se conserva y la versión anterior queda en el "
                 f"historial de revisiones de WordPress, restaurable desde ahí. "
                 f"La fecha visible pasa a hoy, que es lo que se quiere en un refresco.")
        L.append("")
        if pid:
            L.append(f"*Editar:* {BASE}/wp-admin/post.php?post={pid}&action=edit")
    elif revision_pendiente:
        L.append("⚠️ *El enlace de abajo es el artículo VIEJO — nada se escribió en WordPress.*")
        L.append("")
        if pid:
            L.append(f"*Artículo publicado (sigue igual):* "
                     f"{BASE}/wp-admin/post.php?post={pid}&action=edit")
        L.append("")
        L.append(f"_Para aplicarla sobre la MISMA URL:_ "
                 f"`bin/py scripts/aplicar_revision.py --task {draft.get('tarea_id')} --ok`")
        L.append(f"_El slug `{slug}` y el estado publicado se conservan; hay respaldo previo._")
    elif pid:
        L.append(f"*Revise el borrador aquí:*")
        L.append(f"{BASE}/wp-admin/post.php?post={pid}&action=edit")
    else:
        L.append("_El borrador no llegó a WordPress: solo existe en local._")

    # Rank Math: se escribe por la ruta propia del plugin (no hay entrega manual).
    # Se lista lo que quedó para que Dana pueda verificarlo de un vistazo.
    rm = draft.get("rank_math") or {}
    titulo_seo = rm.get("titulo_seo") or draft.get("meta_title")
    meta_desc = rm.get("meta_descripcion") or draft.get("meta_description")
    focus = rm.get("focus_keyword") or draft.get("keyword_principal")
    if any((titulo_seo, meta_desc, focus)):
        L.append("")
        L.append("*SEO escrito en Rank Math (automático, nada que pegar a mano):*")
        if titulo_seo:
            L.append(f"Título SEO: {titulo_seo}")
        if meta_desc:
            L.append(f"Meta descripción: {meta_desc}")
        if focus:
            L.append(f"Focus keyword: {focus}")
        ubic = qa.get("ubicaciones_keyword") if qa else None
        if ubic:
            ok = sum(1 for k, v in ubic.items() if (v >= 1 if k.startswith("H2") else v))
            L.append(f"Keyword ubicada en {ok}/{len(ubic)} lugares estratégicos "
                     f"(título, párrafos, H2, meta título, meta descripción, slug)")
        if draft.get("faqs"):
            L.append(f"Schema: BlogPosting (primario) + FAQPage ({len(draft['faqs'])} preguntas)")

    if draft.get("tag_ids"):
        L.append("")
        L.append(f"Tags asignados (IDs): {', '.join(str(t) for t in draft['tag_ids'])}")

    L.append("")
    L.append(f"_{datetime.now(timezone.utc).astimezone().strftime('%d/%m/%Y %H:%M')} · "
             f"pipeline IE COL · tarea {draft.get('tarea_id') or '—'}_")
    return "\n".join(L)

# ------------------------------------------------------------------ envío

def post_vivo(pid):
    """(existe, estado) del post en WordPress. (False, None) si no se puede comprobar."""
    if not pid:
        return False, None
    try:
        import wp_publish as wp
        env = wp.load_env(os.path.join(HOME, ".env"))
        usuario = env.get("WP_USER", "")
        w = wp.WordPress(env.get("WP_SITE_URL"), usuario,
                         wp.normalize_password(usuario, env.get("WP_APP_PASSWORD", "")))
        codigo, d = w._req("GET", "/posts/%s?context=edit&_fields=id,status" % pid)
        if codigo == 404:
            return False, "no existe"
        if codigo != 200 or not isinstance(d, dict):
            return True, None          # no se puede comprobar: no se bloquea el aviso
        estado = d.get("status")
        return estado in ("draft", "publish", "pending", "future"), estado
    except Exception:
        return True, None


def _pid_del_texto(texto):
    """El id del post que anuncia el mensaje, si anuncia alguno."""
    import re as _re
    m = _re.search(r"[?&]post=(\d+)", texto or "")
    if m:
        return m.group(1)
    m = _re.search(r"\bpost\s+(\d{3,})\b", texto or "")
    return m.group(1) if m else None


def _es_aviso_operativo(texto):
    """Un error del pipeline no es contenido: no va al canal editorial."""
    t = (texto or "")
    return ("Error en el pipeline" in t
            or "No se publicó nada" in t
            or t.lstrip().startswith("🔴 ") and "IE COL" in t and "Error" in t)


def _registrar_operativo(texto):
    """Deja constancia sin mandar nada al canal."""
    import datetime as _dt
    ruta = os.path.join(HOME, "data", "avisos_internos.log")
    try:
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        sello = _dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(ruta, "a", encoding="utf-8") as f:
            f.write(f"\n===== {sello} =====\n{texto}\n")
    except Exception as e:
        print(f"  (no se pudo registrar el aviso interno: {e})")
    # ultimo aviso, para que el reporte semanal lo recoja
    try:
        ruta2 = os.path.join(HOME, "data", "pendientes_operativos.json")
        prev = []
        if os.path.exists(ruta2):
            prev = json.load(open(ruta2, encoding="utf-8")).get("avisos", [])
        prev.append({"cuando": _dt.datetime.now().isoformat(timespec="seconds"),
                     "texto": texto[:2000]})
        json.dump({"nota": "Errores operativos del pipeline. No se mandan al canal.",
                   "avisos": prev[-50:]},
                  open(ruta2, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"  (no se pudo anotar el pendiente: {e})")


def enviar(texto, env, dry=True):
    # El canal de #ie-col es editorial: solo articulos listos para revisar. Un error
    # del pipeline (canibalizacion, falta de corpus, QA) es trabajo interno y se
    # registra en disco. Antes cada bloqueo mandaba un «🔴 Error en el pipeline» que
    # la owner no podia accionar y que se confundia con el contenido.
    if _es_aviso_operativo(texto):
        if dry:
            print(texto)
            return False
        _registrar_operativo(texto)
        print("  aviso operativo registrado en data/avisos_internos.log (NO enviado al canal)")
        return False

    # Un aviso que anuncia un post inexistente es peor que no avisar: se abre el
    # enlace, WordPress dice "no encontrado" y no se sabe si el articulo se perdio.
    _pid = _pid_del_texto(texto)
    if _pid and not dry:
        _vivo, _estado = post_vivo(_pid)
        if not _vivo:
            print(f"  aviso NO enviado: el post {_pid} ya no existe en WordPress "
                  f"({_estado or 'no esta en draft/publish'})")
            return False

    # El relé (Apps Script o Worker) tiene prioridad: esta IP no puede hablar con el
    # webhook de Google Chat, pero sí con un intermediario propio.
    hook = (env.get("GCHAT_RELAY_URL") or env.get("GCHAT_WEBHOOK_IECOL") or "").strip()
    if dry or not hook:
        print(texto)
        if not hook:
            print("\n" + "─" * 70)
            print("(sin GCHAT_WEBHOOK_IECOL configurado — el mensaje NO se envió)")
        return False
    # REINTENTO Y COLA. Google responde 500/502 a este webhook cuando la petición sale de la
    # IP del VPS —medido el 29-10-2026: el mismo URL da 200 desde una conexión doméstica y
    # 500 desde 46.224.56.201—. Antes el aviso se perdía; ahora se reintenta con espera
    # creciente y, si el canal sigue caído, queda encolado en data/avisos_pendientes.jsonl
    # para el próximo envío que funcione. Un aviso descartado es un aviso que no existe.
    _entregar_pendientes(hook)
    ultimo = None
    for intento in range(3):
        ok, codigo, err = _post_chat(hook, texto)
        if ok:
            print(f"enviado a #ie-col · HTTP {codigo}")
            _vaciar_cola()
            return True
        ultimo = (codigo, err)
        print(f"  intento {intento+1}: HTTP {codigo} {err}")
        if codigo in (400, 403, 404):
            break          # el webhook está mal: reintentar no lo arregla
        time.sleep(4 * (intento + 1))

    _guardar_cola(texto)
    print(f"  ⚠ el canal falló ({ultimo}): aviso guardado en "
          f"data/avisos_pendientes.jsonl y se reintenta en el próximo envío")
    return False


def _ruta_cola():
    return os.path.join(HOME, "data", "avisos_pendientes.jsonl")


def _leer_cola():
    ruta = _ruta_cola()
    if not os.path.exists(ruta):
        return []
    out = []
    for linea in open(ruta, encoding="utf-8"):
        linea = linea.strip()
        if linea:
            try:
                out.append(json.loads(linea)["texto"])
            except Exception:
                pass
    return out


def _guardar_cola(texto):
    """Encola sin repetir: el mismo aviso dos veces en el canal es ruido.

    Pasó el 29-10-2026: el pipeline se reintentó tres veces por la compuerta de extensión y
    dejó tres copias del mismo «Artículo actualizado en vivo» en la cola.
    """
    ruta = _ruta_cola()
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    ya = {t.strip() for t in _leer_cola()}
    if texto.strip() in ya:
        print("  (el aviso ya estaba en cola: no se duplica)")
        return
    with open(ruta, "a", encoding="utf-8") as f:
        f.write(json.dumps({"texto": texto,
                            "cuando": datetime.now().isoformat(timespec="seconds")},
                           ensure_ascii=False) + "\n")


def _vaciar_cola():
    ruta = _ruta_cola()
    if os.path.exists(ruta):
        try:
            os.remove(ruta)
        except Exception:
            pass


def _post_chat(hook, texto):
    """(ok, código, error). Va por IPv6: la IPv4 de este VPS está bloqueada por Google.

    `curl -4` al mismo webhook devuelve 500 y `curl -6` devuelve 200 con el mensaje publicado.
    Por eso se elige la familia explícitamente y se cae a IPv4 solo si no hay ruta IPv6
    (para que esto siga funcionando si algún día cambia el host).
    """
    import shutil
    import subprocess

    if not shutil.which("curl"):
        return _post_chat_urllib(hook, texto)

    # Al relé se le manda el texto y, si existe, el webhook de destino. El Apps Script lo
    # reenvía tal cual; así el mismo relé sirve para varios espacios sin recompilarse.
    # OJO: ese campo extra SOLO va al relé. Google Chat rechaza el mensaje con HTTP 400
    # ("Unknown name webhook") si el cuerpo lleva campos que no conoce: el 29-10-2026 el
    # aviso de producción se perdió por esto cuando GCHAT_RELAY_URL no estaba configurado y
    # el post iba directo a chat.googleapis.com.
    _dest = (os.environ.get("GCHAT_DESTINO") or "").strip()
    _carga = {"text": texto}
    if _dest and "chat.googleapis.com" not in hook:
        _carga["webhook"] = _dest
    carga = json.dumps(_carga, ensure_ascii=False)
    for familia in ("-6", "-4"):
        try:
            r = subprocess.run(
                ["curl", familia, "-sS", "-m", "45", "-o", "-",
                 "-w", "\n__HTTP__%{http_code}", "-X", "POST", hook,
                 "-H", "Content-Type: application/json", "-d", carga],
                capture_output=True, text=True, timeout=60)
        except Exception as e:
            return False, None, type(e).__name__
        salida = r.stdout or ""
        codigo = None
        if "__HTTP__" in salida:
            cuerpo, _, cola = salida.rpartition("__HTTP__")
            try:
                codigo = int(cola.strip()[:3])
            except Exception:
                codigo = None
            cuerpo = cuerpo.strip()
        else:
            cuerpo = salida.strip()
        if r.returncode == 0 and codigo == 200:
            return True, 200, None
        if codigo and codigo not in (500, 502, 503, 504):
            # respuesta real del servidor: reintentar con otra familia no aporta
            return False, codigo, cuerpo[:150]
        ultimo = (codigo, (cuerpo or "curl exit %d" % r.returncode)[:150])

    return False, ultimo[0], ultimo[1] if ultimo else "sin respuesta"


def _post_chat_urllib(hook, texto):
    req = urllib.request.Request(
        hook, data=json.dumps({"text": texto}).encode(),
        headers={"Content-Type": "application/json; charset=UTF-8",
                 "User-Agent": "Mozilla/5.0"})
    try:
        r = urllib.request.urlopen(req, timeout=45)
        return True, r.status, None
    except urllib.error.HTTPError as e:
        return False, e.code, e.read()[:150].decode("utf-8", "ignore")
    except Exception as e:
        return False, None, type(e).__name__


def _entregar_pendientes(hook):
    """Intenta vaciar la cola antes de mandar el mensaje nuevo."""
    pendientes = _leer_cola()
    if not pendientes:
        return
    quedan = []
    for texto in pendientes:
        ok, _, _ = _post_chat(hook, texto)
        if ok:
            print("  ✓ aviso pendiente entregado")
        else:
            quedan.append(texto)
    if quedan:
        try:
            os.remove(_ruta_cola())
        except Exception:
            pass
        for t in quedan:
            _guardar_cola(t)
    else:
        _vaciar_cola()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", help="task_id o nombre de archivo del draft")
    ap.add_argument("--tipo", default="ok", choices=["ok", "error"])
    ap.add_argument("--detalle")
    ap.add_argument("--send", action="store_true", help="enviar de verdad a #ie-col")
    a = ap.parse_args()

    env = cargar_env()
    plan = leer_json("data/plan_editorial.json") or {}
    tareas = {t["task_id"]: t for t in plan.get("tareas", [])}

    draft = None
    if a.task:
        # El pipeline llama con el tarea_id ("col-pareto-046"), pero el archivo en disco es
        # "task_col-pareto-046.json". Antes se probaba una sola ruta y, al no encontrarlo,
        # draft quedaba vacio: el aviso salia como "Borrador listo" enlazando al post VIVO,
        # que es el articulo viejo. Dana abria el enlace, no veia cambios y concluia —con
        # razon— que el agente no habia hecho nada. Se prueban las rutas reales.
        nombres = [a.task]
        if not a.task.startswith("task_"):
            nombres.append("task_" + a.task)
        if a.task.startswith("task_"):
            nombres.append(a.task[5:])
        for n in nombres:
            draft = (leer_json(f"data/drafts/{n}.json")
                     or leer_json(f"data/revisiones/{n}.json"))
            if draft:
                break

    # la tarea del plan se busca por el tarea_id que trae el draft
    tid = (draft or {}).get("tarea_id") or a.task
    tarea = tareas.get(tid)

    qa = leer_json(f"data/drafts/{a.task}_qa.json") if a.task else None
    estado = leer_json("data/estado.json")

    texto = mensaje(tarea, draft or {}, qa, estado, a.tipo, a.detalle)
    enviar(texto, env, dry=not a.send)

if __name__ == "__main__":
    main()
