#!/usr/bin/env python3
"""Radar unico (pasada de las 11:00 del 12-11-2026) — Colombia."""
import fcntl
import json
import os

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")

CORRIDA = "2026-11-12T11:00:00-04:00"

fuentes = [
    {
        "nombre": "DIAN — Resoluciones", "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/normatividad/Paginas/Resoluciones.aspx",
        "detalle": ("Leida con navegador (la tabla es JS y por curl solo baja el armazon). 16 paginas, primera "
                    "fila: Resolucion 002119 del 11/11/2026 (horarios laborales flexibles en Villavicencio y Mitu), "
                    "luego 001421 del 10/11, 001409 del 04/11, 000034 del 03/11 y 015621 del 30/10. Identica a la "
                    "pasada de las 08:00: ninguna resolucion del 12/11."),
    },
    {
        "nombre": "DIAN — historico de comunicados", "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/Prensa/Paginas/HistoricoComunicadosPrensa.aspx",
        "detalle": ("Leido con navegador: el acordeon declara «Año: 2026 (194)» comunicados, el mismo conteo de las "
                    "05:00 y de las 08:00. Ningun comunicado nuevo en el tramo."),
    },
    {
        "nombre": "DIAN — Normograma", "grupo": "oficial", "peso": 10, "estado": "PARCIAL",
        "url": "https://normograma.dian.gov.co/dian/",
        "detalle": ("200 con 21.772 b, pero es un indice por materia sin listado fechado de lo ultimo publicado: no "
                    "permite afirmar ni negar un acto del 12/11. Se anota PARCIAL; el control real lo dan la tabla de "
                    "resoluciones y La Gaceta colombiana, que hoy no es alcanzable."),
    },
    {
        "nombre": "Ministerio de Hacienda y Credito Publico", "grupo": "oficial", "peso": 8, "estado": "PARCIAL",
        "url": "https://www.minhacienda.gov.co/noticias-ii-sem-2026",
        "detalle": ("La portada no se pudo leer en esta pasada (el lector devuelve SOURCE_NOT_AVAILABLE). La lista de "
                    "«Noticias II Sem 2026» renderiza una sola tarjeta, la del 04/11 sobre el presupuesto de "
                    "regalias: nada fechado el 11 ni el 12 de noviembre, pero el listado llega incompleto. PARCIAL, "
                    "no «sin novedad»."),
    },
    {
        "nombre": "Actualicese", "grupo": "prensa", "peso": 4, "estado": "OK",
        "url": "https://actualicese.com/feed/",
        "detalle": ("Feed 200 (554.662 b). La entrada mas reciente es del 11/11 a las 21:56 UTC (masterclass de IA "
                    "aplicada a la planeacion financiera 2027); debajo, «Comparativo de la Ley de Rescate Economico "
                    "2026» (11/11, 16:01 UTC), delitos tributarios (11/11) y sanciones del art. 640 (10/11). Ninguna "
                    "entrada del 12/11."),
    },
    {
        "nombre": "Supersociedades", "grupo": "oficial", "peso": 7, "estado": "OK",
        "url": "https://www.supersociedades.gov.co/",
        "detalle": ("Sede electronica 200: destacados con avisos de mantenimiento y el carrusel institucional, sin "
                    "nota fechada despues del 16/10 (la ultima sigue siendo «Grupos en Cifras 2025»). Sin novedad ni "
                    "acto normativo."),
    },
    {
        "nombre": "Presidencia de la Republica", "grupo": "oficial", "peso": 9, "estado": "OK",
        "url": "https://www.presidencia.gov.co/",
        "detalle": ("Esta pasada SI se pudo leer con navegador (la de las 05:00 y las 08:00 quedaron en captcha). "
                    "«Ultimas noticias» encabeza con tres piezas del 11 de noviembre: el pronunciamiento por el "
                    "asesinato del patrullero Quintero, el sometimiento de cinco integrantes de la Segunda "
                    "Marquetalia en Guainia y el comunicado por la Operacion Nehemias en Antioquia. Ninguna del 12/11 "
                    "y ninguna normativa (decretos no aparecen en portada)."),
    },
    {
        "nombre": "DANE", "grupo": "oficial", "peso": 6, "estado": "FALLIDA",
        "url": "https://www.dane.gov.co/",
        "detalle": ("403 por curl (83 b) y 403 tambien con navegador desde el VPS («Forbidden», "
                    "RequestId 1d38b204d60c9afc8ed53e094e712c0c); el lector devuelve http_error. FALLIDA: no se puede "
                    "afirmar nada sobre sus publicaciones de hoy."),
    },
    {
        "nombre": "Ministerio del Trabajo", "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.mintrabajo.gov.co",
        "detalle": ("El dominio no resuelve desde el VPS (curl: «Could not resolve host») y el lector lo rechaza por "
                    "«private or internal network address». FALLIDA. Es la fuente clave en salario minimo, jornada y "
                    "reforma laboral: su silencio no se puede leer como ausencia de novedad."),
    },
    {
        "nombre": "Diario Oficial (Imprenta Nacional de Colombia)", "grupo": "oficial", "peso": 10,
        "estado": "NO_VERIFICABLE",
        "url": "https://diariooficial.imprenta.gov.co/",
        "detalle": ("El dominio sigue sin resolver («Could not resolve host»). Hueco estructural: un decreto o una ley "
                    "sancionada hoy solo se detectaria por DIAN, MinHacienda o prensa."),
    },
]

descartadas = [
    {
        "fuente": "DIAN — resoluciones y comunicados",
        "titulo": "Sin acto nuevo: la 002119 del 11/11 sigue encabezando y los comunicados siguen en 194",
        "fecha": "2026-11-12", "peso": 10, "es_normativa": False,
        "motivo": ("Tabla leida con navegador y acordeon de comunicados con el mismo conteo de 194. Las resoluciones "
                   "de los ultimos dias son de horarios laborales internos y de contratacion, no de obligaciones "
                   "tributarias."),
    },
    {
        "fuente": "Actualicese",
        "titulo": "Sin entrada del 12/11; la mas nueva es la masterclass del 11/11",
        "fecha": "2026-11-12", "peso": 4, "es_normativa": False,
        "motivo": ("El feed no suma nada despues de las 21:56 UTC del 11/11. La Ley de Rescate Economico sigue siendo "
                   "el Proyecto de Ley 477 de 2026, radicado el 29/10 y en primer debate: no hay ley sancionada."),
    },
    {
        "fuente": "MinTrabajo / DANE / Diario Oficial / MinHacienda",
        "titulo": "Cuatro vias ciegas o parciales en la misma pasada",
        "fecha": "2026-11-12", "peso": 9, "es_normativa": False,
        "motivo": ("MinTrabajo sin DNS, DANE con 403 por curl y por navegador, el Diario Oficial sin resolver y "
                   "MinHacienda entregando una sola tarjeta del 04/11. Se declaran como tales: son huecos de "
                   "verificacion, no «sin novedad»."),
    },
]

data = {
    "estacion": "1 · Radar (radar unico de los tres mercados, pasada de las 11:00)",
    "pais": "CO",
    "corrida": CORRIDA,
    "ventana_desde": "2026-11-12T08:00:00-04:00",
    "ventana_hasta": "2026-11-12T11:00:00-04:00",
    "ventana_horas": 3,
    "ventana_motivo": "Pasada de las 11:00 del radar unico: cubre de las 08:00 a las 11:00 del 12-11.",
    "total_fuentes": 10,
    "fuentes_revisadas": 10,
    "fuentes_ok": 5,
    "fuentes_degradadas": 0,
    "fuentes_fallidas": 2,
    "fuentes_no_consultadas": 0,
    "fuentes_parciales": 2,
    "fuentes_no_verificables": 1,
    "novedades_registradas": 0,
    "novedades_conservadas": 0,
    "novedades_normativas_nuevas": 0,
    "novedades_descartadas": 3,
    "escalado": False,
    "escalado_motivo": ("Ningun acto normativo nuevo en Colombia entre las 08:00 y las 11:00 del 12-11. La DIAN no "
                        "publica resolucion (la 002119 del 11/11 sigue encabezando la tabla, leida con navegador) y "
                        "su historico de comunicados se mantiene en 194. Actualicese no suma nada despues del 11/11 "
                        "21:56 UTC y Supersociedades no pasa del 16/10. Presidencia, que llevaba tres pasadas en "
                        "captcha, hoy se leyo completa y no tiene nada del 12/11. MinTrabajo y DANE fallidas, el "
                        "Diario Oficial sin resolver y MinHacienda parcial: esas cuatro siguen siendo huecos. Cero "
                        "novedades, cero normativas: no se rearma plan ni se dispara produccion."),
    "fuentes_revisadas_detalle": fuentes,
    "novedades": [],
    "revisadas_y_descartadas": descartadas,
    "notas": [
        "Presidencia dejo de estar ciega: por navegador entrega «Ultimas noticias» con fechas. Conviene usarla asi en "
        "cada pasada, porque el curl trae el HTML sin el bloque de noticias.",
        "La tabla de resoluciones de la DIAN solo se lee con navegador; por curl y por el lector llega el armazon.",
        "Sigue el hueco estructural del Diario Oficial: ningun decreto de hoy se puede confirmar por fuente primaria.",
        "Vigilar el Proyecto de Ley 477 de 2026 (Rescate Economico): si se sanciona antes del 31 de diciembre cambia "
        "renta, IVA y patrimonio desde 2027. Ese dia hay que escalar.",
        "No se manda aviso a Dana: cero novedades, cero escalados.",
    ],
    "resumen": ("Tramo de 08:00 a 11:00 sin novedades en Colombia. La DIAN mantiene la Resolucion 002119 del 11/11 "
                "como ultimo acto y 194 comunicados de 2026; Actualicese no publica nada despues del 11/11 y "
                "Supersociedades sigue en su nota del 16/10. Presidencia se pudo leer completa por primera vez en el "
                "dia: sus tres ultimas piezas son del 11/11 y ninguna es normativa. MinTrabajo y DANE fallidas, "
                "Diario Oficial sin resolver y MinHacienda parcial. Cero novedades, cero normativas: no se escala."),
}

os.makedirs(os.path.dirname(LATEST), exist_ok=True)
with open(LATEST, "w", encoding="utf-8") as fh:
    json.dump(data, fh, ensure_ascii=False, indent=2)
    fh.write("\n")

with open(HIST, "a+", encoding="utf-8") as fh:
    fcntl.flock(fh, fcntl.LOCK_EX)
    fh.seek(0)
    ya = any(json.loads(l).get("corrida") == CORRIDA for l in fh if l.strip())
    if not ya:
        fh.write(json.dumps(data, ensure_ascii=False) + "\n")
    fcntl.flock(fh, fcntl.LOCK_UN)

print("CO ok:", CORRIDA, "novedades", len(data["novedades"]), "ya_estaba", ya)
