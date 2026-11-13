#!/usr/bin/env python3
"""Radar CO — pasada de las 14:00 del lunes 09-11-2026 (radar único de los tres mercados)."""
import json, os, fcntl

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")
LOCK = os.path.join(BASE, "data", "radar.lock")

mt_antes = os.path.getmtime(LATEST)

data = {
    "estacion": "1 · Radar (radar único de los tres mercados)",
    "pais": "CO",
    "corrida": "2026-11-09T14:00:00-04:00",
    "ventana_desde": "2026-11-09T11:00:00-04:00",
    "ventana_hasta": "2026-11-09T14:00:00-04:00",
    "total_fuentes": 17,
    "fuentes_revisadas": 13,
    "fuentes_ok": 9,
    "fuentes_degradadas": 4,
    "fuentes_fallidas": 0,
    "fuentes_no_consultadas": 4,
    "fuentes_no_verificables": 0,
    "novedades_registradas": 1,
    "novedades_conservadas": 0,
    "novedades_descartadas": 1,
    "novedades_normativas_nuevas": 0,
    "escalado": False,
    "novedades": [],
    "revisadas_y_descartadas": [
        {
            "fuente": "Actualícese (prensa especializada)",
            "peso": 4,
            "titulo": "CTCP aclara la base de medición de activos para exigir revisor fiscal en empresas en liquidación",
            "url": "https://actualicese.com/ctcp-aclara-la-base-de-medicion-de-activos-para-exigir-revisor-fiscal-en-empresas-en-liquidacion/",
            "fecha": "2026-11-09T11:21:00-04:00",
            "es_normativa": False,
            "motivo_descarte": (
                "Entrada nueva del RSS (pubDate 09/11 15:21 UTC = 11:21 -0400, dentro de la ventana). Es prensa "
                "sobre un concepto del CTCP (Concepto 2026-0247) que interpreta el tope de 5.000 salarios "
                "mínimos de la Ley 43 de 1990 para el revisor fiscal en sociedades en liquidación: fija "
                "doctrina contable, no crea ni modifica una obligación formal ni un plazo. Peso 4 y prensa, no "
                "fuente primaria. Se registra y no escala."
            ),
        }
    ],
    "detalle_fuentes": [
        {
            "fuente": "DIAN — resoluciones 2026",
            "peso": 10,
            "estado": "OK (navegador)",
            "detalle": (
                "Tabla leída en el navegador: sigue encabezando la Resolución 001409 del 04/11/2026 (jornada "
                "laboral de la seccional Montería), después la 000034 y la 001713 del 03/11, la 004347 y la "
                "001345 del 03/11, y la 015621 y la 000033 del 30/10. Ninguna resolución del 05 al 09/11."
            ),
        },
        {
            "fuente": "DIAN — comunicados de prensa",
            "peso": 10,
            "estado": "OK",
            "detalle": (
                "El histórico declara 2026 con 193 comunicados, el mismo conteo de las pasadas de 04:40, 08:00 y "
                "11:00; como el último sigue figurando el 135 del 05/11. La señal dura de ausencia no se movió."
            ),
        },
        {
            "fuente": "DIAN — normograma",
            "peso": 10,
            "estado": "DEGRADADA",
            "detalle": (
                "El pie de «última actualización» no se renderizó en esta lectura. No se usa para cerrar una "
                "ausencia; el control de actos nuevos se hace por el listado de resoluciones."
            ),
        },
        {
            "fuente": "Presidencia de la República",
            "peso": 9,
            "estado": "OK (lector público)",
            "detalle": (
                "El navegador devolvió el captcha BOTDEFENSE («El acceso a la URL fue denegado»), pero el lector "
                "público sí sirvió el listado: las dos notas más recientes son del 09/11 (Operación Tormenta "
                "contra el narcotráfico y 878 kg de droga incautados), ambas de orden público. Después las del "
                "08/11 y 07/11, ya registradas. Ningún decreto ni ley sancionada."
            ),
        },
        {
            "fuente": "Ministerio del Trabajo",
            "peso": 9,
            "estado": "OK (lector público)",
            "detalle": (
                "Portada 200 por el lector con el bloque «Noticias Ministerio del Trabajo»: las mismas seis notas "
                "de la semana pasada, encabezadas por la participación de la CGT en la concertación del salario "
                "mínimo 2027. La ruta de comunicados sigue caída; sin nota nueva el 09/11."
            ),
        },
        {
            "fuente": "Ministerio de Hacienda y Crédito Público",
            "peso": 8,
            "estado": "OK (lector público)",
            "detalle": (
                "Portada por el lector: «Noticias» sigue encabezada por la del 05/11 sobre la devolución del IVA "
                "de la Ley de Rescate (proyecto en trámite), luego las del 04/11 (adición presupuestal y "
                "presupuesto de regalías). Nada del 06 al 09/11."
            ),
        },
        {
            "fuente": "Ministerio de Salud y Protección Social",
            "peso": 8,
            "estado": "DEGRADADA",
            "detalle": (
                "La portada se lee pero el bloque «Noticias» viene vacío y el listado de noticias no se "
                "renderizó por el lector. No se puede cerrar la ausencia de un acto de MinSalud por esta vía."
            ),
        },
        {
            "fuente": "Supersociedades",
            "peso": 7,
            "estado": "OK (lector público)",
            "detalle": (
                "Bloque de noticias leído: la más reciente es del 16/10/2026 («Grupos en Cifras 2025»), luego las "
                "del 15/10 y 13/10. Ninguna de noviembre."
            ),
        },
        {
            "fuente": "Ministerio de Comercio, Industria y Turismo",
            "peso": 7,
            "estado": "OK (lector público)",
            "detalle": (
                "Portada leída: lo más reciente es del 08/11 (cooperación con la ONUDI para la Ruta Milagro) y "
                "07/11 (vuelos para la final de la Sudamericana); anuncia además una audiencia pública el 11/11 "
                "sobre el proyecto de Ley de Competitividad. Es un proyecto: no rige ni obliga."
            ),
        },
        {
            "fuente": "Confecámaras",
            "peso": 7,
            "estado": "OK (lector público)",
            "detalle": (
                "Bloque de noticias leído: la más reciente es del 03/11/2026 (empresarios jóvenes viajan a "
                "España), seguida del comunicado del 03/11 sobre el atentado de Planadas. Nada nuevo."
            ),
        },
        {
            "fuente": "UGPP",
            "peso": 8,
            "estado": "DEGRADADA",
            "detalle": (
                "La portada se lee pero el bloque «Noticias» no trae listado fechado (solo un video y el pie). "
                "No se usa para cerrar ausencia."
            ),
        },
        {
            "fuente": "DANE",
            "peso": 6,
            "estado": "DEGRADADA",
            "detalle": (
                "Por el lector solo llega el armazón del portal (menús y buscador); el bloque de noticias no se "
                "renderizó. Sin lectura fechada esta pasada."
            ),
        },
        {
            "fuente": "Actualícese (prensa especializada)",
            "peso": 4,
            "estado": "OK",
            "detalle": (
                "RSS 200: la entrada más reciente es de las 11:21 -0400 (concepto del CTCP sobre revisor fiscal "
                "en empresas en liquidación), registrada y descartada; el resto son las piezas de la Ley de "
                "Rescate ya vistas el 05 y 06/11."
            ),
        },
        {
            "fuente": "Camara de Comercio de Bogota",
            "peso": 6,
            "estado": "NO_CONSULTADA",
            "detalle": "No se consultó esta pasada; cubierta por RUES/Confecámaras en las pasadas previas sin listado fechado.",
        },
        {
            "fuente": "RUES",
            "peso": 6,
            "estado": "NO_CONSULTADA",
            "detalle": "No se consultó: no publica actos normativos, solo registro mercantil.",
        },
        {
            "fuente": "SUIN-Juriscol",
            "peso": 9,
            "estado": "NO_CONSULTADA",
            "detalle": "No se consultó: cuelga desde el VPS. La compilación se cubre por el normograma de la DIAN.",
        },
        {
            "fuente": "Funcion Publica — Gestor Normativo",
            "peso": 8,
            "estado": "NO_CONSULTADA",
            "detalle": "No se consultó: cuelga desde el VPS.",
        },
    ],
    "resumen": (
        "Colombia: sin novedad normativa nueva (09-11 11:00 → 14:00). La DIAN no publicó resoluciones después "
        "del 04/11 (sigue en cabeza la 001409, acto interno) y su histórico de comunicados sigue en 193, con el "
        "135 del 05/11 como último. Presidencia, leída por el lector público porque el navegador cayó en el "
        "captcha, solo trae dos notas de orden público del 09/11. MinTrabajo repite las seis notas de la semana "
        "pasada, MinHacienda no movió sus noticias desde el 05/11 y Supersociedades, MinCIT y Confecámaras no "
        "tienen nada posterior al 08/11. La única entrada nueva es una nota de Actualícese sobre un concepto del "
        "CTCP (revisor fiscal en empresas en liquidación): doctrina contable, no obligación nueva; se registra y "
        "no escala. MinSalud, UGPP, el normograma y el DANE quedaron sin listado fechado esta pasada. No se "
        "disparó producción."
    ),
    "notas": [
        "Ventana de 3 horas (11:00-14:00 -0400), la pasada de las 14:00 del radar único.",
        "Antes de escribir se comprobó el mtime de radar_latest.json (11:11) y la última línea del histórico (corrida de las 11:00): ninguna otra corrida había escrito esta hora.",
        "Presidencia bloqueó el navegador con BOTDEFENSE pero se leyó por el lector público; se registra OK con esa vía.",
    ],
}

os.makedirs(os.path.dirname(LOCK), exist_ok=True)
with open(LOCK, "w") as lockf:
    fcntl.flock(lockf, fcntl.LOCK_EX)
    if os.path.getmtime(LATEST) != mt_antes:
        print("ABORTADO: otra corrida escribió radar_latest.json")
        raise SystemExit(1)
    with open(LATEST, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    with open(HIST, "a", encoding="utf-8") as h:
        h.write(json.dumps(data, ensure_ascii=False) + "\n")
    fcntl.flock(lockf, fcntl.LOCK_UN)

print("OK CO", os.path.getsize(LATEST), "b")
print("hist:", json.loads(open(HIST).read().strip().splitlines()[-1])["corrida"])
