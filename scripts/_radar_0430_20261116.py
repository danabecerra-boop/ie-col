#!/usr/bin/env python3
"""Radar unico (pasada de las 04:30 del 16-11-2026, primera tras el fin de semana) — Colombia."""
import fcntl
import json
import os

BASE = "/root/ie-col"
LATEST = os.path.join(BASE, "data", "radar_latest.json")
HIST = os.path.join(BASE, "data", "radar_history.jsonl")

CORRIDA = "2026-11-16T04:30:00-04:00"

fuentes = [
    {
        "nombre": "DIAN — Resoluciones (normatividad)",
        "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://www.dian.gov.co/normatividad/Paginas/Resoluciones.aspx",
        "detalle": ("Tabla leida en el navegador (carga por JavaScript; por el lector solo llega la cascara). "
                    "La pagina 1, ordenada por fecha, sigue encabezada por la Resolucion 002119 del 11/11/2026 "
                    "(horarios laborales flexibles de Villavicencio y Mitu), seguida de la 001421 del 10/11 "
                    "(horarios de Monteria) y las 000036 y 000037 del 10/11 (comites de conciliacion y donacion "
                    "de mercancias decomisadas). Sin resolucion del 12, 13, 14, 15 ni 16 de noviembre."),
    },
    {
        "nombre": "DIAN — Comunicados de prensa",
        "grupo": "oficial", "peso": 10, "estado": "NO_VERIFICABLE",
        "url": "https://www.dian.gov.co/Prensa/Paginas/HistoricoComunicadosPrensa.aspx",
        "detalle": ("El contador del año 2026 sigue en 197, el mismo numero de la pasada del 13-11 a las 20:00, "
                    "asi que no entro ningun comunicado nuevo. La lista no se expande: se hizo clic en el nodo "
                    "«Año : 2026 (197)» en el navegador y solo renderiza los contadores por año. El pie declara "
                    "«Ultima actualizacion: 14 de noviembre de 2026», pero con el contador intacto se lee como "
                    "mantenimiento de la pagina, no como publicacion. Se registra NO VERIFICABLE, no «sin novedad»."),
    },
    {
        "nombre": "DIAN — Portada",
        "grupo": "oficial", "peso": 10, "estado": "NO_CONSULTADA",
        "url": "https://www.dian.gov.co",
        "detalle": ("No reconsultada: en las pasadas entrega navegacion y servicios sin bloque de noticias "
                    "fechado, y la deteccion se sostiene con resoluciones, comunicados, normograma y prensa "
                    "especializada."),
    },
    {
        "nombre": "DIAN — Normograma",
        "grupo": "oficial", "peso": 10, "estado": "OK",
        "url": "https://normograma.dian.gov.co/dian/",
        "detalle": ("Portada leida (3.467 car.): responde y declara el rotulo de actualizacion, pero el corte "
                    "no se imprime en la portada actual, asi que no sirve para fechar la compilacion. Se usa "
                    "para citar, no para cerrar una ausencia del dia."),
    },
    {
        "nombre": "Presidencia de la Republica",
        "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.presidencia.gov.co",
        "detalle": ("Captcha BOTDEFENSE en las dos rutas: /prensa/Paginas/default.aspx devolvio «El acceso a la "
                    "URL fue denegado» con soporte 2184796388388833240 y la portada, que en el primer intento si "
                    "cargo, quedo bloqueada en el segundo con soporte 13908410464471176186. Los 1.577 caracteres "
                    "que alcanzaron a leerse traian el bloque «Ultimas noticias» sin items. Sin lectura: FALLIDA."),
    },
    {
        "nombre": "Ministerio del Trabajo",
        "grupo": "oficial", "peso": 9, "estado": "FALLIDA",
        "url": "https://www.mintrabajo.gov.co",
        "detalle": ("No resuelve por ninguna via: acceso directo URLError, lector publico «Failed to goto ... "
                    "Timeout 15000ms exceeded» y el navegador no logra navegar al dominio. Es la fuente clave en "
                    "salario minimo, jornada y concertacion, asi que su ausencia no cuenta como «sin novedad»."),
    },
    {
        "nombre": "Ministerio de Hacienda y Credito Publico",
        "grupo": "oficial", "peso": 8, "estado": "OK",
        "url": "https://www.minhacienda.gov.co/prensa/boletines-y-comunicados/boletines-2026",
        "detalle": ("Esta vez el listado SI renderizo con fechas (64.136 car. por el lector). Los ultimos son del "
                    "13/11/26 —«Asi avanza la operacion rescate» y «Arranca la operacion rescate»—, mas el de "
                    "presupuesto del 11/11 y el de EfectIVA del 4/11. Ninguno del 14, 15 ni 16. Los del rescate "
                    "son gestion de la emergencia, no norma tributaria para pymes."),
    },
    {
        "nombre": "DANE",
        "grupo": "oficial", "peso": 6, "estado": "OK",
        "url": "https://www.dane.gov.co",
        "detalle": ("Leido por el lector publico (31.754 car.; el directo da 403). Ultimo anuncio: 13-11-2026, "
                    "«DANE oficializa comite de expertos externos para fortalecer las estadisticas del mercado "
                    "laboral» — institucional, sin efecto normativo. El calendario trae el SIPSA del 17-11. DANE "
                    "publica cifras, no normas."),
    },
    {
        "nombre": "UGPP",
        "grupo": "oficial", "peso": 8, "estado": "OK",
        "url": "https://www.ugpp.gov.co",
        "detalle": ("Leida directo (12.303 car.). Portada y bloques de servicios, con una referencia generica a "
                    "«noviembre 2026» sin acto fechado. Sin publicacion nueva en la ventana."),
    },
    {
        "nombre": "Ministerio de Salud y Proteccion Social",
        "grupo": "oficial", "peso": 8, "estado": "OK",
        "url": "https://www.minsalud.gov.co",
        "detalle": "Leida directo (14.655 car.). Sin ninguna fecha de noviembre de 2026 en portada.",
    },
    {
        "nombre": "Ministerio de Comercio, Industria y Turismo",
        "grupo": "oficial", "peso": 7, "estado": "OK",
        "url": "https://www.mincit.gov.co",
        "detalle": "Leida directo (10.479 car.). Sin fecha del 13 al 16 de noviembre de 2026.",
    },
    {
        "nombre": "Confecamaras",
        "grupo": "oficial", "peso": 7, "estado": "OK",
        "url": "https://www.confecamaras.org.co",
        "detalle": ("Leida directo (12.675 car.). El item mas reciente es del 12/11/2026, ya registrado en las "
                    "pasadas del viernes: agenda gremial, no normativa mercantil."),
    },
    {
        "nombre": "Supersociedades",
        "grupo": "oficial", "peso": 7, "estado": "OK",
        "url": "https://www.supersociedades.gov.co",
        "detalle": ("Leida por el lector publico (57.093 car.; el directo cuelga). Portada de sede electronica "
                    "sin comunicado fechado del 13 al 16 de noviembre."),
    },
    {
        "nombre": "SUIN-Juriscol",
        "grupo": "oficial", "peso": 9, "estado": "OK",
        "url": "https://www.suin-juriscol.gov.co",
        "detalle": "Leida por el lector publico (15.618 car.). Sin fecha del 13 al 16 de noviembre de 2026.",
    },
    {
        "nombre": "Funcion Publica — Gestor Normativo",
        "grupo": "oficial", "peso": 8, "estado": "OK",
        "url": "https://www.funcionpublica.gov.co/eva/gestornormativo/",
        "detalle": ("Esta vez si se leyo, por el lector publico (22.790 car.; el directo da URLError por el WAF). "
                    "El indice del gestor no trae acto fechado del 13 al 16 de noviembre."),
    },
    {
        "nombre": "RUES — Registro Unico Empresarial y Social",
        "grupo": "oficial", "peso": 6, "estado": "OK",
        "url": "https://www.rues.org.co",
        "detalle": "Leido por el lector publico (4.921 car.; el directo devuelve cuerpo vacio). Sin novedad fechada.",
    },
    {
        "nombre": "Actualicese (prensa especializada)",
        "grupo": "prensa", "peso": 4, "estado": "OK",
        "url": "https://actualicese.com/feed/",
        "detalle": ("Feed 200 (126.523 b), regenerado el 14-11 a las 17:00 GMT. La entrada mas nueva sigue siendo "
                    "«Subsanacion de la reforma pensional: ¿que decidio la Camara de Representantes?» del 13-11 "
                    "21:23 GMT (17:23 AST), ya registrada en la pasada de las 20:00. Debajo, devengo de ingresos "
                    "laborales (concepto del 23-10), proveedores ficticios, cotizante 75 de la PILA y el PL 335 de "
                    "2026, todos anteriores y fuera de la ventana. Cero entradas del 14, 15 ni 16."),
    },
]

data = {
    "estacion": "1 - Radar (radar unico de los tres mercados, pasada de las 04:30, primera tras el fin de semana)",
    "pais": "CO",
    "corrida": CORRIDA,
    "corrida_prueba": False,
    "ventana_desde": "2026-11-13T20:00:00-04:00",
    "ventana_hasta": "2026-11-16T04:30:00-04:00",
    "ventana_horas": 80.5,
    "ventana_motivo": ("Primera pasada despues de la del viernes 13-11 a las 20:00: cubre sabado 14, domingo 15 y "
                       "la madrugada del lunes 16 (80,5 h). Es la ventana del fin de semana, no el tramo de 48 h "
                       "habitual del lunes."),
    "total_fuentes": 17,
    "fuentes_revisadas": 16,
    "fuentes_ok": 13,
    "fuentes_ok_con_alternativa": 4,
    "fuentes_degradadas": 0,
    "fuentes_fallidas": 2,
    "fuentes_no_consultadas": 1,
    "fuentes_parciales": 0,
    "fuentes_no_verificables": 1,
    "novedades_registradas": 0,
    "novedades_conservadas": 0,
    "novedades_normativas": 0,
    "novedades_normativas_nuevas": 0,
    "novedades_descartadas": 3,
    "escalado": False,
    "escalado_motivo": ("Sin novedades en 80,5 h. La DIAN no expidio resolucion despues de la 002119 del 11/11 y "
                        "su contador de comunicados sigue en 197, igual que el viernes. MinHacienda no publico "
                        "despues del 13/11, DANE solo un anuncio institucional del 13/11 y la prensa "
                        "especializada no sumo una sola entrada en el fin de semana. Cero novedades, cero "
                        "normativas: no se rearma el plan ni se dispara produccion."),
    "fuentes_revisadas_detalle": fuentes,
    "novedades": [],
    "revisadas_y_descartadas": [
        {
            "fuente": "DIAN — Resoluciones",
            "titulo": "Sin resolucion nueva: el tope sigue en la 002119 del 11/11",
            "fecha": "2026-11-11", "peso": 10, "es_normativa": False,
            "motivo": ("Tabla leida en el navegador, pagina 1 ordenada por fecha. Las ultimas son la 002119 "
                       "(horarios internos de Villavicencio y Mitu), la 001421 (horarios de Monteria) y las "
                       "000036 y 000037 del 10/11 (conciliaciones y donacion de mercancias decomisadas). "
                       "Ninguna cambia obligaciones de contribuyentes ni de empleadores en general."),
        },
        {
            "fuente": "DANE",
            "titulo": "DANE oficializa comite de expertos externos para las estadisticas del mercado laboral",
            "fecha": "2026-11-13", "peso": 6, "es_normativa": False,
            "motivo": ("Anuncio institucional del 13-11 sobre una instancia consultiva de dieciseis expertos. No "
                       "es decreto, resolucion ni cambio de metodologia publicado: no toca obligaciones de "
                       "empleadores. Fuera de la ventana, que arranca a las 20:00 del 13."),
        },
        {
            "fuente": "Actualicese",
            "titulo": "Sin entradas nuevas: el feed se regenero el 14-11 sin sumar piezas",
            "fecha": "2026-11-14", "peso": 4, "es_normativa": False,
            "motivo": ("El feed responde 200 y declara regeneracion el sabado 14 a las 17:00 GMT, pero la ultima "
                       "entrada sigue siendo la del 13-11 21:23 GMT sobre la subsanacion pensional, ya registrada. "
                       "Ni el sabado ni el domingo hubo publicacion."),
        },
    ],
    "notas": [
        "Ventana de fin de semana: 80,5 h desde la ultima pasada (viernes 13-11, 20:00), no el tramo de 48 h.",
        "Ciegos: MinTrabajo (no resuelve por directo, lector ni navegador) y Presidencia (captcha BOTDEFENSE, dos "
        "IDs de soporte). Un acto laboral o un decreto sancionado este fin de semana solo se veria por DIAN o "
        "prensa, y ninguna de las dos trae nada.",
        "DIAN comunicados: el contador 2026 sigue en 197 (igual que el viernes) aunque el pie diga «Ultima "
        "actualizacion: 14 de noviembre de 2026»; la lista no se expande, asi que se anota NO VERIFICABLE.",
        "Cobertura alta esta pasada: 16 de 17 fuentes consultadas y 13 leidas OK, incluidas las semanales que "
        "llevaban desde el viernes sin mirarse (UGPP, MinSalud, MinCIT, Confecamaras, Supersociedades, SUIN, "
        "Funcion Publica, RUES y el normograma).",
        "Sin aviso a Dana: cero novedades, cero normativas, cero escalados.",
    ],
    "resumen": ("Fin de semana sin novedades en Colombia (ventana de 80,5 h, del viernes 13-11 20:00 al lunes "
                "16-11 04:30). La DIAN no expidio resolucion despues de la 002119 del 11/11 —horarios internos de "
                "Villavicencio y Mitu— y su contador de comunicados 2026 sigue en 197, igual que el viernes, "
                "aunque su lista no se puede expandir. MinHacienda no publico despues del 13/11 (los dos "
                "comunicados de la operacion rescate), DANE solo un anuncio institucional sobre su comite de "
                "expertos laborales y la prensa especializada no sumo una sola entrada en sabado ni domingo. "
                "Se leyeron 13 de 17 fuentes OK; MinTrabajo no resuelve por ninguna via y Presidencia devolvio "
                "captcha BOTDEFENSE, asi que un acto laboral del fin de semana no se puede cerrar por fuente "
                "oficial, solo por prensa, y la prensa esta muda. Cero novedades, cero normativas: no se escala."),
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
