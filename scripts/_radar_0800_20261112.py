#!/usr/bin/env python3
"""Radar unico (pasada de las 08:00 del 12-11-2026) — Colombia."""
import fcntl
import json
import os

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")

CORRIDA = "2026-11-12T08:00:00-04:00"

fuentes = [
    {
        "nombre": "DIAN — Resoluciones", "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/normatividad/Paginas/Resoluciones.aspx",
        "detalle": ("Leida esta vez con navegador (la tabla es JS y por el lector solo baja el armazon). 11 filas: "
                    "la mas nueva sigue siendo la Resolucion 002119 del 11/11/2026 (horarios laborales flexibles "
                    "en la Seccional de Villavicencio), luego 001421 del 10/11, 001409 del 04/11, 000034 y 001713 "
                    "del 03/11 y 015621 del 30/10. Identica a la pasada de las 05:00."),
    },
    {
        "nombre": "DIAN — historico de comunicados", "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/Prensa/Paginas/HistoricoComunicadosPrensa.aspx",
        "detalle": ("Leido con navegador: el acordeon declara «Año: 2026 (194)» comunicados, exactamente el mismo "
                    "conteo de la pasada de las 04:30. Ningun comunicado nuevo en el tramo."),
    },
    {
        "nombre": "Ministerio de Hacienda y Credito Publico", "grupo": "oficial", "peso": 8, "estado": "OK",
        "url": "https://www.minhacienda.gov.co",
        "detalle": ("Portada por el lector (50.834 b). Las dos notas mas nuevas siguen siendo las del 11/11 ya "
                    "registradas: «Arranca la operacion de rescate economico: Gobierno y Congreso inician mesas "
                    "de trabajo sobre la Ley de Rescate» y «No hay opcion distinta al ajuste fiscal». Despues "
                    "vienen la propuesta de recorte de un punto del PIB, la adicion de $3,8 billones al PGN 2026 "
                    "y los bonos globales por USD 5.200 millones. Nada del 12/11."),
    },
    {
        "nombre": "Actualicese", "grupo": "prensa", "peso": 4, "estado": "OK",
        "url": "https://actualicese.com/feed/",
        "detalle": ("Feed 200 (554.662 b). Novedades del 11/11: «Comparativo de la Ley de Rescate Economico 2026» "
                    "(16:01 UTC) y una masterclass de IA aplicada a la planeacion financiera (21:56 UTC). La "
                    "primera es un simulador del Proyecto de Ley 477 de 2026 —el propio texto dice «texto "
                    "radicado el 29 de octubre de 2026»—, o sea proyecto, no ley vigente. Debajo: delitos "
                    "tributarios (11/11) y sanciones del art. 640 (10/11). Es prensa especializada, no fuente "
                    "primaria."),
    },
    {
        "nombre": "DANE", "grupo": "oficial", "peso": 6, "estado": "OK",
        "url": "https://www.dane.gov.co",
        "detalle": ("Portada por el lector (32.289 b; el acceso directo sigue en 403 desde el VPS). «Proximas "
                    "publicaciones»: SIPSA del 12 de noviembre y dos boletines del 13. Es agenda, no boletin "
                    "publicado: nada que registrar."),
    },
    {
        "nombre": "Supersociedades", "grupo": "oficial", "peso": 7, "estado": "OK",
        "url": "https://www.supersociedades.gov.co",
        "detalle": ("Por el lector (63.527 b). La nota mas reciente de su listado es «Grupos en Cifras 2025» del "
                    "16 de octubre, seguida de la del futbol profesional (15/10) y Manizales (13/10). Sin "
                    "novedad ni acto normativo."),
    },
    {
        "nombre": "Ministerio del Trabajo", "grupo": "oficial", "peso": 9, "estado": "DEGRADADA",
        "url": "https://www.mintrabajo.gov.co",
        "detalle": ("El lector devuelve 152.929 b de menu de navegacion, sin bloque «Noticias Ministerio del "
                    "Trabajo» ni fechas: la portada volvio a salir sin el listado. Se anota DEGRADADA, no «sin "
                    "novedad». Es la fuente clave en salario minimo, jornada y reforma laboral."),
    },
    {
        "nombre": "Presidencia de la Republica", "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.presidencia.gov.co",
        "detalle": ("El lector devuelve 73 b: captcha BOTDEFENSE, igual que a las 05:00. FALLIDA. Mientras siga "
                    "ciega, un decreto o una ley sancionada solo se detecta por prensa, por la DIAN o por el "
                    "normograma."),
    },
    {
        "nombre": "Diario Oficial (Imprenta Nacional de Colombia)", "grupo": "oficial", "peso": 10,
        "estado": "NO_VERIFICABLE",
        "url": "https://diariooficial.imprenta.gov.co/",
        "detalle": ("El dominio no resuelve ni por el lector («Domain could not be resolved», 422). Es un hueco "
                    "estructural: la publicacion de decretos y leyes no se puede cerrar por esta via desde el "
                    "VPS y se sostiene con DIAN, MinHacienda y prensa."),
    },
]

novedades = [
    {
        "fuente": "Actualicese",
        "titulo": "Comparativo de la Ley de Rescate Economico 2026 (simulador del Proyecto de Ley 477 de 2026)",
        "url": "https://actualicese.com/simulador-comparativo-ley-rescate-economico-2026/",
        "fecha": "2026-11-11",
        "peso": 4,
        "es_normativa": False,
        "es_obligacion": False,
        "motivo": ("Entrada nueva del feed (11/11 16:01 UTC). Compara las reglas tributarias vigentes con las del "
                   "proyecto y simula renta de personas y empresas, aportes a salud, patrimonio e IVA. El propio "
                   "articulo se presenta como «Proyecto de Ley 477 de 2026 — texto radicado el 29 de octubre de "
                   "2026»: no hay ley sancionada. Se registra como senal de que el proyecto sigue vivo en el "
                   "debate, no como cambio de obligaciones."),
    },
]

descartadas = [
    {
        "fuente": "DIAN — Resoluciones y comunicados",
        "titulo": "Sin resolucion nueva: la 002119 del 11/11 sigue encabezando la tabla y los comunicados siguen en 194",
        "fecha": "2026-11-12", "peso": 10, "es_normativa": False,
        "motivo": ("Tabla leida con navegador (11 filas, la de arriba es la 002119) y acordeon de comunicados con "
                   "«Año: 2026 (194)», el mismo conteo de las 04:30. Las resoluciones de los ultimos dias son de "
                   "horarios laborales internos, no de obligaciones tributarias."),
    },
    {
        "fuente": "MinHacienda / DANE / Supersociedades",
        "titulo": "Sin documento nuevo; la Ley de Rescate sigue siendo proyecto en el Congreso",
        "fecha": "2026-11-12", "peso": 8, "es_normativa": False,
        "motivo": ("MinHacienda conserva los dos documentos del 11/11 y sus notas hablan de mesas de trabajo y "
                   "del primer debate: el proyecto esta radicado y en tramite, no sancionado. DANE solo muestra "
                   "calendario y Supersociedades su nota del 16/10."),
    },
    {
        "fuente": "Actualicese — masterclass",
        "titulo": "Masterclass de IA aplicada a la planeacion financiera 2027",
        "fecha": "2026-11-11", "peso": 4, "es_normativa": False,
        "motivo": "Contenido de formacion del propio medio, sin relacion con una norma ni con una obligacion.",
    },
    {
        "fuente": "MinTrabajo / Presidencia / Diario Oficial",
        "titulo": "Las tres vias ciegas siguen ciegas",
        "fecha": "2026-11-12", "peso": 9, "es_normativa": False,
        "motivo": ("MinTrabajo DEGRADADA (menu sin noticias, 152.929 b), Presidencia FALLIDA (captcha, 73 b) y el "
                   "dominio del Diario Oficial no resuelve. Se declaran como tales: no son «sin novedad»."),
    },
]

d = {
    "estacion": "1 · Radar (Colombia)",
    "pais": "CO",
    "corrida": CORRIDA,
    "ventana_desde": "2026-11-12T05:00:00-04:00",
    "ventana_hasta": "2026-11-12T08:00:00-04:00",
    "ventana_motivo": "Pasada de las 08:00 del radar unico: cubre de las 05:00 a las 08:00 del 12-11.",
    "total_fuentes": 9,
    "fuentes_revisadas": 9,
    "fuentes_ok": 6,
    "fuentes_degradadas": 1,
    "fuentes_fallidas": 1,
    "fuentes_no_consultadas": 8,
    "fuentes_no_verificables": 1,
    "novedades_registradas": len(novedades),
    "novedades_conservadas": len(novedades),
    "novedades_descartadas": len(descartadas),
    "novedades_normativas_nuevas": 0,
    "escalado": False,
    "escalado_motivo": ("Ningun acto normativo nuevo en Colombia entre las 05:00 y las 08:00 del 12-11. La DIAN "
                        "sigue con la Resolucion 002119 del 11/11 encabezando la tabla y con 194 comunicados de "
                        "2026, MinHacienda no suma nada despues de sus dos notas del 11/11, DANE solo publica "
                        "calendario y Supersociedades sigue en su nota del 16/10. La unica novedad es de prensa "
                        "especializada: el simulador de Actualicese sobre el Proyecto de Ley 477 de 2026, que "
                        "sigue siendo proyecto radicado el 29/10, no ley sancionada. MinTrabajo, Presidencia y el "
                        "Diario Oficial siguen ciegos y se declaran asi. No se rearma plan ni se dispara "
                        "produccion."),
    "fuentes_revisadas_detalle": fuentes,
    "novedades": novedades,
    "revisadas_y_descartadas": descartadas,
    "notas": [
        ("La tabla de resoluciones de la DIAN se leyo con navegador porque el lector, incluso pidiendo HTML, "
         "devolvio esta vez solo el armazon (67.976 b sin filas). Con navegador salen las 11 filas reales."),
        ("Vigilar el Proyecto de Ley 477 de 2026 (Rescate Economico): sigue en primer debate y la prensa del dia "
         "lo trata como proyecto. Si se sanciona antes del 31 de diciembre cambia renta, IVA y patrimonio desde "
         "2027: ese dia hay que escalar."),
        ("Actualicese publico dos entradas del 11/11 que la pasada de las 05:00 no registro (dijo que su nota "
         "mas reciente era del 30/10): el feed parece servirse con cache. Se registran ahora."),
        ("No se manda aviso a Dana: cero novedades normativas, cero escalados."),
    ],
    "resumen": ("Tramo de 05:00 a 08:00 sin novedades normativas en Colombia. La DIAN no publica resolucion "
                "(la 002119 del 11/11 sigue encabezando la tabla, leida con navegador) y su historico de "
                "comunicados se mantiene en 194 entradas de 2026. MinHacienda conserva sus dos notas del 11/11 "
                "sobre las mesas de trabajo de la Ley de Rescate, DANE solo muestra calendario y Supersociedades "
                "no pasa del 16/10. La unica novedad es de prensa especializada: el comparativo de Actualicese "
                "sobre el Proyecto de Ley 477 de 2026, que sigue siendo proyecto. MinTrabajo degradada, "
                "Presidencia con captcha y el Diario Oficial sin resolver. Una novedad, cero normativas: no se "
                "escala."),
}

with open(LATEST + ".tmp", "w", encoding="utf-8") as f:
    json.dump(d, f, ensure_ascii=False, indent=2)
    f.write("\n")
os.replace(LATEST + ".tmp", LATEST)
print("escrito:", LATEST, os.path.getsize(LATEST), "b")

linea = dict(d)
linea["novedades"] = len(novedades)
linea["descartadas"] = len(descartadas)
linea.pop("fuentes_revisadas_detalle", None)
linea.pop("revisadas_y_descartadas", None)

with open(HIST, "a+", encoding="utf-8") as f:
    fcntl.flock(f.fileno(), fcntl.LOCK_EX)
    try:
        f.seek(0)
        contenido = f.read()
        if CORRIDA in contenido:
            print("YA HAY entrada de esta corrida: no se anexa")
        else:
            f.write(json.dumps(linea, ensure_ascii=False) + "\n")
            print("anexado al historico")
    finally:
        fcntl.flock(f.fileno(), fcntl.LOCK_UN)
