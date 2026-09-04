#!/usr/bin/env bash
# Genera un archivo de prompt por unidad a partir de la plantilla de unidad
# (references/templates/ms-context-v2.md), rellenando sus marcadores con sed.
#
# uso: gen-prompts.sh <REPO_NAME> <unidad1> <unidad2> ...
#   La unidad "." significa "todo el repo" (útil para repos sin submódulos, p. ej. una app
#   Flutter o un repo de infraestructura suelto).
#
# Variables de configuración:
#   ROOT             raíz del workspace con los repos ya clonados — obligatoria.
#   DOCGEN_DIR       directorio de trabajo, donde se escriben los prompts (default: ROOT/.docgen)
#   WIKI_DIR         raíz de las páginas de wiki por repositorio — obligatoria.
#                    (ej: $ROOT/MiProyecto.wiki/Arquitectura/Repositorios)
#   TEMPLATE         plantilla de prompt de unidad (default: DOCGEN_DIR/templates/ms-context-v2.md)
#   BRANCH           rama a documentar (default: main)
#   SPEC_DIR         carpeta donde los agentes escriben los JSON de diagramas Lucid
#                    (default: DOCGEN_DIR/lucid-specs)
#   PROYECTO_NOMBRE  nombre corto del proyecto, para el título de los diagramas (default: REPO_NAME)
#   RUNTIME_TARGET   runtime de despliegue objetivo (default: "el runtime real del proyecto")
#   TEAM_SKILL_PATH  ruta a un skill de estándares del equipo, si existe (default: vacío → se
#                    documenta que no hay uno y el agente usa buen criterio)
#   LUCID_SPEC_PATH  ruta al resumen del formato de diagramas Lucid
#                    (default: DOCGEN_DIR/templates/lucid-spec.md)
set -eu
ROOT="${ROOT:?define ROOT con la raíz del workspace}"
DOCGEN_DIR="${DOCGEN_DIR:-$ROOT/.docgen}"
WIKI_DIR="${WIKI_DIR:?define WIKI_DIR con la ruta a las páginas de repositorio en la wiki}"
TEMPLATE="${TEMPLATE:-$DOCGEN_DIR/templates/ms-context-v2.md}"
BRANCH="${BRANCH:-main}"
SPEC_DIR="${SPEC_DIR:-$DOCGEN_DIR/lucid-specs}"
RUNTIME_TARGET="${RUNTIME_TARGET:-el runtime real del proyecto}"
TEAM_SKILL_PATH="${TEAM_SKILL_PATH:-(ninguno — usa buen criterio y los patrones que veas en el código)}"
LUCID_SPEC_PATH="${LUCID_SPEC_PATH:-$DOCGEN_DIR/templates/lucid-spec.md}"

REPO_NAME="$1"; shift
REPO="$ROOT/$REPO_NAME"
mkdir -p "$DOCGEN_DIR/prompts" "$SPEC_DIR" "$WIKI_DIR/$REPO_NAME"

for UNIT in "$@"; do
  PAGE="$UNIT"
  [ "$UNIT" = "cdk" ] && PAGE="CDK"
  [ "$UNIT" = "." ] && PAGE="$REPO_NAME"

  UNIT_PATH="$REPO"
  [ "$UNIT" != "." ] && UNIT_PATH="$REPO/$UNIT"

  UNIT_KEY="${REPO_NAME}__${UNIT}"
  OUT="$DOCGEN_DIR/prompts/${UNIT_KEY}.md"
  PROYECTO="${PROYECTO_NOMBRE:-$REPO_NAME}"

  sed -e "s|<UNIT_NAME>|$UNIT|g" \
      -e "s|<REPO_NAME>|$REPO_NAME|g" \
      -e "s|<UNIT_PATH>|$UNIT_PATH|g" \
      -e "s|<WIKI_PATH>|$WIKI_DIR/$REPO_NAME/$PAGE.md|g" \
      -e "s|<SPEC_DIR>|$SPEC_DIR|g" \
      -e "s|<UNIT_KEY>|$UNIT_KEY|g" \
      -e "s|<PROYECTO>|$PROYECTO|g" \
      -e "s|<RUNTIME_TARGET>|$RUNTIME_TARGET|g" \
      -e "s|<TEAM_SKILL_PATH>|$TEAM_SKILL_PATH|g" \
      -e "s|<LUCID_SPEC_PATH>|$LUCID_SPEC_PATH|g" "$TEMPLATE" > "$OUT"

  # Esta sección la lee lane.sh / claim.sh literalmente: no cambies el formato de la línea
  # "- Página de wiki a escribir:" sin actualizar también esos dos scripts.
  {
    printf '\n---\n\n## Componente a documentar AHORA\n\n'
    printf -- '- Repositorio: `%s` (rama `%s`)\n' "$REPO" "$BRANCH"
    printf -- '- Unidad: `%s`\n' "$UNIT"
    printf -- '- Directorio a analizar: `%s`\n' "$UNIT_PATH"
    printf -- '- README a escribir: `%s/README.md`\n' "$UNIT_PATH"
    printf -- '- Página de wiki a escribir: `%s/%s/%s.md`\n\n' "$WIKI_DIR" "$REPO_NAME" "$PAGE"
    printf 'Si ya existe una versión previa de la página de wiki o del README, léela primero:\n'
    printf 'corrige lo que esté desactualizado y complétala, no la empobrezcas.\n\n'
    printf 'Empieza ahora.\n'
  } >> "$OUT"

  echo "$OUT"
done
