# Estación 4 — Checklist QA pre-publicación (Colombia)

Se corre sobre cada borrador de `data/drafts/`. Fallo en **Críticos** = 🔴 **ROJO**.
Fallo en **Importantes** = 🟡 **AMARILLO**. Nice-to-have no afecta el semáforo.

> ⚙️ **La implementación que manda es `scripts/qa.py`.** Este documento explica el criterio;
> el código es el que calcula el semáforo. Se automatizaron a código las pruebas críticas e
> importantes, incluidas las que antes solo se revisaban a ojo:
>
> | Prueba automatizada | Por qué |
> |---|---|
> | **Keyword exacta en los 6 lugares** (con conectores) | "salario mínimo Colombia" **no** cuenta si la keyword es "salario mínimo en Colombia" |
> | **Densidad de keyword escalada según su longitud** | Rank Math da puntaje completo ahí; >2,5 % es señal de mala calidad |
> | **Desglose de cargas sin presentar un total patronal único** | salud 8,5 % + pensión 12 % + ARL variable + caja 4 % + SENA 2 % + ICBF 3 % |
> | **Guardián de enlaces**: ninguna landing de producto que no exista en COL | `/colombia/erp/` da **404** — Alegra no tiene ERP en Colombia |
> | **Desglose de cargas leído del artículo** | evita que el QA valide contra una constante equivocada |
>
> Un semáforo **declarado por el productor no vale**: el LLM se autoevalúa de más. Se calcula.

**Dos pasadas obligatorias:**

- **Pasada A — editorial**: audita el HTML completo contra los checklists.
- **Pasada B — factual**: contrasta cada cifra, formulario y fecha contra `regulatory-facts.md`
  y las fuentes oficiales citadas.

> **Sin gate humano previo.** El agente produce el brief y el borrador en la misma corrida. El
> humano aprueba **al final**, en el draft de WordPress. No existe un paso de "esperar sign-off".

---

## 🔴 Críticos (falla ⇒ ROJO)

- [ ] Cifras verificadas contra `regulatory-facts.md`: **IVA 19 %**, **renta personas jurídicas 35 %**,
      **tarifas marginales de renta de personas naturales (art. 241 ET)**, **aportes salud 12,5 %
      (8,5/4) y pensión 16 % (12/4)**, con fuente oficial.
- [ ] Formularios oficiales de la DIAN: `110`, `210`, `300`, `350`, `490` y la planilla `PILA`.
      ❌ No trasladar formularios de otros países como `D-101`, `D-150`, `IR-1`, `IR-2`, `IT-1`, `IT-2` o `ATV`.
- [ ] Los formularios colombianos se nombran como **110, 210, 300, 350 y 490**; no importar nomenclaturas extranjeras.
- [ ] El **MUISCA** aparece como portal vigente cuando el tema requiere un trámite.
- [ ] Todo dato normativo cita fuente oficial: `dian.gov.co`, `mintrabajo.gov.co`, `minsalud.gov.co`,
      `ugpp.gov.co`, `minhacienda.gov.co`, `funcionpublica.gov.co`.
- [ ] UTMs completas con `utm_campaign=col-ie-<slug>-tmd_blog` y **URL destino con `www`**.
- [ ] **Cero voseo** en todo el artículo (revisar incluso los CTAs). Colombia no vosea.
- [ ] Cero terminología de otros países (SAT, DGII, SUNAT, AEAT, ITBIS, IGV, CFDI, NCF, e-CF, CCSS, MTSS).
- [ ] **No hay tabla de desglose por rubro** de las cargas patronales presentada como un total único:
      salud 8,5 % + pensión 12 % + ARL variable + caja 4 % + SENA 2 % + ICBF 3 %; la exoneración del
      art. 114-1 ET cubre SENA, ICBF y salud del empleador (<10 SMLMV), **no** pensión, ARL ni caja.
- [ ] Usar **MUISCA (DIAN)** y no ATV/TRIBU/OFV; ninguna referencia a otro portal fiscal.
- [ ] Todas las URLs de interlink existen realmente en el sitemap.
- [ ] El artículo no canibaliza la keyword de un artículo ya publicado.
- [ ] **Slug de la URL sin referencia a un año**, salvo contenido anual como salario mínimo.
- [ ] **FAQ**: si corresponde al tema, bloque Rank Math con las mismas preguntas y respuestas del artículo.
- [ ] **Imagen destacada** generada y asignada (`featured_media` con ID real) + **alt con keyword**.
- [ ] **Reforma tributaria 2026 = proyecto de ley, no ley vigente.** Si se menciona, aclarar que está
      en trámite (no presentar sus tarifas como aprobadas).
- [ ] **Salario mínimo 2026 = transitorio** (Decreto 159 de 2026, con el Decreto 1469 suspendido por
      el Consejo de Estado). Aclararlo si se cita la cifra.

## 🟡 Importantes (falla ⇒ AMARILLO)

- [ ] **"Tú" en TODO el artículo** (cuerpo, subtítulos, notas, checklists, CTAs y FAQs). La línea IE COL
      tutea; el usted queda para el archivo histórico.
- [ ] CTAs con **"Tú" + imperativo**.
- [ ] **Wrapper CSS declarado una sola vez**, en el primer bloque `wp:html`, acotado a `.ie-num`.
- [ ] Todos los componentes envueltos en `<div class="ie-num">` (sistema visual por clases).
- [ ] **Mínimo 3 componentes visuales ricos** usados (box, big, grid, card, alert, warning, danger,
      temporary, table, flow, decision, check, cta, related).
- [ ] **Respuesta rápida** (`.box` + `.big`) dentro de los primeros 300 palabras.
- [ ] **5-8 FAQs en H3**, con contenido coincidente con el schema FAQPage.
- [ ] **5-13 H2** en total (mediana medida del blog COL: 10).
- [ ] **1-2 Warning o Alert** con dato verificado.
- [ ] Sección **"Fuentes oficiales"** con **5-8 enlaces**.
- [ ] Bloque **"En resumen"** al cierre.
- [ ] **CTA final** con el producto Alegra correcto.
- [ ] **Related** con 4-6 enlaces al cierre.
- [ ] Emojis **solo** en Nota importante, Le puede interesar y #TipAlegra.
- [ ] `meta_description` ≤ 155 caracteres.
- [ ] Slug en kebab-case, sin tildes, máx. 6 palabras, con la keyword.
- [ ] H1 con keyword y sin emojis.

## ⚪ Nice-to-have (no afecta semáforo)

- [ ] Lead magnet con popup si el tema aplica.
- [ ] Interlinks internos en el cuerpo (3-5) además del bloque Related.
- [ ] Fórmula destacada si el tema incluye cálculos.
- [ ] Resumen ≤ 300 caracteres para newsletter.

---

## Salida del QA

`data/drafts/task_XXX_qa.json`:

```json
{
  "tarea_id": "task_001",
  "semaforo": "VERDE | AMARILLO | ROJO",
  "pasada_a_editorial": {
    "criticos_fallidos": [],
    "importantes_fallidos": [],
    "nice_to_have_fallidos": []
  },
  "pasada_b_factual": {
    "cifras_verificadas": [{"dato": "IVA 19%", "fuente": "regulatory-facts.md §1", "ok": true}],
    "formularios_revisados": [{"mencion": "300", "ok": true}],
    "correcciones_aplicadas": []
  },
  "razon_rojo": null,
  "acciones_sugeridas": [],
  "recomendacion": "publicar_draft | publicar_draft_con_flag | no_publicar"
}
```

### Reglas de decisión

- **VERDE** → pasa a Estación 5 (publicación como draft).
- **AMARILLO** → pasa a Estación 5 con flag + notificación detallada a Google Chat #ie-col.
- **ROJO** → **NO publica**. Se notifica con la razón y se espera decisión humana.

> El agente **nunca** se auto-aprueba un ROJO. Es la única excepción a la autonomía total:
> el sistema produce y publica drafts solo, pero un borrador marcado ROJO se detiene.

### Nota sobre los formularios DIAN

`110`, `210`, `300`, `350` y `490` son las denominaciones oficiales vigentes de las declaraciones
tributarias en Colombia (renta, IVA, retención en la fuente, etc.), con el portal MUISCA de la DIAN.
No marcarlas como nomenclatura obsoleta, y no importar `IR-1`, `IT-1`, `D-101` ni `ATV` (de otros países).
