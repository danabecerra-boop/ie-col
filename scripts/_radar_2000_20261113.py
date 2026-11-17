#!/usr/bin/env python3
"""Radar unico (pasada de las 20:00 del 13-11-2026) — Colombia."""
import fcntl
import json
import os

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")

CORRIDA = "2026-11-13T20:00:00-04:00"

fuentes = [
    {
        "nombre": "DIAN — Resoluciones (normatividad)",
        "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/normatividad/Paginas/Resoluciones.aspx",
        "detalle": ("La tabla carga por JavaScript y el lector devuelve «Cargando registros…»: se abrio en el "
                    "navegador y se leyo la pagina 1 de 16, ordenada por fecha. El tope sigue siendo la "
                    "Resolucion 002119 del 11/11/2026 (horarios laborales flexibles para servidores de "
                    "Villavicencio y Mitu), seguida de la 001421 y de la 000036 y 000037 del 10/11. Sin "
                    "resolucion nueva hoy."),
    },
    {
        "nombre": "DIAN — Comunicados de prensa",
        "grupo": "oficial", "peso": 10, "estado": "NO_VERIFICABLE",
        "url": "https://www.dian.gov.co/Prensa/Paginas/HistoricoComunicadosPrensa.aspx",
        "detalle": ("El contador del año 2026 dice ahora 197 comunicados, pero la lista no se expande: se "
                    "hizo clic en el nodo «Año : 2026 (197)» en el navegador y solo renderiza los contadores "
                    "por año, sin los items ni sus fechas. La pagina de Prensa/Inicio tampoco trae listado. "
                    "Se registra NO VERIFICABLE, no «sin novedad»."),
    },
    {
        "nombre": "DIAN — Portada",
        "grupo": "oficial", "peso": 10, "estado": "NO_CONSULTADA",
        "url": "https://www.dian.gov.co",
        "detalle": ("No reconsultada en esta pasada: en las anteriores entregaba navegacion y servicios sin "
                    "bloque de noticias fechado, y la deteccion se sostiene con resoluciones, comunicados y "
                    "prensa especializada."),
    },
    {
        "nombre": "Presidencia de la Republica",
        "grupo": "oficial", "peso": 9, "estado": "OK",
        "url": "https://www.presidencia.gov.co/prensa/Paginas/default.aspx",
        "detalle": ("El lector devuelve cuerpo vacio (73 b) y el curl directo solo la cascara JS: se leyo en "
                    "el navegador. Las seis notas visibles son del 13-11: el comunicado del Presidente "
                    "aceptando la renuncia del director del Fondo Milagro (nuevo en el tramo), la nota sobre "
                    "esa renuncia por salarios no sujetos a austeridad, los resultados de la Fuerza Aerea, "
                    "«la orden es inequivoca», el control del Centro de Entrenamiento de Ala Rotatoria y la "
                    "revocatoria de salarios del Fondo Milagro (ya registrada a las 14:00). Todas "
                    "informativas o de gestion: ninguna es decreto, ley ni resolucion."),
    },
    {
        "nombre": "Ministerio de Hacienda y Credito Publico",
        "grupo": "oficial", "peso": 8, "estado": "PARCIAL",
        "url": "https://www.minhacienda.gov.co/prensa/boletines-y-comunicados",
        "detalle": ("Leido por el lector publico (62.606 b) pero el listado de boletines no renderiza items "
                    "(el bloque de la lista Liferay sale vacio y solo aparecen los menus de Sala de prensa). "
                    "Los dos comunicados DIAN del 13-11 —cero tolerancia a la filtracion de informacion "
                    "reservada y facilidades de pago bajo criterios tecnicos— siguen siendo los ultimos "
                    "conocidos, ya registrados en la pasada de las 17:00. Se anota PARCIAL, no «sin novedad»."),
    },
    {
        "nombre": "Ministerio del Trabajo",
        "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.mintrabajo.gov.co",
        "detalle": ("El lector publico devuelve solo el titulo del sitio (128 b, sin cuerpo) y la ruta de "
                    "comunicados sigue sin servir. Sin lectura en esta pasada: FALLIDA. Es la fuente clave en "
                    "salario minimo y jornada, asi que su ausencia no cuenta como «sin novedad»."),
    },
    {
        "nombre": "DANE",
        "grupo": "oficial", "peso": 6, "estado": "OK",
        "url": "https://www.dane.gov.co",
        "detalle": ("Esta vez si se leyo por el lector publico (32.199 b): portada con navegacion y bloques "
                    "de estadisticas, sin comunicado normativo ni decreto. DANE publica cifras, no normas."),
    },
    {
        "nombre": "Actualicese (prensa especializada)",
        "grupo": "prensa", "peso": 4, "estado": "OK",
        "url": "https://actualicese.com/feed/",
        "detalle": ("Feed 200 (126.523 b). Una sola pieza dentro de la ventana: «Subsanacion de la reforma "
                    "pensional: ¿que decidio la Camara de Representantes?» (13-11, 16:23 COT = 18:23 AST). "
                    "El cuerpo aclara que la subsanacion se cerro el 28-10-2026 sin cambios en el texto de la "
                    "Ley 2381 de 2024 y que falta el pronunciamiento de la Corte Constitucional: es un "
                    "recuento de un acto de octubre, no una norma nueva. Debajo, devengo laboral, proveedores "
                    "ficticios y cotizante 75 de la PILA, todos anteriores a la ventana."),
    },
    {
        "nombre": "DIAN — Normograma, SUIN-Juriscol, Funcion Publica, Supersociedades, UGPP, MinSalud, MinCIT, Confecamaras, RUES",
        "grupo": "oficial", "peso": 7, "estado": "NO_CONSULTADA",
        "detalle": ("Nueve fuentes de cadencia semanal (o de uso para citar, como el normograma) que no se "
                    "reconsultaron tres horas despues de la pasada de las 17:00: ninguna publica en viernes "
                    "por la tarde y el normograma declara su corte con semanas de rezago. Se anotan NO "
                    "CONSULTADAS, no «sin novedad»."),
    },
]

data = {
    "estacion": "1 - Radar (radar unico de los tres mercados, pasada de las 20:00)",
    "pais": "CO",
    "corrida": CORRIDA,
    "corrida_prueba": False,
    "ventana_desde": "2026-11-13T17:00:00-04:00",
    "ventana_hasta": "2026-11-13T20:00:00-04:00",
    "ventana_horas": 3,
    "ventana_motivo": ("Pasada de las 20:00: cubre desde la de las 17:00 del 13-11 hasta las 20:00, el tramo "
                       "de cierre de la DIAN y de la tarde de Presidencia."),
    "total_fuentes": 17,
    "fuentes_revisadas": 8,
    "fuentes_ok": 4,
    "fuentes_ok_con_alternativa": 0,
    "fuentes_degradadas": 0,
    "fuentes_fallidas": 1,
    "fuentes_no_consultadas": 10,
    "fuentes_parciales": 1,
    "fuentes_no_verificables": 1,
    "novedades_registradas": 0,
    "novedades_conservadas": 0,
    "novedades_normativas": 0,
    "novedades_normativas_nuevas": 0,
    "novedades_descartadas": 3,
    "escalado": False,
    "escalado_motivo": ("Sin novedades: la DIAN no expidio resolucion nueva (el tope sigue en la 002119 del "
                        "11/11) y su listado de comunicados no se puede expandir; lo de Presidencia es "
                        "seguridad, defensa y gestion (renuncia del director del Fondo Milagro incluida); lo "
                        "unico nuevo de Actualicese es un recuento de la subsanacion pensional cerrada en "
                        "octubre. MinTrabajo quedo sin lectura y el listado de MinHacienda no renderiza, pero "
                        "ni la prensa ni la DIAN sugieren un acto laboral o reglamentario nuevo. No se rearma "
                        "plan ni se dispara produccion."),
    "fuentes_revisadas_detalle": fuentes,
    "novedades": [],
    "revisadas_y_descartadas": [
        {
            "fuente": "DIAN — Resoluciones",
            "titulo": "Sin resolucion nueva: el tope sigue en la 002119 del 11/11",
            "fecha": "2026-11-13", "peso": 10, "es_normativa": False,
            "motivo": ("Tabla leida en el navegador (pagina 1 de 16, ordenada por fecha). Las ultimas son la "
                       "002119 (horarios internos de Villavicencio y Mitu), la 001421 (horarios de Monteria) "
                       "y las 000036 y 000037 del 10/11 sobre conciliaciones y donacion de mercancias. "
                       "Ninguna cambia obligaciones de contribuyentes y empleadores en general."),
        },
        {
            "fuente": "Presidencia de la Republica",
            "titulo": "Renuncia del director del Fondo Milagro y notas de seguridad y defensa del 13-11",
            "fecha": "2026-11-13", "peso": 9, "es_normativa": False,
            "motivo": ("Seis notas del dia, todas informativas o de gestion: aceptacion de una renuncia por "
                       "salarios no sujetos a austeridad, resultados operativos de la Fuerza Aerea, control "
                       "de una unidad de aviacion. Ninguna es acto normativo."),
        },
        {
            "fuente": "Actualicese",
            "titulo": "Recuento de la subsanacion de la reforma pensional: la Camara cerro el tramite el 28-10 sin cambiar el texto",
            "fecha": "2026-11-13", "peso": 4, "es_normativa": False,
            "motivo": ("Pieza publicada dentro de la ventana (16:23 COT) que repasa un acto del 28 de octubre "
                       "sobre la Ley 2381 de 2024: no aprobo ninguna de las diez proposiciones, el texto quedo "
                       "intacto y falta el pronunciamiento de la Corte Constitucional. Es prensa sobre un "
                       "acto ya ocurrido, no una norma publicada en el tramo."),
        },
    ],
    "notas": [
        "Sin novedades en el tramo: la DIAN mantiene el tope en la resolucion 002119 del 11/11 y su listado de "
        "comunicados sigue sin expandirse (contador 197).",
        "MinTrabajo quedo ciego (el lector devuelve solo el titulo) y MinHacienda PARCIAL (el listado no "
        "renderiza items): la ausencia de acto laboral no se cierra por fuente oficial, solo por prensa.",
        "Presidencia si se leyo en el navegador: seis notas del 13-11, todas de seguridad, defensa o gestion.",
        "Sin aviso a Dana: cero novedades, cero normativas, cero escalados.",
    ],
    "resumen": ("Tramo de 17:00 a 20:00 sin novedades en Colombia. La DIAN no expidio resolucion nueva —el "
                "tope sigue en la 002119 del 11/11, de horarios internos— y su historico de comunicados no se "
                "puede expandir (197 en el contador 2026, sin items legibles). Presidencia publico seis notas "
                "del dia, todas de seguridad, defensa o gestion, entre ellas la renuncia del director del "
                "Fondo Milagro. Lo unico nuevo de la prensa especializada es un recuento de la subsanacion de "
                "la reforma pensional, cuyo tramite cerro el 28 de octubre sin cambiar el texto de la Ley 2381 "
                "de 2024. MinTrabajo quedo sin lectura y el listado de MinHacienda no renderiza. Cero "
                "novedades, cero normativas: no se escala."),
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
