#!/usr/bin/env python3
"""Mueve el detalle de la skill a references/ para que cada corrida pese menos.

El problema que resuelve, medido: entre el 9 y el 13 de octubre el prompt del productor pasó de
51.837 a 67.133 caracteres (+30 %), y la corrida que ya no entro fue la que fallo — se quedo sin
espacio, se puso a divagar y termino sin producir nada.

La causa: cada arreglo se escribio DENTRO de SKILL.md, y el job carga la skill **completa** en cada
corrida. Asi, cada leccion nueva encarece todas las corridas siguientes. La convencion correcta es
la que ya estaba escrita y no se respeto: **el detalle va en `references/`, y SKILL.md queda con la
regla y un puntero.**

Lo que se mueve no es informacion: es el *relato* de cada incidente (que paso, cuando, por que).
La regla operativa se queda en SKILL.md, en una linea.

    bin/py scripts/adelgazar_skill.py --dry-run
    bin/py scripts/adelgazar_skill.py --aplicar
"""
import argparse
import os
import re
import sys

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(HOME, "skills", "ie-col-blog", "SKILL.md")
REFS = os.path.join(HOME, "skills", "ie-col-blog", "references")
DESTINO = os.path.join(REFS, "lecciones-operativas.md")

# Seccion -> puntero que la reemplaza en SKILL.md. El puntero tiene que seguir diciendo LO QUE HAY
# QUE HACER; el archivo de referencia explica por que.
MOVIMIENTOS = {
    "Nadie se entera si el pipeline no corre": (
        "### Que se entere si el pipeline no corre\n"
        "El pipeline avisa cuando deja un borrador, pero **si la corrida muere antes no avisa nadie**.\n"
        "Por eso existen `scripts/vigia.py` (job `ie-col-vigia`, L-V 09:00, **sin modelo**) y\n"
        "`scripts/avisar.py`. **Todo job cierra con**\n"
        "`bin/py scripts/avisar.py --prefijo 'IE COL · <job>' \"<reporte>\"`.\n"
        "Un job que falla en silencio es peor que no tener el job: se cree que está trabajando.\n"),
    "El job dice «ok» y no produjo nada": (
        "### La corrida que se pierde explorando\n"
        "Un job puede terminar en `ok` **sin haber producido nada** (y mirar solo las corridas\n"
        "`failed` no lo detecta). El productor tiene que: **reclamar UNA sola tarea**, no ir a buscar\n"
        "ejemplos al blog publicado ni al HTML de artículos vivos, y escribir los temporales en `tmp/`.\n"),
    "La portada no puede ser siempre la misma foto": (
        "### La portada tiene que ser distinta en cada artículo\n"
        "**El sujeto no se prescribe: se deriva del tema.** `imagen.py` recibe `--escena` con lo que\n"
        "se ve, y `data/imagenes_usadas.json` guarda las escenas ya publicadas para prohibirlas en el\n"
        "prompt siguiente. Sin `--escena` el script avisa, pero no falla.\n"),
    "El cliente de WordPress no lanza excepciones": (
        "### El cliente de WordPress no lanza excepciones\n"
        "`_req` y `get_post` devuelven `(codigo, cuerpo)` y **nunca levantan excepción**; `_req` ya\n"
        "antepone `/wp-json/wp/v2`. **Comprobar el código y releer para confirmar**: un `200` no\n"
        "prueba el cambio, releerlo sí. Todo script que escriba en WordPress termina releyendo.\n"),
    "El artículo NO cabe en una sola respuesta": (
        "### Escribir el borrador en tandas\n"
        "Un borrador pesa 25.000-38.000 caracteres. En una sola respuesta **el modelo se corta y la\n"
        "corrida muere sin guardar nada**. Esqueleto primero, después tandas de 2-3 secciones,\n"
        "validando el JSON después de cada una. Igual para `task_XXX_verificacion.json`.\n"),
    "Concurrencia: dos productores pueden escribir": (
        "### Una tarea, un reclamo\n"
        "El planificador **recupera corridas perdidas**, así que un job arranca a cualquier hora y\n"
        "puede cruzarse con otro productor. **Reclamar antes de escribir:**\n"
        "`bin/py scripts/reclamar.py --ver <task_id>` (0 = es tuya, 1 = ya la tiene otro). El reclamo\n"
        "vence solo a las 6 horas. Se libera con `--liberar`.\n"),
    "La palabra clave se elige con datos": (
        "### La palabra clave se valida antes de escribir\n"
        "Ahrefs (por el MCP) para el volumen y `scripts/gsc.py --consulta <texto>` para ver si el blog\n"
        "ya rankea por algo parecido. **Si Ahrefs no devuelve la frase, la frase no existe** para el\n"
        "buscador, por más correcta que suene.\n"),
    "El peso de la fuente NO es el impacto": (
        "### El peso de la fuente NO es el impacto en el negocio\n"
        "La urgencia de la Cola 1 sale de un puntaje de **impacto**: suma si caduca y si toca el\n"
        "bolsillo, y resta 4 si es proyecto o consulta pública (todavía no obliga a nadie).\n"),
    "El radar es diario": (
        "### Radar y plan, los dos diarios\n"
        "**07:00 radar → 07:30 plan → 08:00 producir.** Si el plan no se rearma el mismo día, las\n"
        "novedades del radar no llegan a producción.\n"),
    "Despliegue en el VPS": (
        "### Despliegue en el VPS\n"
        "Guía completa en `deploy/DEPLOY.md`; `deploy/bootstrap.sh` es idempotente. **Antes de migrar,\n"
        "correr `bin/py scripts/pre_vuelo.py`** — tiene que terminar en «PAQUETE LISTO PARA MIGRAR».\n"),
}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--aplicar", action="store_true")
    a.add_argument("--dry-run", action="store_true")
    args = a.parse_args()
    aplicar = args.aplicar and not args.dry_run

    if not os.path.exists(SKILL):
        print(f"  ✗ no encuentro {SKILL}")
        return 1
    t = open(SKILL, encoding="utf-8").read()
    original = len(t)
    lineas = t.splitlines()

    # Encabezados de nivel 2-4, con su posición.
    enc = [(i, l) for i, l in enumerate(lineas) if re.match(r"^#{2,4}\s", l)]
    extraido, reemplazos = [], []          # reemplazos: (inicio, fin, texto_nuevo)

    for clave, puntero in MOVIMIENTOS.items():
        for j, (i, l) in enumerate(enc):
            if clave.lower() in l.lower():
                fin = enc[j + 1][0] if j + 1 < len(enc) else len(lineas)
                cuerpo = "\n".join(lineas[i:fin]).rstrip()
                extraido.append((l.strip("# ").strip(), cuerpo))
                reemplazos.append((i, fin, puntero.rstrip()))
                break

    print(f"  skill actual: {original:,} caracteres")
    print(f"  secciones a mover: {len(extraido)}\n")
    for nombre, cuerpo in extraido:
        print(f"   {len(cuerpo):>6,} car  {nombre[:64]}")

    ahorro = sum(len(c) for _, c in extraido) - sum(len(p) for _, _, p in reemplazos)
    print(f"\n  se moverán a references/lecciones-operativas.md")
    print(f"  ahorro estimado en el prompt de cada corrida: {ahorro:,} caracteres")
    print(f"  skill quedaría en ~{original - ahorro:,} caracteres  ({100 - (original-ahorro)/original*100:.0f}% menos)")

    if not aplicar:
        print("\n  (dry-run)")
        return 0

    # Escribir el archivo de referencia.
    os.makedirs(REFS, exist_ok=True)
    with open(DESTINO, "w", encoding="utf-8") as f:
        f.write("# Lecciones operativas de IE COL\n\n")
        f.write("El *relato* de cada incidente: qué pasó, cuándo y por qué. **La regla operativa está\n"
                "en `SKILL.md`; esto es el detalle para no volver a tropezar**, y vive acá porque el job\n"
                "carga `SKILL.md` completo en cada corrida: cada párrafo de más encarece todas las\n"
                "corridas siguientes.\n\n")
        for nombre, cuerpo in extraido:
            f.write(cuerpo + "\n\n")
    print(f"\n  ✓ {DESTINO}  ({os.path.getsize(DESTINO):,} caracteres)")

    # Reescribir SKILL.md de atrás hacia adelante para no desalinear los índices.
    for i, fin, nuevo in sorted(reemplazos, key=lambda x: -x[0]):
        lineas[i:fin] = nuevo.splitlines()
    nuevo_texto = "\n".join(lineas)
    with open(SKILL, "w", encoding="utf-8", newline="") as f:
        f.write(nuevo_texto)
    print(f"  ✓ SKILL.md  {original:,} → {len(nuevo_texto):,} caracteres"
          f"  ({100 - len(nuevo_texto)/original*100:.0f}% menos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
