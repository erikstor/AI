#!/usr/bin/env bash
# Procesa secuencialmente una cola de prompts con un agente CLI (codex / cursor-agent / opencode),
# verificando que el entregable se haya escrito realmente antes de marcar la unidad como hecha.
#
# Lección dura: los agentes fallan en silencio. Cuando un agente se queda sin cuota, puede
# terminar con código de salida 0 sin haber escrito nada. No confíes en el código de salida ni
# en el log: comprueba que el archivo entregable exista y sea reciente.
#
# uso: lane.sh <codex|cursor|opencode> <prompt-file> [prompt-file...]
#
# El prompt debe contener una línea exacta:
#   - Página de wiki a escribir: `<ruta absoluta>`
# (gen-prompts.sh la genera automáticamente). lane.sh la usa para verificar el entregable.
#
# Variables de configuración (exporta antes de llamar):
#   DOCGEN_DIR      directorio de trabajo: logs y estado (default: .docgen)
#   FRESH_MINUTES   minutos de antigüedad máxima para considerar el entregable "recién escrito"
#                   (default: 25 — ajusta al tiempo típico de ejecución de un prompt)
#   CURSOR_MODEL    modelo de respaldo para cursor-agent (default: composer-2.5)
#   OPENCODE_MODEL  modelo de respaldo para opencode (default: opencode/nemotron-3-ultra-free)
set -u
DOCGEN_DIR="${DOCGEN_DIR:-.docgen}"
FRESH_MINUTES="${FRESH_MINUTES:-25}"
AGENT="$1"; shift
mkdir -p "$DOCGEN_DIR/logs" "$DOCGEN_DIR/status"

for P in "$@"; do
  NAME="$(basename "$P" .md)"
  echo ""
  echo "════════════════════════════════════════════════════════"
  echo "  [$AGENT] $NAME"
  echo "════════════════════════════════════════════════════════"
  MSG="Lee el archivo $P y ejecuta exactamente lo que indica, de principio a fin."
  LOG="$DOCGEN_DIR/logs/${AGENT}__${NAME}.log"
  case "$AGENT" in
    codex)
      codex exec --sandbox workspace-write --skip-git-repo-check "$MSG" 2>&1 | tee "$LOG" | tail -20 ;;
    cursor)
      cursor-agent -f --model "${CURSOR_MODEL:-composer-2.5}" -p "$MSG" 2>&1 | tee "$LOG" | tail -20 ;;
    opencode*)
      opencode run --model "${OPENCODE_MODEL:-opencode/nemotron-3-ultra-free}" "$MSG" 2>&1 | tee "$LOG" | tail -20 ;;
    *)
      echo "agente desconocido: $AGENT (usa codex, cursor u opencode*)" >&2
      exit 1 ;;
  esac

  # Verificación de escritura real (no te fíes del log ni del código de salida del agente).
  W=$(grep -m1 '^- Página de wiki a escribir: ' "$P" | sed 's|.*`\(.*\)`.*|\1|')
  if [ -n "$W" ] && [ -n "$(find "$W" -newermt "-${FRESH_MINUTES} minutes" 2>/dev/null)" ]; then
    echo "$NAME" >> "$DOCGEN_DIR/status/${AGENT}.done"
    echo "  ✓ OK  $NAME"
  else
    echo "$NAME" >> "$DOCGEN_DIR/status/${AGENT}.failed"
    echo "  ✗ FALLO $NAME (no escribió $W)"
  fi
done
echo ""
echo "LANE-DONE-$AGENT"
