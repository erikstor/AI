#!/usr/bin/env bash
# Registro de reservas (claim ledger): evita que dos agentes/carriles cojan la misma unidad.
#
# Lección dura: reservar antes de ejecutar evita duplicados, pero si el agente muere a mitad de
# camino la unidad queda reservada para siempre y nadie la vuelve a coger. Reconstruye el
# registro de vez en cuando (borra del ledger las claves cuyo entregable siga sin existir y que
# lleven mucho reservadas) para que vuelvan a quedar disponibles.
#
# uso:
#   claim.sh <carril> <n>   → imprime hasta n prompts libres (ni hechos ni reservados) y los reserva
#   claim.sh --status       → resumen de reservas / pendientes
#
# Variables de configuración:
#   DOCGEN_DIR     directorio de trabajo (default: .docgen)
#   PROMPTS_GLOB   patrón de los prompts a repartir (default: "$DOCGEN_DIR/prompts/*.md")
#
# Criterio de "ya hecho": se considera hecha la unidad cuyo prompt declara
#   - Página de wiki a escribir: `<ruta>`
# y esa ruta ya existe en disco. Es el mismo criterio que usa lane.sh para marcar OK, así que
# claim.sh y lane.sh nunca se contradicen sobre qué falta.
set -u
DOCGEN_DIR="${DOCGEN_DIR:-.docgen}"
LEDGER="$DOCGEN_DIR/claimed.txt"
PROMPTS_GLOB="${PROMPTS_GLOB:-$DOCGEN_DIR/prompts/*.md}"
touch "$LEDGER"

if [ "${1:-}" = "--status" ]; then
  total=0
  for p in $PROMPTS_GLOB; do [ -f "$p" ] && total=$((total+1)); done
  echo "reservadas: $(sort -u "$LEDGER" | wc -l)"
  echo "prompts totales: $total"
  exit 0
fi

LANE="${1:?uso: claim.sh <carril> <n> | claim.sh --status}"; N="${2:-4}"
out=()
for p in $PROMPTS_GLOB; do
  [ -f "$p" ] || continue
  key=$(basename "$p" .md)

  # ¿ya reservada por alguien (este carril u otro)?
  grep -qxF "$key" "$LEDGER" && continue

  # ¿ya hecha? comprueba el entregable real, no un contador de "trabajo reportado".
  W=$(grep -m1 '^- Página de wiki a escribir: ' "$p" | sed 's|.*`\(.*\)`.*|\1|')
  [ -n "$W" ] && [ -f "$W" ] && continue

  echo "$key" >> "$LEDGER"
  out+=("$p")
  [ "${#out[@]}" -ge "$N" ] && break
done
printf '%s\n' "${out[@]}"
