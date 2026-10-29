#!/usr/bin/env bash
# Instala los jobs del pipeline IE COL.
#
# ── ZONA HORARIA: EL PROBLEMA QUE ESTO RESUELVE ─────────────────────────────────
# Los horarios de abajo estan escritos en hora de COLOMBIA (America/Bogota, UTC-5),
# porque es la hora que le importa a la owner. Pero Hermes interpreta el cron en la
# zona de SU config (`~/.hermes/config.yaml`), y en este VPS esa zona NO es Bogota:
# es America/Santo_Domingo (UTC-4). Crear "30 5" a mano registraria las 04:30 de
# Colombia — una hora antes de lo que dice el cronograma, y el error es invisible.
#
# Por eso el horario NO se escribe: se convierte. `a_hora_del_host` toma la hora de
# Bogota y le suma el desfase real del planificador, medido en el momento de instalar.
#
# Si el host ya estuviera en Bogota, el desfase es 0 y los horarios salen iguales.
#
# Se puede correr varias veces: si el job ya existe, se saltea.
set -u

IE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HERMES_CMD="${HERMES_CMD:-$HOME/.local/bin/hermes}"

# ── desfase entre la zona del planificador y America/Bogota ────────────────────
ZONA_SCHED="$(python3 - <<'PY'
import os, re
p = os.path.expanduser("~/.hermes/config.yaml")
try:
    for l in open(p, encoding="utf-8"):
        m = re.match(r"\s*timezone:\s*(\S+)", l)
        if m:
            print(m.group(1)); break
except FileNotFoundError:
    pass
PY
)"
[ -n "${ZONA_SCHED:-}" ] || ZONA_SCHED="$(cat /etc/timezone 2>/dev/null || echo UTC)"

DESFASE="$(python3 - "$ZONA_SCHED" <<'PY'
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
hoy = datetime.now(ZoneInfo("America/Bogota")).date()
sched = datetime(hoy.year, hoy.month, hoy.day, 12, tzinfo=ZoneInfo(sys.argv[1]))
bog   = datetime(hoy.year, hoy.month, hoy.day, 12, tzinfo=ZoneInfo("America/Bogota"))
print(int((sched - bog).total_seconds() // 3600))
PY
)"

echo "Zona del planificador : $ZONA_SCHED"
echo "Zona de referencia    : America/Bogota (UTC-5)"
echo "Desfase aplicado      : ${DESFASE:+}${DESFASE} h (se suma a cada horario)"

# Suma el desfase a la hora de un cron "M H * * *" (y a listas "H,H").
# Mantiene el minuto y el resto de los campos intactos.
a_hora_del_host() {
  local expr="$1"
  printf '%s\n' "$expr" | DESFASE="$DESFASE" python3 -c '
import os, sys
f = sys.stdin.read().split()
if len(f) < 5:
    print(" ".join(f)); raise SystemExit
d = int(os.environ["DESFASE"])
def conv(campo):
    out = []
    for h in campo.split(","):
        rango = h.split("-")
        partes = [str((int(x) + d) % 24) for x in rango]
        out.append("-".join(partes))
    return ",".join(out)
f[1] = conv(f[1])
print(" ".join(f))'
}

crear() {
  local nombre="$1" horario_co="$2" prompt="$3"; shift 3
  local horario; horario="$(a_hora_del_host "$horario_co")"
  if "$HERMES_CMD" cron list 2>/dev/null | grep -q "$nombre"; then
    echo "  = $nombre ya existe, no se toca"
    return 0
  fi
  # Todo job cierra mandando su reporte al canal: el job se crea con --deliver local
  # (Hermes no entrega a Google Chat por su propio canal; este proyecto usa el webhook),
  # asi que sin este paso el reporte queda en disco y NADIE lo lee.
  prompt="$prompt

(CIERRE OBLIGATORIO) Tu respuesta final se guarda en disco y nadie la lee. Antes de terminar,
manda tu reporte al canal con:
    bin/py scripts/avisar.py --prefijo 'IE COL · $nombre' \"<tu reporte>\"
Maximo 15 lineas. Si algo fallo, dilo ahi: un job que falla en silencio es peor que no tenerlo."
  if "$HERMES_CMD" cron create "$horario" "$prompt" --name "$nombre" --skill ie-col-blog \
       --workdir "$IE" --deliver local "$@" >/dev/null 2>&1; then
    if [ "$horario" = "$horario_co" ]; then
      echo "  + $nombre creado  [$horario_co]"
    else
      echo "  + $nombre creado  [$horario_co hora COL = $horario en el host]"
    fi
  else
    echo "  ✗ $nombre FALLÓ — revísalo a mano"
  fi
}

# El vigia es distinto: no usa modelo (--no-agent), corre un script y solo habla si
# hay problema. Sin el, una falla que impide que el pipeline corra no dispara ningun
# aviso — porque el aviso de borrador lo manda el pipeline mismo.
crear_vigia() {
  local nombre="ie-col-vigia"
  local horario_co="0 9 * * 1-5"
  local horario; horario="$(a_hora_del_host "$horario_co")"
  if "$HERMES_CMD" cron list 2>/dev/null | grep -q "$nombre"; then
    echo "  = $nombre ya existe, no se toca"
    return 0
  fi
  # El lanzador tiene que vivir en ~/.hermes/scripts/: el planificador solo acepta
  # nombres de archivo, no rutas.
  local dir_h="${HERMES_HOME:-$HOME/.hermes}/scripts"
  mkdir -p "$dir_h"
  cp "$IE/deploy/ie-col-vigia.py" "$dir_h/ie-col-vigia.py"
  if "$HERMES_CMD" cron create "$horario" \
       "Vigia del pipeline IE COL: avisa solo cuando algo esta mal." \
       --name "$nombre" --script ie-col-vigia.py --no-agent --deliver local >/dev/null 2>&1; then
    echo "  + $nombre creado  [$horario_co hora COL = $horario en el host]  (sin modelo)"
  else
    echo "  ✗ $nombre FALLÓ — revísalo a mano"
  fi
}

echo "Instalando jobs de IE COL…"
echo

# Cronograma en hora de COLOMBIA: 05:30 radar → 06:00 plan → 06:30 producir.
crear "ie-col-radar" "30 5 * * 1-5" \
'ESTACION 1 (Radar) del pipeline IE COL. Lee prompts/radar.md y data/fuentes.yaml. Recorre cada fuente (RSS si existe; si no, la pagina). Filtra novedades de las ultimas 24-72 horas, aplica los descartes de prompts/radar.md y escribe data/radar_latest.json con {fuente,titulo,url,fecha,contenido_corto,peso,es_normativa}, anexando a data/radar_history.jsonl. Si una fuente falla, registralo en el JSON y sigue con las demas: una fuente caida no puede tumbar la corrida. NO propongas articulos ni escribas nada en WordPress. Devuelve maximo 12 lineas: fuentes OK, fuentes fallidas, numero de novedades y las 3 mas relevantes con su enlace.' \
--continuity

crear "ie-col-plan" "0 6 * * 1-5" \
"$(cat deploy/prompt-plan.txt)"

crear "ie-col-producir" "30 6,14 * * 1-5" \
"$(cat deploy/prompt-producir.txt)" \
--continuity

crear "ie-col-fuentes" "0 15 * * 5" \
'CIERRE DE FUENTES del pipeline IE COL. (1) Recorre data/investigacion/_pendientes_*.md y data/drafts/*_hechos.json: son afirmaciones sin respaldo en los archivos del proyecto. (2) Por cada una, busca la fuente PRIMARIA (texto legal en normograma.dian.gov.co, o la institucion que administra el tema), pega la frase textual y escribe el bloque completo en el archivo data/investigacion/TEMA.md correspondiente. (3) Si una afirmacion no se puede respaldar con fuente primaria, marcala como NO PUBLICABLE y anotala en data/investigacion/_no_publicable.md: esas frases hay que sacarlas de los articulos que las usen. (4) Consolida lo estable en data/regulatory-facts.md (cifras fiscales y laborales que aplican a todo el blog), seccionado por tema, siempre con su URL. (5) No toques articulos publicados. Devuelve maximo 15 lineas: cuantas afirmaciones se respaldaron, cuantas quedaron como no publicables, y que articulos vivos quedan afectados.' \
--continuity

crear "ie-col-reporte" "30 8 * * 1" \
'REPORTE SEMANAL de IE COL. Lee data/estado.json, data/plan_editorial.json y data/drafts/. Cuenta: articulos publicados como borrador esta semana, borradores esperando revision de Dana, y bloqueos (QA rojo, cifras sin fuente, verificacion semantica fallida). Suma la variacion de trafico organico del blog (GA4 property 337862810) y el plan de la semana que empieza. Se honesto con los bloqueos: si algo lleva mas de una semana parado, dilo explicitamente. Devuelve maximo 15 lineas en formato de mensaje listo para el canal ie-col.'

crear_vigia

echo
echo "Jobs registrados:"
"$HERMES_CMD" cron list 2>&1 | grep -A3 "ie-col" | head -40
