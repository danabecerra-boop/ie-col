# Agente editorial IE Colombia

Pipeline autónomo que decide **qué** artículo actualizar o crear en el blog de
**Inteligencia Empresarial Colombia** (`blog.alegra.com/colombia`), lo escribe y lo publica en
su propia URL, con verificación de fuentes antes de tocar nada.

Una corrida produce **una pieza**. El criterio no es una lista hecha a mano: sale de lo que el
blog consigue en Google y de lo que el mes pide.

## Cómo decide qué tocar

```
clics_recuperables = impresiones × (CTR del listón de su tramo − CTR real)
score              = clics_recuperables × valor de negocio (GA4) × obsolescencia
                     × temporada × tendencia
```

- **GSC** (`scripts/gsc.py`): impresiones, clics, CTR y posición por URL. El listón de CTR es la
  **mediana del propio blog por tramo de posición**, no una curva de manual: con un AI Overview
  comiéndose los clics, este blog rinde ~0,46 % en posiciones 4-10.
- **GA4** (`scripts/ga4.py`): sesiones, engagement y eventos clave. Una página con tráfico y
  conversión vale más que otra con las mismas impresiones y nadie dentro.
- **Ahrefs** (`scripts/ahrefs.py`): keywords, volumen y quick wins.
- **Temporada** (`scripts/temporada.py`): familias de temas que se buscan cada mes del ciclo
  tributario y laboral colombiano. Si el artículo existe, sube; si el mes pide un tema que el
  blog no tiene, se emite una tarea `CREAR`.
- **Tendencia**: clics de los últimos 28 días contra los 28 anteriores. Lo que venía cayendo
  pasa delante de lo que está plano.

`scripts/oportunidad.py` cruza todo y escribe `data/oportunidades.json`;
`scripts/decidir.py` lo fusiona con las novedades normativas del radar y arma el plan del día.

## Cómo escribe

Una tarea `ACTUALIZAR` **escribe en el post que ya existe**, conservando slug, URL, estado,
autor y portada: respaldo JSON del post antes de tocar nada y después solo contenido, título,
extracto y SEO. Nunca crea una URL nueva para una actualización — eso deja dos artículos
compitiendo por la misma keyword.

La revisión local (`data/revisiones/`) queda solo cuando el QA sale **ROJO**.

## Compuertas

Ninguna pieza llega a WordPress sin pasar las tres:

1. **QA estructural** (`scripts/qa.py`): un refresh no puede ser más corto que el artículo vivo.
2. **Hechos** (`scripts/hechos.py`): cada cifra con su fuente.
3. **Citas literales** (`scripts/citas.py`): la cita debe aparecer **textualmente** en la fuente.
   Una paráfrasis no es una cita. `scripts/leer_fuente.py` salta los bloqueos de IP de las
   fuentes oficiales.

Y antes de redactar, la compuerta de canibalización (`scripts/canibalizacion.py`) decide si el
tema ya tiene dueño. Cuando el destino de una actualización es el que trae los clics del
clúster, el desempate es por tráfico de GSC, no por parecido de título.

## Puesta en marcha (clon nuevo)

Los datos de trabajo **no se versionan**: se regeneran. Un clon arranca vacío y los scripts lo
dicen con esas palabras cuando falta algo.

```bash
cp .env.example .env && chmod 600 .env     # completar credenciales
git config core.hooksPath .githooks        # candado de secretos (no se hereda)
bin/py scripts/pre_vuelo.py                # comprueba credenciales y conexiones

bin/py scripts/corpus.py                              # inventario de publicados
bin/py scripts/gsc.py --paginas --dias 28             # Search Console
bin/py scripts/ga4.py                                 # Analytics
bin/py scripts/ahrefs.py --refrescar                  # Ahrefs

bin/py scripts/temporada.py                # temas del mes y qué los cubre
bin/py scripts/oportunidad.py --escribir   # cola priorizada
bin/py scripts/decidir.py                  # plan + digest del día
```

## Scripts

| Script | Para qué |
|---|---|
| `oportunidad.py` | Ranking de qué actualizar (GSC + GA4 + Ahrefs + temporada + tendencia) |
| `temporada.py` | Calendario editorial: temas del mes y cobertura |
| `decidir.py` | Plan del día y digest |
| `pipeline.py` | Estaciones 3→6: QA, hechos, citas, escritura |
| `wp_publish.py` | Cliente WordPress. `--aplicar` refresca un post vivo con respaldo previo |
| `canibalizacion.py` | ¿El tema ya tiene dueño? Desempate por tráfico |
| `citas.py` / `leer_fuente.py` | Verificación literal y lectura de fuentes bloqueadas |
| `qa.py` / `hechos.py` / `medir_vivo.py` | Control de calidad y medición real del artículo vivo |
| `notificar.py` | Aviso al canal, con reintento y cola si el canal falla |
| `depurar.py` | Limpia el estado de trabajo (empaqueta antes de borrar) |
| `vigia.py` / `guardia_830.py` / `guardian_duplicados.py` | Supervisión y duplicados |

## Reglas que un incidente dejó

- **Un `ACTUALIZAR` que no escribe no es una actualización.** Y un aviso que lo anuncia
  enlazando al artículo viejo es peor que no avisar.
- **El aviso se calcula con lo que WordPress devolvió**, no con la intención del pipeline.
- **Autor editorial siempre Dana Becerra (109)**, al crear y al refrescar.
- **Un channel que nunca se probó no es un canal**: si el webhook falla, el aviso se encola.
- **Un «0 novedades» sin cobertura es una mentira involuntaria**: el radar reporta cuántas
  fuentes pudo leer y cuántas no.

## Alcance

- Audiencia: empresarios, gerentes y dueños de pymes de Colombia.
- Tuteo, lenguaje claro, orientado a decisiones.
- Nada de cifras, normas o URLs sin fuente verificable.
