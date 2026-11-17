#!/usr/bin/env python3
"""Radar unico (pasada de las 17:00 del 13-11-2026) — Colombia."""
import fcntl
import json
import os

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")

CORRIDA = "2026-11-13T17:00:00-04:00"

fuentes = [
    {
        "nombre": "DIAN — Resoluciones (normatividad)",
        "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/normatividad/Paginas/Resoluciones.aspx",
        "detalle": ("La tabla carga por JavaScript y el lector devuelve «Cargando registros…»: se abrio "
                    "en el navegador y se leyo la pagina 1 de 16, ordenada por fecha. El tope sigue "
                    "siendo la Resolucion 002119 del 11/11/2026 (horarios flexibles para servidores de "
                    "Villavicencio y Mitu), seguida de la 001421 del 10/11. Sin resolucion nueva hoy. "
                    "Lo unico con materia tributaria en la lista es la Resolucion 000033 del 30/10 "
                    "(modifica el titulo 3 de la Unica en Materia Tributaria), ya evaluada."),
    },
    {
        "nombre": "DIAN — Comunicados de prensa",
        "grupo": "oficial", "peso": 10, "estado": "NO_VERIFICABLE",
        "url": "https://www.dian.gov.co/Prensa/Paginas/HistoricoComunicadosPrensa.aspx",
        "detalle": ("El contador del año 2026 paso de 195 (pasada de las 14:00) a 197, pero la lista no "
                    "se expande: se hizo clic en el nodo «Año : 2026 (197)» en el navegador y solo "
                    "renderiza los contadores por año, sin los items. Hay dos comunicados que no se "
                    "pueden leer ni fechar por esta via, asi que la fuente se registra NO VERIFICABLE, "
                    "no «sin novedad»."),
    },
    {
        "nombre": "DIAN — Portada",
        "grupo": "oficial", "peso": 10, "estado": "OK_CON_ALTERNATIVA",
        "url": "https://www.dian.gov.co",
        "detalle": ("Leida por el proxy (refrescada 21:05 GMT): entrega navegacion y servicios pero sin "
                    "bloque de noticias fechado, asi que la deteccion se sostiene con resoluciones, "
                    "comunicados y prensa especializada."),
    },
    {
        "nombre": "Presidencia de la Republica",
        "grupo": "oficial", "peso": 9, "estado": "OK",
        "url": "https://www.presidencia.gov.co/prensa/Paginas/default.aspx",
        "detalle": ("El lector devuelve cuerpo vacio y el curl directo solo la cascara JS: se leyo en el "
                    "navegador. Las seis notas visibles son del 13-11: resultados de la Fuerza Aerea y "
                    "«la orden es inequivoca» contra el narcoterrorismo, control del Centro de "
                    "Entrenamiento Avanzado de Ala Rotatoria, revocatoria de salarios del Fondo Milagro "
                    "(ya registrada a las 14:00), el comunicado por Tibu (ya registrado) y la "
                    "operacion de la DIAN por exportaciones ficticias al Ecuador. Todas informativas."),
    },
    {
        "nombre": "Ministerio de Hacienda y Credito Publico",
        "grupo": "oficial", "peso": 8, "estado": "OK_CON_ALTERNATIVA",
        "url": "https://www.minhacienda.gov.co/prensa/boletines-y-comunicados",
        "detalle": ("Leido por el lector publico (51.309 b). Estrena fecha 13-11 con dos comunicados de "
                    "la DIAN — «cero tolerancia frente a la filtracion de informacion reservada» y "
                    "«las solicitudes de facilidades de pago se evaluan bajo criterios tecnicos y "
                    "normativos» — y con la intervencion del ministro en la Asamblea de ANIF sobre "
                    "ajuste fiscal. Ninguno crea obligaciones nuevas: son declaraciones y recordatorios "
                    "de procedimientos ya reglados."),
    },
    {
        "nombre": "Ministerio del Trabajo",
        "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.mintrabajo.gov.co",
        "detalle": ("El lector publico devuelve 422 y la ruta de comunicados sigue sin servir. Sin "
                    "lectura en esta pasada: se registra FALLIDA. Es la fuente clave en salario minimo y "
                    "jornada, asi que su ausencia no cuenta como «sin novedad»."),
    },
    {
        "nombre": "DANE",
        "grupo": "oficial", "peso": 6, "estado": "FALLIDA",
        "url": "https://www.dane.gov.co",
        "detalle": ("403 desde la IP del VPS, como en las pasadas anteriores. Bloqueo de red del VPS, no "
                    "de la fuente; se registra FALLIDA."),
    },
    {
        "nombre": "Actualicese (prensa especializada)",
        "grupo": "prensa", "peso": 4, "estado": "OK",
        "url": "https://actualicese.com/feed/",
        "detalle": ("Feed 200 (564.188 b). Sin pieza nueva: la ultima sigue siendo «Devengo de ingresos "
                    "laborales: Dian aclara su aplicacion en personas naturales» (17:11 UTC = 13:11 AST), "
                    "anterior a la ventana y ya registrada. Debajo, proveedores ficticios, cotizante 75 "
                    "en la PILA y el evento C3, tambien ya registrados o de agenda."),
    },
    {
        "nombre": "DIAN — Normograma, SUIN-Juriscol, Funcion Publica, Supersociedades, UGPP, MinSalud, MinCIT, Confecamaras, RUES",
        "grupo": "oficial", "peso": 7, "estado": "NO_CONSULTADA",
        "detalle": ("Nueve fuentes de cadencia semanal (o de uso para citar, como el normograma) que se "
                    "leyeron en la pasada de las 14:00 y que no se reconsultaron tres horas despues: "
                    "ninguna de ellas publica en viernes por la tarde y el normograma no sirve para "
                    "cerrar una ausencia del dia, porque declara su corte con semanas de rezago. Se "
                    "anotan NO CONSULTADAS, no «sin novedad»."),
    },
]

novedades = [
    {
        "titulo": "DIAN establece politica de cero tolerancia frente a la filtracion de informacion reservada",
        "url": "https://www.minhacienda.gov.co/w/dian-cero-tolerancia-filtracion-uso-indebido-informacion",
        "fecha": "2026-11-13",
        "fuente": "Ministerio de Hacienda (comunicado DIAN)",
        "peso": 8,
        "grupo": "oficial",
        "es_normativa": False,
        "es_obligacion": False,
        "motivo": ("Comunicado de prensa del 13-11, nuevo en el tramo. Es una politica interna de manejo "
                   "de informacion reservada y de responsabilidad de servidores: no toca contribuyentes "
                   "ni empleadores, no deroga ni crea tramites. Se registra para trazabilidad."),
    },
    {
        "titulo": "DIAN reitera que las solicitudes de facilidades de pago se evaluan bajo criterios tecnicos y normativos, sin tratos preferenciales",
        "url": "https://www.minhacienda.gov.co/w/dian-brinda-facilidades-pago-criterios-tecnicos-sin-preferencias",
        "fecha": "2026-11-13",
        "fuente": "Ministerio de Hacienda (comunicado DIAN)",
        "peso": 8,
        "grupo": "oficial",
        "es_normativa": False,
        "es_obligacion": False,
        "motivo": ("Comunicado del 13-11 que reitera que las facilidades de pago se rigen por lo ya "
                   "reglado: no cambia requisitos, plazos ni tasas. Una reiteracion no es un acto nuevo "
                   "y peso 8 de la fuente no basta para escalar."),
    },
]

descartadas = [
    {
        "fuente": "DIAN — Resoluciones",
        "titulo": "Sin resolucion nueva: el tope sigue en la 002119 del 11/11",
        "fecha": "2026-11-13", "peso": 10, "es_normativa": False,
        "motivo": ("Tabla leida en el navegador (pagina 1 de 16). La 002119 es de horarios laborales "
                   "internos de Villavicencio y Mitu; la unica con materia tributaria de la lista, la "
                   "000033 del 30/10, ya estaba evaluada. Nada que cambie obligaciones hoy."),
    },
    {
        "fuente": "Presidencia de la Republica",
        "titulo": "Cuatro notas nuevas del 13-11: Fuerza Aerea, «orden inequivoca», Centro de Entrenamiento y exportaciones ficticias",
        "fecha": "2026-11-13", "peso": 9, "es_normativa": False,
        "motivo": ("Todas son de seguridad, defensa o gestion: resultados operativos, control de una "
                   "unidad de aviacion y una operacion de fiscalizacion aduanera de la DIAN. Ninguna "
                   "es decreto, ley ni resolucion."),
    },
    {
        "fuente": "Ministerio de Hacienda",
        "titulo": "Intervencion del ministro en la Asamblea de ANIF sobre ajuste fiscal",
        "fecha": "2026-11-13", "peso": 8, "es_normativa": False,
        "motivo": ("Discurso sobre la situacion fiscal y la llamada Ley de Rescate, que sigue en mesas "
                   "de trabajo en el Congreso. Un proyecto en tramite no cambia obligaciones."),
    },
    {
        "fuente": "Actualicese",
        "titulo": "Sin pieza nueva despues de las 13:11 AST",
        "fecha": "2026-11-13", "peso": 4, "es_normativa": False,
        "motivo": ("Las tres del tramo anterior (devengo laboral, proveedores ficticios, cotizante 75 de "
                   "la PILA) ya quedaron registradas a las 14:00. Es prensa: abre investigacion, no "
                   "produce articulo sin el acto oficial."),
    },
]

data = {
    "estacion": "1 - Radar (radar unico de los tres mercados, pasada de las 17:00)",
    "pais": "CO",
    "corrida": CORRIDA,
    "corrida_prueba": False,
    "ventana_desde": "2026-11-13T14:00:00-04:00",
    "ventana_hasta": "2026-11-13T17:00:00-04:00",
    "ventana_horas": 3,
    "ventana_motivo": ("Pasada de las 17:00: cubre desde la de las 14:00 del 13-11 hasta las 17:00, el "
                       "tramo de cierre de la DIAN y de la tarde de Presidencia."),
    "total_fuentes": 17,
    "fuentes_revisadas": 8,
    "fuentes_ok": 4,
    "fuentes_ok_con_alternativa": 2,
    "fuentes_degradadas": 0,
    "fuentes_fallidas": 2,
    "fuentes_no_consultadas": 9,
    "fuentes_parciales": 0,
    "fuentes_no_verificables": 1,
    "novedades_registradas": 2,
    "novedades_conservadas": 2,
    "novedades_normativas": 0,
    "novedades_normativas_nuevas": 0,
    "novedades_descartadas": 4,
    "escalado": False,
    "escalado_motivo": ("Dos novedades y ninguna normativa: dos comunicados de prensa de la DIAN "
                        "(politica interna de filtraciones y reiteracion de criterios de facilidades de "
                        "pago). La DIAN no expidio resolucion nueva —el tope sigue en la 002119 del "
                        "11/11— y lo de Presidencia es seguridad y gestion. MinTrabajo y DANE quedaron "
                        "sin lectura, pero ni la prensa ni la DIAN sugieren un acto laboral o "
                        "reglamentario nuevo. No se rearma plan ni se dispara produccion."),
    "fuentes_revisadas_detalle": fuentes,
    "novedades": novedades,
    "revisadas_y_descartadas": descartadas,
    "notas": [
        "El contador de comunicados de la DIAN subio de 195 a 197 en tres horas, pero la lista no se "
        "puede expandir: dos comunicados quedan sin leer. Se registran NO VERIFICABLES; si el contador "
        "sigue subiendo sin poder leerlos, conviene abrir la ruta de prensa por el buscador del sitio.",
        "MinTrabajo (422) y DANE (403) siguen cayendo: la ausencia de acto laboral en Colombia se "
        "sostiene hoy con la DIAN y con Actualicese, no con la fuente oficial.",
        "Las nueve fuentes de cadencia semanal quedaron NO CONSULTADAS en esta pasada (se leyeron a las "
        "14:00); no se cuentan como «sin novedad».",
        "Sin aviso a Dana: cero novedades normativas, cero escalados.",
    ],
    "resumen": ("Tramo de 14:00 a 17:00 sin actos normativos nuevos en Colombia. La DIAN no expidio "
                "resolucion: el tope sigue en la 002119 del 11/11 y la unica tributaria de la lista, la "
                "000033 del 30/10, ya estaba evaluada. Su contador de comunicados subio de 195 a 197, "
                "pero la lista no se expande y los dos items quedan sin leer (NO VERIFICABLE). "
                "Presidencia publico cuatro notas del 13-11 — resultados de la Fuerza Aerea, la «orden "
                "inequivoca» contra el narcoterrorismo, el control del Centro de Entrenamiento de Ala "
                "Rotatoria y la operacion de la DIAN por exportaciones ficticias al Ecuador —, todas de "
                "seguridad o gestion. MinHacienda estrena dos comunicados de la DIAN (cero tolerancia "
                "frente a filtraciones y criterios de facilidades de pago): reiteraciones, sin cambio de "
                "obligaciones. MinTrabajo quedo en 422 y DANE en 403. Actualicese no suma nada despues de "
                "las 13:11. Dos novedades, cero normativas: no se escala."),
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

print("CO ok:", CORRIDA, "novedades", len(novedades), "ya_estaba", ya)
