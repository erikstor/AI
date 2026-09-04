#!/usr/bin/env bash
# Despachador automático: cada POLL_SECONDS mira qué paneles herdr están libres (parados en el
# prompt vacío del shell) y les asigna un lote de unidades sin reservar, vía claim.sh + lane.sh.
#
# uso: autofeed.sh
# (pensado para lanzarse en su propio panel herdr, o en background: `autofeed.sh &`)
#
# Variables de configuración:
#   DOCGEN_DIR    directorio de trabajo (default: .docgen)
#   LANES         "panel:agente panel:agente ..." — obligatoria.
#                 ejemplo: LANES="w1:p1:codex w1:p2:cursor w1:p3:opencode"
#   BATCH         unidades por lote asignadas a un carril libre (default: 3)
#   PROMPT_MARK   patrón (grep -E) que identifica el prompt vacío del shell del panel
#                 (default: '❯[[:space:]]*$' — ajusta al prompt real de tu terminal)
#   POLL_SECONDS  segundos de espera entre rondas (default: 120)
#   MAX_ROUNDS    rondas máximas antes de salir por seguridad (default: 200)
#
# Lección dura: el estado real está en el disco, no en lo que reporta el agente. Este script no
# cuenta "unidades completadas" por su cuenta: delega en claim.sh, que decide en base a si el
# entregable existe en disco.
set -u
DOCGEN_DIR="${DOCGEN_DIR:-.docgen}"
LANES="${LANES:?define LANES, ej: LANES=\"w1:p1:codex w1:p2:cursor\"}"
BATCH="${BATCH:-3}"
PROMPT_MARK="${PROMPT_MARK:-❯[[:space:]]*$}"
POLL_SECONDS="${POLL_SECONDS:-120}"
MAX_ROUNDS="${MAX_ROUNDS:-200}"
LOG="$DOCGEN_DIR/autofeed.log"
mkdir -p "$DOCGEN_DIR"

libre() {
  timeout 15 herdr pane read "$1" --lines 2 2>/dev/null | grep -qE "$PROMPT_MARK"
}

n_lanes=$(echo "$LANES" | wc -w)

for round in $(seq 1 "$MAX_ROUNDS"); do
  asignados=0
  libres=0

  for entry in $LANES; do
    pane="${entry%%:*}"; rest="${entry#*:}"; agent="${rest##*:}"
    if libre "$pane"; then
      libres=$((libres+1))
      # Lección dura: zsh no hace word-splitting de variables sin comillas — un `for` sobre
      # $prompts en zsh pasaría la cadena entera como un solo argumento. Ejecuta siempre este
      # bucle (y lane.sh) con bash, nunca con `sh` apuntando a zsh.
      mapfile -t prompts < <(bash "$DOCGEN_DIR/claim.sh" "$agent" "$BATCH")
      if [ "${#prompts[@]}" -gt 0 ] && [ -n "${prompts[0]}" ]; then
        asignados=$((asignados+1))
        echo "$(date +%H:%M) $agent ($pane) ← ${#prompts[@]} unidades" >> "$LOG"
        timeout 30 herdr pane run "$pane" "bash $DOCGEN_DIR/lane.sh $agent ${prompts[*]}" >/dev/null 2>&1
        sleep 5
      fi
    fi
  done

  # Si en una ronda completa todos los carriles estaban libres y a ninguno se le pudo asignar
  # trabajo, ya no queda nada pendiente ni reservable: para el bucle.
  if [ "$asignados" -eq 0 ] && [ "$libres" -eq "$n_lanes" ]; then
    echo "$(date +%H:%M) sin trabajo pendiente, autofeed termina" >> "$LOG"
    break
  fi

  sleep "$POLL_SECONDS"
done
echo "$(date +%H:%M) autofeed terminado (ronda $round)" >> "$LOG"
