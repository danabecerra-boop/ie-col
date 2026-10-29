#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cierra un draft IE COL: agrega el bloque «related» y el schema FAQPage.

Por qué existe: el productor (LLM) tiende a declarar VERDE sin cumplir el checklist.
Esto aplica los dos remates que el QA marca como importantes, sin tocar el cuerpo.

Uso: python3 scripts/cerrar_draft.py --task task_001
"""
import json, os, re, argparse, base64, urllib.request, html

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://blog.alegra.com/colombia"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

RELACIONADOS = [
    "cargas-sociales-seguridad-social-colombia",
    "jornada-laboral-en-colombia",
    "que-son-las-cesantias-calculo",
    "impuesto-al-salario-colombia",
]

def env_var(k):
    p = os.path.join(HOME, ".env")
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            line = line.strip()
            if line.startswith(k + "="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""

def wp_auth():
    u, pw = env_var("WP_USER"), env_var("WP_APP_PASSWORD")
    if pw and len(pw) > 30:
        try:
            dec = base64.b64decode(pw + "=" * (-len(pw) % 4)).decode()
            if ":" in dec:
                u, pw = dec.split(":", 1)
        except Exception:
            pass
    return "Basic " + base64.b64encode(f"{u}:{pw}".encode()).decode()

def titulo_real(slug):
    try:
        r = urllib.request.Request(
            f"{BASE}/wp-json/wp/v2/posts?slug={slug}&_fields=title,link",
            headers={"User-Agent": UA, "Authorization": wp_auth()})
        b = json.loads(urllib.request.urlopen(r, timeout=45).read())
        if b:
            return html.unescape(re.sub("<[^>]+>", "", b[0]["title"]["rendered"])), b[0]["link"]
    except Exception:
        pass
    return slug.replace("-", " ").capitalize(), f"{BASE}/{slug}/"

def bloque_related(slugw):
    filas = []
    for s in RELACIONADOS:
        t, link = titulo_real(s)
        filas.append(f'  <a href="{link}">{html.escape(t)}</a>')
    return ("<!-- wp:html -->\n"
            f'<div class="{slugw}">\n'
            '<div class="box">\n'
            '<div class="head"><span class="tag">Siga leyendo</span>'
            '<h3>También puede interesarle en IE Colombia</h3></div>\n'
            '<div class="body">\n'
            '<div class="related">\n' + "\n".join(filas) + "\n</div>\n"
            "</div>\n</div>\n</div>\n"
            "<!-- /wp:html -->")

def schema_faqpage(faqs, url):
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": f["pregunta"],
             "acceptedAnswer": {"@type": "Answer", "text": f["respuesta"]}}
            for f in faqs
        ],
        "url": url,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", default="task_001")
    a = ap.parse_args()
    p = os.path.join(HOME, "data", "drafts", f"{a.task}.json")
    d = json.load(open(p, encoding="utf-8"))
    h = d.get("html", "")

    # DOM real: no wrapper CSS contract; preserve producer HTML.
    slugw = ""

    cambios = []
    # OJO: el productor muchas veces YA trae un bloque de interlinks al cierre.
    # Antes se añadía otro → el artículo quedaba con dos secciones de enlaces
    # duplicadas. Ahora se detecta y solo se pone el encabezado que falte.
    ya_tiene_related = bool(re.search(r'class="related"', h, re.I))
    ya_tiene_cierre = "también puede interesarle" in h.lower()

    # DOM real no usa un bloque related universal; no inyectar clases heredadas.

    faqs = d.get("faqs") or []
    url = f"{BASE}/" + (d.get("slug") or "")
    if faqs and not d.get("faq_schema_jsonld"):
        d["faq_schema_jsonld"] = schema_faqpage(faqs, url)
        cambios.append(f"schema FAQPage con {len(faqs)} preguntas")

    d["html"] = h
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"draft cerrado: {a.task}")
    for c in cambios:
        print(f"  + {c}")
    if not cambios:
        print("  (nada que agregar)")

if __name__ == "__main__":
    main()
