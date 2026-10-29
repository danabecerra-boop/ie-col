# -*- coding: utf-8 -*-
"""
Compuerta de CITAS y CIFRAS del pipeline editorial IE.

QUE HACE Y QUE NO
-----------------
Bloquea solo lo que se puede PROBAR que esta mal. Avisa de lo que no se pudo comprobar.
Un gate que bloquea por limitaciones tecnicas (un PDF, un 403 del sitio oficial) apaga el
pipeline del pais entero y no protege de nada.

BLOQUEA (error demostrable)
  1. SIN_URL          una afirmacion CONFIRMADO sin `fuente_url`.
  2. SIN_CITA         CONFIRMADO sin cita (vacia o de menos de MIN_CITA caracteres).
  3. CITA_NO_LITERAL  la cita no aparece tal cual en la fuente. Con cifras o sin ellas:
                      si la frase no esta, la fuente no respalda la frase. Es el caso del
                      28-10-2026 — la cita decia "70 % dentro del termino para responder el
                      pliego" y el art. 651 dice "70 % ... dentro de los dos meses
                      siguientes a la notificacion de la sancion". Se copia literal con
                      `--fuente`, o se corrige la afirmacion.

AVISA (no bloquea)
  - fuente 403/404/timeout, PDF escaneado, pagina vacia.
  - cita no literal pero con las cifras presentes: parafrasis razonable.
  - cita sin cifras y no literal: nada que contrastar mecanicamente.

MODOS
  --fuente URL          imprime el texto REAL de la pagina para citar de ahi.
  --verificar ARCHIVO   aplica la compuerta sobre <tarea>_verificacion.json
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
import zlib

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120 Safari/537.36")
TIMEOUT = 45
CACHE = "data/cache_fuentes"
MIN_CITA = 30
VENTANA = 90

VACIAS = {
    "de", "la", "el", "los", "las", "un", "una", "unos", "unas", "y", "o", "que", "en",
    "a", "al", "del", "se", "su", "sus", "por", "para", "con", "sin", "es", "son", "ser",
    "como", "mas", "pero", "si", "no", "lo", "le", "les", "ya", "muy", "este", "esta",
    "estos", "estas", "ese", "esa", "aquel", "entre", "sobre", "hasta", "desde", "cuando",
    "donde", "cual", "cuales", "tiene", "tienen", "hace", "hacen", "puede", "pueden",
    "debe", "deben", "todo", "toda", "todos", "todas", "otro", "otra", "mismo", "misma",
    "art", "ley", "num", "nro", "segun", "tambien", "solo", "tan", "cada", "sido",
    "sancion", "sanciones", "reduce", "reducir", "reduccion", "reducida", "suma", "sumas",
    "determinada", "determinado", "previsto", "prevista", "numeral", "literal", "presente",
    "parrafo", "inciso", "norma", "normas", "obligacion", "obligado", "obligada",
    "tributario", "tributaria", "informacion", "informar", "correspondiente", "respecto",
    "conforme", "establecido", "establecida", "dispuesto", "aplicar", "aplicable",
    "caso", "casos", "partir", "dentro", "antes", "despues", "tanto", "cuanto",
}

CIFRA = re.compile(
    r"(?<![\w.])("
    r"\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?"
    r"|\d+(?:[.,]\d+)?\s*%"
    r"|\d+(?:[.,]\d+)?\s*uvt"
    r"|\$\s*\d+(?:[.,]\d+)?"
    r"|art(?:iculo)?\.?\s*\d+[a-z]?(?:-\d+)?"
    r"|\b(?:19|20)\d{2}\b"
    r")", re.I)


def _sin_acentos(s: str) -> str:
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def _norm(s: str) -> str:
    s = _sin_acentos(s)
    s = re.sub(r"[«»\"“”'’`´]", " ", s)
    s = re.sub(r"(\d)\s+%", r"\1%", s)
    s = re.sub(r"(\d)\s*uvt", r"\1uvt", s, flags=re.I)
    s = re.sub(r"[^a-z0-9%$]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _raiz(p: str) -> str:
    return p[:6]


def _palabras(s: str) -> list[str]:
    return [p for p in _norm(s).split()
            if len(p) > 4 and p not in VACIAS
            and not re.fullmatch(r"[0-9%$.,]+", p)]


def _limpiar(pagina: str) -> str:
    pagina = re.sub(r"<script.*?</script>", " ", pagina, flags=re.S | re.I)
    pagina = re.sub(r"<style.*?</style>", " ", pagina, flags=re.S | re.I)
    pagina = re.sub(r"<br\s*/?>", "\n", pagina, flags=re.I)
    pagina = re.sub(r"</(p|div|li|tr|h[1-6]|blockquote|td)>", "\n", pagina, flags=re.I)
    pagina = re.sub(r"<[^>]+>", " ", pagina)
    pagina = html.unescape(pagina)
    out = []
    for ln in pagina.splitlines():
        ln = re.sub(r"[ \t\xa0]+", " ", ln).strip()
        if ln:
            out.append(ln)
    return "\n".join(out)


def _texto_pdf(datos: bytes) -> str:
    trozos: list[str] = []
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", datos, re.S):
        crudo = m.group(1)
        for intento in (crudo, crudo.strip(b"\r\n")):
            try:
                des = zlib.decompress(intento)
            except Exception:
                continue
            for t in re.finditer(rb"\((?:\\.|[^\\()])*\)", des):
                s = t.group(0)[1:-1]
                s = re.sub(rb"\\([()\\])", rb"\1", s)
                try:
                    trozos.append(s.decode("latin-1"))
                except Exception:
                    pass
            break
    return " ".join(trozos)


def _bajar(url: str, cache_dir: str = CACHE) -> tuple[str, str | None, bool]:
    os.makedirs(cache_dir, exist_ok=True)
    clave = re.sub(r"[^a-zA-Z0-9]+", "_", url)[-110:]
    ruta = os.path.join(cache_dir, clave + ".txt")
    marca = ruta + ".pdf"
    if os.path.exists(ruta) and os.path.getsize(ruta) > 200:
        return open(ruta, encoding="utf-8").read(), None, os.path.exists(marca)

    rq = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept-Language": "es-CO,es;q=0.9,es;q=0.8",
        "Accept": "text/html,application/xhtml+xml,application/pdf,*/*",
    })
    try:
        with urllib.request.urlopen(rq, timeout=TIMEOUT) as r:
            datos = r.read()
            charset = r.headers.get_content_charset() or "utf-8"
            ctype = (r.headers.get("Content-Type") or "").lower()
    except urllib.error.HTTPError as e:
        return "", f"HTTP {e.code}", False
    except Exception as e:
        return "", f"no se pudo abrir ({type(e).__name__})", False

    es_pdf = "pdf" in ctype or datos[:5] == b"%PDF-"
    if es_pdf:
        texto = _texto_pdf(datos)
        if len(_norm(texto)) < 400:
            return "", "PDF sin texto extraible (escaneado)", True
        open(marca, "w").write("pdf")
    else:
        try:
            pagina = datos.decode(charset, "ignore")
        except LookupError:
            pagina = datos.decode("utf-8", "ignore")
        texto = _limpiar(pagina)
        if len(_norm(texto)) < 200:
            return "", "la fuente devolvio muy poco texto", False

    open(ruta, "w", encoding="utf-8").write(texto)
    return texto, None, es_pdf


def _cifras_de(texto: str) -> list[str]:
    out = []
    for m in CIFRA.finditer(texto or ""):
        c = m.group(1).strip()
        cn = _sin_acentos(c)
        if ("%" in c or "uvt" in cn or "$" in c or cn.startswith("art")
                or re.fullmatch(r"(19|20)\d{2}", c)
                or re.match(r"^\d{1,3}(?:[.,]\d{3})+", c)):
            out.append(c)
    return out


def _cita_de(a: dict) -> str:
    return (a.get("cita_textual") or a.get("cita") or "").strip()


def _verificar_cifra(cifra: str, cita_norm: str, pagina_norm: str,
                     pagina_cruda: str, es_pdf: bool) -> tuple[bool, str]:
    cn = _norm(cifra)
    if not cn:
        return True, ""

    posiciones = [m.start() for m in re.finditer(re.escape(cn), pagina_norm)]
    if not posiciones:
        return False, f"{cifra}: no aparece en la fuente"

    if cn.startswith("art") or re.fullmatch(r"(19|20)\d{2}", cn):
        return True, ""

    idx = cita_norm.find(cn)
    if idx < 0:
        return True, ""
    ventana = cita_norm[max(0, idx - VENTANA):idx + len(cn) + VENTANA]
    propias = {_raiz(p) for p in _palabras(ventana)}
    if not propias:
        return True, ""

    mejor = 0
    for pos in posiciones:
        alrededor = _norm(pagina_cruda[max(0, pos - VENTANA):pos + len(cn) + VENTANA])
        comunes = len(propias & {_raiz(p) for p in _palabras(alrededor)})
        mejor = max(mejor, comunes)

    if mejor:
        return True, ""
    if es_pdf:
        return True, f"{cifra}: presente en el PDF, contexto no contrastable"
    faltan = sorted(propias)[:3]
    return False, (f"{cifra}: aparece en la fuente, pero no junto a su contexto "
                   f"(faltan: {', '.join(faltan)})")


def verificar(ruta: str, cache_dir: str = CACHE) -> dict:
    try:
        ver = json.load(open(ruta, encoding="utf-8"))
    except Exception as e:
        return {"ok": False, "problemas": [f"no se pudo leer la verificacion: {e}"],
                "detalle": [], "avisos": [], "verificadas": 0}

    problemas: list[str] = []
    avisos: list[str] = []
    detalle: list[dict] = []
    cache: dict[str, tuple[str, str | None, bool]] = {}
    verificadas = 0

    for a in ver.get("afirmaciones") or []:
        if a.get("veredicto") != "CONFIRMADO":
            continue
        url = (a.get("fuente_url") or "").strip()
        cita = _cita_de(a)
        etiqueta = str(a.get("afirmacion"))[:90]
        base = {"afirmacion": etiqueta, "url": url}

        if not url:
            problemas.append(f"sin fuente_url: «{etiqueta}»")
            detalle.append({**base, "resultado": "SIN_URL"})
            continue
        if len(cita) < MIN_CITA:
            problemas.append(f"cita vacia o de {len(cita)} caracteres: «{etiqueta}»")
            detalle.append({**base, "resultado": "SIN_CITA"})
            continue

        if url not in cache:
            cache[url] = _bajar(url, cache_dir)
        texto, err, es_pdf = cache[url]
        if err:
            avisos.append(f"{err} · «{etiqueta}»")
            detalle.append({**base, "resultado": "NO_COMPROBABLE", "motivo": err})
            continue

        pagina_norm = _norm(texto)
        cita_norm = _norm(cita)
        if cita_norm and cita_norm in pagina_norm:
            verificadas += 1
            detalle.append({**base, "resultado": "CITA_LITERAL"})
            continue

        # La cita no es literal. Antes de bloquear se prueba por tramos: el HTML a veces
        # parte una frase en dos nodos y el texto limpio la junta mal.
        tramos = [t for t in re.split(r"[.;:]\s+", cita) if len(_norm(t)) >= 40]
        if tramos and all(_norm(t) in pagina_norm for t in tramos):
            verificadas += 1
            detalle.append({**base, "resultado": "CITA_LITERAL_POR_TRAMOS"})
            continue

        # Una fuente a la que no se pudo entrar, o un PDF cuyo texto sale desordenado, no
        # prueba que la cita sea falsa: se avisa y se deja pasar.
        if es_pdf:
            avisos.append(f"PDF: cita no literal, contexto no contrastable · «{etiqueta}»")
            detalle.append({**base, "resultado": "PDF_NO_CONTRASTABLE"})
            continue

        # Cita parafraseada contra una pagina que si se pudo leer: no es una cita.
        #
        # Se decidio asi despues de intentar lo contrario. El 28-10-2026 la cita falsa del
        # art. 651 ("70 % dentro del termino para responder el pliego") paso todos los
        # filtros por cifras y por proximidad de palabras, porque la propia pagina del
        # Estatuto trae un resumen que repite "50 % o 70 % ... antes del pliego de cargos".
        # Ninguna heuristica de cercania distingue una cita real de una parafrasis que usa
        # las mismas cifras. Lo que si es inequivoco: si la frase no esta en la fuente, la
        # fuente no respalda esa frase. Se copia literal con scripts/citas.py --fuente, o
        # se cambia la afirmacion para que diga lo que la fuente dice.
        faltan = [c for c in _cifras_de(cita)
                  if not re.search(re.escape(_norm(c)), pagina_norm)]
        detalle_txt = (f"cifras que no estan en la fuente: {', '.join(faltan[:4])}"
                       if faltan else "la fuente se leyo, pero la frase no aparece en ella")
        problemas.append(f"cita no literal: «{etiqueta}» → {detalle_txt}")
        detalle.append({**base, "resultado": "CITA_NO_LITERAL",
                        "cifras_faltantes": faltan, "cita": cita[:200]})

    return {"ok": not problemas, "problemas": problemas, "detalle": detalle,
            "avisos": avisos, "verificadas": verificadas}


def main() -> int:
    ap = argparse.ArgumentParser(description="Lee la fuente real y verifica citas y cifras.")
    ap.add_argument("--fuente", metavar="URL")
    ap.add_argument("--grep")
    ap.add_argument("--verificar", metavar="JSON")
    ap.add_argument("--cache", default=CACHE)
    ap.add_argument("--max", type=int, default=6000)
    a = ap.parse_args()

    if a.fuente:
        texto, err, _ = _bajar(a.fuente, a.cache)
        if err:
            print(f"✗ {err}: {a.fuente}")
            return 1
        lineas = texto.splitlines()
        if a.grep:
            pat = _norm(a.grep)
            lineas = [ln for ln in lineas if pat and pat in _norm(ln)]
            if not lineas:
                print(f"(sin coincidencias para «{a.grep}». Prueba una palabra mas corta.)")
                return 2
        salida = "\n".join(lineas)
        print(f"=== TEXTO REAL DE {a.fuente} (copia la cita LITERAL de aqui) ===")
        print(salida[:a.max])
        if len(salida) > a.max:
            print(f"\n[...{len(salida)-a.max} caracteres mas; acota con --grep]")
        return 0

    if a.verificar:
        r = verificar(a.verificar, a.cache)
        marcas = {"CITA_LITERAL": "✓", "CITA_LITERAL_POR_TRAMOS": "✓",
                  "PDF_NO_CONTRASTABLE": "?", "SIN_URL": "✗", "SIN_CITA": "✗",
                  "CITA_NO_LITERAL": "✗", "NO_COMPROBABLE": "?"}
        for d in r["detalle"]:
            print(f"{marcas.get(d['resultado'], '?')} [{d['resultado']}] {d['afirmacion']}")
        for w in r["avisos"]:
            print(f"  ? {w}")
        print()
        if r["ok"]:
            print(f"✓ {r['verificadas']} afirmaciones comprobadas contra su fuente")
            return 0
        print(f"✗ {len(r['problemas'])} afirmaciones no se sostienen:")
        for p in r["problemas"]:
            print("  ·", p)
        return 1

    ap.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
