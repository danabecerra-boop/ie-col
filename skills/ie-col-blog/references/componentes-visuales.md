# Sistema visual de componentes — IE COL (`ie-num`)

Los artículos de Colombia usan el sistema visual **`ie-num`**: clases CSS dentro de una raíz
`<div class="ie-num">`, con una **hoja `<style>` acotada** en el primer bloque `wp:html`. A
diferencia de otros países del grupo (que estilizan en línea con `data-ie`), el blog COL **sí
tiene hoja de estilos propia y usa clases**. Copiar el patrón exacto de los 12 artículos IE COL
vigentes.

## Regla de forma

1. **Un componente = un bloque `wp:html`** (o un bloque nativo `wp:table`/`wp:heading`/`wp:paragraph`).
2. **Una sola etiqueta `<style>`**, acotada a `.ie-num`, dentro del **primer** bloque `wp:html`.
   El QA la bloquea como crítico si hay más de una.
3. La raíz es **`<div class="ie-num">`** — el marcador que el QA usa para identificar el sistema
   visual. NO usar `data-ie` (eso era de otro país).
4. El ancho se deja al contenedor del tema: **nunca** `width` fijo ni `position:absolute`.
5. Los bloques permitidos son **`wp:html`, `wp:paragraph` y `wp:heading`** (con
   `<h2 class="wp-block-heading">`). Nada de `wp:columns`, `wp:group` ni bloques de página.

## Paleta (medida del sitio, no inventada)

| Uso | Hex / var |
|---|---|
| Navy — fondo de cabeceras, texto fuerte | `#18283f` (`--navy`) |
| Aqua — acento principal | `#00d6bc` (`--aqua`) |
| Lime — destacados, cifras | `#a8e62e` (`--lime`) |
| Light — fondo de tarjetas | `#f8fafc` (`--light`) |
| Border — bordes | `#e5eded` (`--border`) |
| Text — texto | `#26384d` (`--text`) |
| Muted — texto secundario | `#667587` (`--muted`) |
| Alerta — fondo | `#fff7e5` |
| Peligro — fondo | `#fff0ef` |
| Confirmación — fondo | `#e8faf6` |

## Componentes (por clase)

| # | Componente | Clase | Cuándo |
|---|---|---|---|
| 1 | Dato clave | `.box` + `.head` + `.tag` + `.big` | Bloque que resuelve la duda, tras la entrada |
| 2 | Tarjetas | `.card` (`.card.soft` `.card.lime` `.card.yellow` `.card.red`) | Cifras sueltas dentro de `.grid-*` |
| 3 | Avisos | `.alert` `.warning` `.danger` `.temporary` | Excepciones, cambios de fecha, multas |
| 4 | Tabla | `.table-wrap` (o `wp:table`) | Cifras comparables |
| 5 | Pasos | `.flow` + `.flow-card` + `.num` | Proceso secuencial |
| 6 | Árbol de decisión | `.decision` + `.decision-item` | Cuando hay una bifurcación |
| 7 | Checklist | `.check` | Verificación previa a un trámite |
| 8 | CTA | `.cta` | «¿Cómo te ayuda Alegra?», un botón primario con UTM |
| 9 | Enlaces internos | `.related` | «También puede interesarte», 4-6 interlinks |

## Esqueleto mínimo (el dato clave)

```html
<!-- wp:html -->
<div class="ie-num">
<style>
.ie-num{--navy:#18283f;--aqua:#00d6bc;--lime:#a8e62e;--light:#f8fafc;--border:#e5eded;--text:#26384d;--muted:#667587;
  font-family:inherit;color:var(--text);line-height:1.65}
.ie-num .box{background:#fff;border:1px solid var(--border);border-radius:14px;overflow:hidden;margin:28px 0}
.ie-num .head{background:var(--navy);padding:20px 24px}
.ie-num .head h3{color:#fff;margin:8px 0 0;font-size:20px}
.ie-num .tag{display:inline-block;padding:5px 11px;border-radius:30px;background:var(--aqua);
  color:var(--navy);font-size:12px;font-weight:800;text-transform:uppercase;letter-spacing:.4px}
.ie-num .body{padding:22px 24px}
.ie-num .grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ie-num .card{background:var(--light);border:1px solid var(--border);border-radius:12px;padding:16px}
.ie-num .big{font-size:28px;font-weight:800;color:var(--navy)}
.ie-num .table-wrap{overflow-x:auto}
.ie-num .table-wrap table{min-width:720px;width:100%;border-collapse:collapse}
.ie-num .cta{background:var(--navy);color:#fff;border-radius:14px;padding:22px 24px;margin:30px 0}
@media(max-width:780px){
  .ie-num .grid-2,.ie-num .grid-3,.ie-num .grid-4{grid-template-columns:1fr}
}
</style>

<div class="box">
  <div class="head">
    <span class="tag">Dato clave</span>
    <h3>Lo que tienes que saber antes de declarar</h3>
  </div>
  <div class="body">
    <div class="grid-2">
      <div class="card"><div class="big">$52.374</div><p>UVT 2026</p></div>
      <div class="card"><div class="big">19 %</div><p>IVA general</p></div>
    </div>
  </div>
</div>
</div>
<!-- /wp:html -->
```

**El `h3` dentro de `.head` es un título visual, no un H3 semántico.** Los H2 reales van con
`wp:heading`. No conviertas los títulos de tarjeta en encabezados de estructura, o el esquema se rompe.

## El cierre obligatorio

`cta` → FAQ (bloque nativo `wp:rank-math/faq-block`) → `related` → **fuentes oficiales**. Nada va
después de las fuentes. `scripts/qa.py` lo bloquea como crítico si se rompe.

## Qué mira el QA

`componentes_presentes()` en `scripts/qa.py` detecta cada bloque **por su clase** (`.box` + `.big`
para el dato clave, `.alert/.warning/.danger/.temporary` para avisos, `.table-wrap` para tablas,
`.cta` para el CTA, `.related` para los enlaces, `.flow/.decision/.check` para pasos/árbol/checklist).
Un artículo necesita como mínimo: raíz `.ie-num`, dato clave (`.box` + `.big`), CTA (`.cta`),
un bloque de aviso, y enlaces relacionados (`.related`). Y **una sola hoja `<style>`**.
