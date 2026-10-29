#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Control positivo y negativo del QA de IE COL.

Por qué existe: un QA que nunca aprueba es tan inútil como uno que siempre
aprueba, y ninguno de los dos se detecta leyendo el código. Este archivo
construye a mano un artículo que CUMPLE el estándar medido del blog COL y
verifica que el QA le dé VERDE; después le rompe una cosa a la vez y verifica
que cada ruptura se detecte por el motivo correcto.

OJO: el fixture es de COLOMBIA (ie-num, DIAN, UVT, pesos). El fixture original
era un artículo dominicano (data-ie, DGII, TSS, RD$) y el QA de Colombia lo
rechazaba con razón — el «control positivo» estaba probando el país equivocado
y hacía imposible que este test pasara.

Uso:
    python3 scripts/test_qa.py

Si algo falla aquí, el QA está mal calibrado y NO se debe publicar nada:
primero se arregla la compuerta, después se corre el pipeline.
"""
import copy
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qa import revisar

HOME = os.environ.get("IE_COL_HOME") or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

KW = "retención en la fuente"
SLUG = "tabla-de-retencion-en-la-fuente"
CTA = ("https://www.alegra.com/colombia/nomina-electronica/?utm_source=blog_alegra"
       "&amp;utm_medium=referral&amp;utm_campaign=col-ie-" + SLUG + "-tmd_blog")

HOJA = """<style>
.ie-num{--navy:#18283f;--aqua:#00d6bc;--lime:#a8e62e;--light:#f8fafc;--border:#e5eded;--text:#26384d;--muted:#667587;
  font-family:inherit;color:var(--text);line-height:1.65}
.ie-num .box{background:#fff;border:1px solid var(--border);border-radius:14px;overflow:hidden;margin:28px 0}
.ie-num .head{background:var(--navy);padding:20px 24px}
.ie-num .head h3{color:#fff;margin:8px 0 0;font-size:20px}
.ie-num .tag{display:inline-block;padding:5px 11px;border-radius:30px;background:var(--aqua);
  color:var(--navy);font-size:12px;font-weight:800;text-transform:uppercase}
.ie-num .body{padding:22px 24px}
.ie-num .grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ie-num .card{background:var(--light);border:1px solid var(--border);border-radius:12px;padding:16px}
.ie-num .big{font-size:28px;font-weight:800;color:var(--navy)}
.ie-num .alert{background:#fff7e5;border-left:4px solid #d99b00;padding:16px;border-radius:8px;margin:24px 0}
.ie-num .table-wrap{overflow-x:auto}
.ie-num .table-wrap table{min-width:720px;width:100%;border-collapse:collapse}
.ie-num .cta{background:var(--navy);color:#fff;border-radius:14px;padding:22px 24px;margin:30px 0}
.ie-num .related{background:var(--light);border:1px solid var(--border);border-radius:12px;padding:20px;margin:28px 0}
@media(max-width:780px){.ie-num .grid-2{grid-template-columns:1fr}}
</style>"""


def _cuerpo():
    """Las secciones del artículo, en el orden que exige el cierre obligatorio."""
    return """
<!-- wp:heading -->
<h2 class="wp-block-heading">Qué es la retención en la fuente y por qué te descuenta la nómina</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>La retención en la fuente por salarios es el mecanismo con el que el empleador descuenta el impuesto de renta antes de pagarte. No es un descuento de seguridad social ni un aporte: es un anticipo del impuesto. Si tienes un negocio con empleados, tu obligación es practicarla cada mes y declararla ante la DIAN.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Cómo se calcula la retención en la fuente paso a paso</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>El cálculo arranca en el salario menos los aportes obligatorios de salud y pensión del trabajador, y menos las deducciones que la ley permite. Ese resultado se convierte en UVT para ubicarlo en la tabla del Estatuto Tributario. Necesitas la UVT vigente, porque es la unidad sobre la que está escrita toda la tabla.</p>
<!-- /wp:paragraph -->

<!-- wp:html -->
<div class="ie-num">
<div class="box">
  <div class="head">
    <span class="tag">Dato clave</span>
    <h3>Las dos cifras que necesitas antes de calcular</h3>
  </div>
  <div class="body">
    <div class="grid-2">
      <div class="card"><div class="big">$52.374</div><p>UVT 2026</p></div>
      <div class="card"><div class="big">$249.095</div><p>Auxilio de transporte 2026</p></div>
    </div>
  </div>
</div>
</div>
<!-- /wp:html -->

<!-- wp:heading -->
<h2 class="wp-block-heading">La tabla de retención en la fuente en UVT</h2>
<!-- /wp:heading -->

<!-- wp:html -->
<div class="ie-num">
<div class="table-wrap">
<table><thead><tr><th>Rango en UVT</th><th>Tarifa marginal</th></tr></thead>
<tbody>
<tr><td>0 a 95 UVT</td><td>0 %</td></tr>
<tr><td>95 a 150 UVT</td><td>19 %</td></tr>
<tr><td>150 a 360 UVT</td><td>28 %</td></tr>
<tr><td>360 a 640 UVT</td><td>33 %</td></tr>
<tr><td>640 a 945 UVT</td><td>35 %</td></tr>
<tr><td>945 a 2.300 UVT</td><td>37 %</td></tr>
<tr><td>Más de 2.300 UVT</td><td>39 %</td></tr>
</tbody></table>
</div>
</div>
<!-- /wp:html -->

<!-- wp:paragraph -->
<p>La tarifa se aplica por tramos sobre el excedente, no sobre el total. Si aplicas la tarifa del tramo al salario completo, el resultado te va a dar más alto de lo que corresponde y le vas a retener de más a tu empleado.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Qué se resta antes de aplicar la retención en la fuente</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Antes de llegar a la tabla se descuentan los aportes del trabajador a salud y pensión, que son obligatorios y están reglados por la Ley 100 de 1993. Sumados, los dos aportes del empleado son 8 % del salario: 4 % de salud y 4 % de pensión. Si confundes estos aportes con el impuesto, el cálculo queda mal desde el primer paso.</p>
<!-- /wp:paragraph -->

<!-- wp:html -->
<div class="ie-num">
<div class="alert">
<p><strong>Ojo con esto:</strong> los aportes del empleado y las cargas del empleador son cosas distintas. El empleador paga salud, pensión, ARL, caja de compensación, SENA e ICBF —cada concepto por separado, con su propia tarifa—. Nunca los presentes como un porcentaje único: no existe una sola tarifa patronal en Colombia.</p>
</div>
</div>
<!-- /wp:html -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Ejemplo con un salario de $3.000.000</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Con un salario mensual de $3.000.000, los aportes del trabajador a salud y pensión suman $240.000. La base queda en $2.760.000. Al dividir por la UVT de $52.374 obtienes 52,7 UVT, que cae en el primer rango: no hay retención. Con $6.000.000 la base ya supera las 95 UVT y ahí sí aparece el descuento.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Errores frecuentes al declarar la retención en la fuente</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>El error más caro es declarar sin haber retenido, porque la DIAN te cobra lo que debiste retener más sanción e intereses. El segundo es no incluir los pagos indirectos: comisiones, horas extras y bonificaciones habituales también forman parte de la base. El tercero es arrastrar la UVT del año anterior, que cambia cada enero.</p>
<!-- /wp:paragraph -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Cómo automatizar la retención en la fuente</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Si haces este cálculo a mano cada mes para diez empleados, el riesgo de error crece con el número de personas. Un sistema de nómina toma la UVT vigente, aplica la tabla por tramos y guarda el histórico de cada retención practicada, que es justo lo que necesitas el día de una revisión.</p>
<!-- /wp:paragraph -->

<!-- wp:html -->
<div class="ie-num">
<div class="cta">
<p><strong>Calcula la retención de tu equipo sin hacer cuentas a mano</strong></p>
<p><a href=\"""" + CTA + """\">Prueba Alegra Nómina gratis</a></p>
</div>
</div>
<!-- /wp:html -->

<!-- wp:rank-math/faq-block {"questions":[{"id":"faq-1","title":"\\u00bfCu\\u00e1nto es la retenci\\u00f3n en la fuente por salarios?","content":"Depende del salario en UVT. Hasta 95 UVT no hay retenci\\u00f3n; por encima se aplica la tabla del Estatuto Tributario por tramos.","visible":true}]} -->
<div class="wp-block-rank-math-faq-block"><div class="rank-math-faq-item"><h3 class="rank-math-question">¿Cuánto es la retención en la fuente por salarios?</h3><div class="rank-math-answer">Depende del salario en UVT. Hasta 95 UVT no hay retención; por encima se aplica la tabla del Estatuto Tributario por tramos.</div></div></div>
<!-- /wp:rank-math/faq-block -->

<!-- wp:html -->
<div class="ie-num">
<div class="related">
<p><strong>También puede interesarte:</strong> <a href="https://blog.alegra.com/colombia/como-calcular-la-nomina/">cómo calcular la nómina</a> y <a href="https://blog.alegra.com/colombia/aportes-a-seguridad-social/">aportes a seguridad social</a>.</p>
</div>
</div>
<!-- /wp:html -->

<!-- wp:heading -->
<h2 class="wp-block-heading">Fuentes oficiales consultadas</h2>
<!-- /wp:heading -->

<!-- wp:paragraph -->
<p>Todas las cifras de este artículo salen del Estatuto Tributario y de las fuentes de la DIAN.</p>
<!-- /wp:paragraph -->

<!-- wp:list -->
<ul>
<li><a href="https://www.dian.gov.co/normatividad/Paginas/default.aspx" rel="nofollow">DIAN: normatividad tributaria vigente</a>.</li>
<li><a href="https://normograma.dian.gov.co/" rel="nofollow">DIAN: normograma del Estatuto Tributario</a>.</li>
</ul>
<!-- /wp:list -->"""


def articulo_que_cumple():
    """Un artículo mínimo que respeta TODO lo que el QA exige del blog COL real.

    No es un artículo publicable (le falta sustancia), es una jaula de pruebas:
    cada pieza existe para que un check concreto pueda pasar. Los hechos son los
    de `data/regulatory-facts.md` (UVT $52.374, auxilio $249.095, art. 241 ET).
    """
    # Relleno hasta el mínimo medido del blog (1.800 palabras). OJO: el relleno
    # NO puede repetir la keyword — un relleno que la repite sesenta veces
    # dispara la densidad y el control positivo falla por culpa del fixture.
    frases = [
        "La unidad de valor tributario se actualiza cada año y arrastra toda la tabla consigo.",
        "El empleador actúa como agente de retención y responde por lo que dejó de descontar.",
        "Las comisiones habituales también forman parte de la base del cálculo mensual.",
        "Conviene conservar el histórico de cada descuento practicado durante el año.",
        "Un error de un solo peso se corrige con una declaración de ajuste el mes siguiente.",
        "Las deducciones permitidas son pocas y están tasadas en la ley, no en la costumbre.",
        "La base se anualiza en algunos casos para ubicar el tramo con más precisión.",
        "El tope de los aportes obligatorios se actualiza con el salario del trabajador.",
        "La conciliación anual evita sorpresas cuando llega el momento de declarar.",
        "Los ingresos extraordinarios se suman antes de ubicar el rango correspondiente.",
    ]
    palabras_relleno = len(" ".join(frases).split())
    n = max(1, int(1500 / palabras_relleno))
    relleno = " ".join(frases * n)

    html = ("""<!-- wp:paragraph -->
<p>Si tienes empleados a cargo, la retención en la fuente es una de esas obligaciones que no puedes dejar para el final del mes. Se calcula sobre el salario, se descuenta antes de pagar y se declara ante la DIAN. Aquí tienes la mecánica completa, con las cifras vigentes y un ejemplo resuelto.</p>
<!-- /wp:paragraph -->

<!-- wp:paragraph -->
<p>Respuesta rápida: la retención en la fuente por salarios es el anticipo del impuesto de renta que el empleador descuenta cada mes. Se calcula restando los aportes obligatorios del trabajador y ubicando el resultado, en UVT, dentro de la tabla del artículo 241 del Estatuto Tributario.</p>
<!-- /wp:paragraph -->
""" + HOJA + _cuerpo() + """

<!-- wp:paragraph -->
<p>""" + relleno + """</p>
<!-- /wp:paragraph -->""")

    return {
        "tarea_id": "test_positivo",
        "slug": SLUG,
        "h1": "Tabla de retención en la fuente por salarios en Colombia",
        "keyword_principal": KW,
        "meta_title": "Tabla de retención en la fuente por salarios (Colombia)",
        "meta_description": ("Tabla de retención en la fuente por salarios en Colombia: cómo se "
                             "calcula en UVT, qué se resta antes y un ejemplo resuelto paso a paso."),
        "html": html,
        "faqs": [{"pregunta": "¿Cuánto es la retención en la fuente?", "respuesta": "Depende del salario."}] * 5,
        "faq_schema_jsonld": {"@type": "FAQPage"},
        "semaforo": "VERDE",
    }


def main():
    base = articulo_que_cumple()
    r = revisar(base)

    fallos = []
    print("=" * 72)
    print("CONTROL POSITIVO — un artículo que cumple el estándar debe dar VERDE")
    print("=" * 72)
    print(f"  semáforo: {r['semaforo']}  ·  {r['palabras']} palabras  ·  "
          f"críticos {r['criticos']['ok']}/{r['criticos']['total']}  ·  "
          f"importantes {r['importantes']['ok']}/{r['importantes']['total']}")
    for f in r["fallos_criticos"]:
        print(f"  🔴 {f}")
    for f in r["fallos_importantes"]:
        print(f"  🟡 {f}")
    if r["semaforo"] != "VERDE":
        fallos.append(f"el artículo de control dio {r['semaforo']} en vez de VERDE")

    # ---------- controles negativos: cada ruptura debe detectarse ----------
    casos = [
        ("voseo", lambda d: d.update(html=d["html"].replace("tienes", "tenés")),
         "voseo"),
        ("moneda extranjera", lambda d: d.update(html=d["html"].replace(
            "$52.374", "RD$52.374")),
         "moneda extranjera"),
        ("formulario de otro país", lambda d: d.update(html=d["html"].replace(
            "la DIAN", "la DIAN en el formulario D-101")),
         "formulario de otro país"),
        ("keyword ausente del H1", lambda d: d.update(h1="Guía de nómina"),
         "H1"),
        # «nomina-electronica» SÍ es una landing válida en COL, así que no sirve
        # como caso negativo. Se usa un slug que no existe en Colombia.
        ("landing inexistente", lambda d: d.update(html=d["html"].replace(
            "colombia/nomina-electronica/", "colombia/facturacion-gratis/")),
         "landings no verificadas"),
        ("utm de otro país", lambda d: d.update(html=d["html"].replace(
            "utm_campaign=col-ie-", "utm_campaign=cri_articulo_col-ie-")),
         "otro país"),
        ("fuentes ausentes", lambda d: d.update(html=d["html"].replace(
            "Fuentes oficiales consultadas", "Para seguir leyendo")),
         "Fuentes oficiales"),
        ("wrapper de otro país", lambda d: d.update(html=d["html"].replace(
            'class="ie-num"', 'class="ie-num ie-dom-wrapper"', 1)),
         "wrapper"),
        ("slug con año", lambda d: d.update(slug="retencion-en-la-fuente-2026"),
         "slug con año"),
        ("reforma como ley vigente", lambda d: d.update(html=d["html"].replace(
            "La tarifa se aplica por tramos",
            "La reforma tributaria sube la tarifa. La tarifa se aplica por tramos")),
         "proyecto"),
        ("salario mínimo sin transitorio", lambda d: d.update(html=d["html"].replace(
            "El tope de los aportes obligatorios",
            "El salario mínimo define el tope. El tope de los aportes obligatorios")),
         "transitorio"),
        ("sin el raíz ie-num", lambda d: d.update(html=d["html"].replace(
            'class="ie-num"', 'class="ienum"')),
         "raíz"),
        ("sin tabla", lambda d: d.update(html=d["html"].replace(
            "<!-- wp:table", "<!-- wp:paragraph").replace('class="table-wrap"', 'class="tw"')),
         None),
    ]

    # El fixture tiene que ser válido ANTES de romperlo: si un replace no aplica,
    # el control negativo no prueba nada. Se comparan TODOS los campos que el QA
    # lee, no solo el HTML: un caso que solo cambia `h1` parecía no haber aplicado.
    for nombre, romper, _ in casos:
        d = copy.deepcopy(base)
        romper(d)
        if d == base:
            fallos.append(f"el control «{nombre}» no modificó el fixture: el replace no aplicó")

    print()
    print("=" * 72)
    print("CONTROLES NEGATIVOS — cada ruptura debe detectarse")
    print("=" * 72)
    for nombre, romper, esperado in casos:
        d = copy.deepcopy(base)
        romper(d)
        rr = revisar(d)
        todos = " | ".join(rr["fallos_criticos"] + rr["fallos_importantes"]).lower()
        if rr["semaforo"] == "VERDE":
            ok = False
            detalle = "no se detectó: el QA lo aprobó"
        elif esperado and esperado.lower() not in todos:
            ok = False
            detalle = f"se bloqueó, pero no por el motivo esperado ({esperado!r})"
        else:
            ok = True
            detalle = f"{rr['semaforo']} · {len(rr['fallos_criticos'])} críticos"
        print(f"  {'✓' if ok else '✗'} {nombre:34s} {detalle}")
        if not ok:
            fallos.append(f"control negativo «{nombre}»: {detalle}")

    print()
    if fallos:
        print("✗ QA MAL CALIBRADO — no se publica nada hasta arreglarlo:")
        for f in fallos:
            print(f"   · {f}")
        return 1
    print("✓ QA calibrado: aprueba lo que cumple el estándar y bloquea cada ruptura "
          "por el motivo correcto.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
