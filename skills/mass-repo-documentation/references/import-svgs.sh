#!/usr/bin/env bash
# Importa a la wiki los SVG exportados manualmente desde Lucid y los convierte a PNG con fondo
# blanco, porque Azure DevOps no renderiza el SVG que exporta Lucid (el texto viene como
# referencias <use> a glifos, no como <text>, y la wiki lo muestra en blanco).
#
# uso: import-svgs.sh [directorio_de_descargas]
#   Busca en el directorio de descargas archivos .svg cuyo nombre contenga el nombre del repo y
#   los copia a ATTACHMENTS_DIR/<repo>.svg + ATTACHMENTS_DIR/<repo>.png. No pisa los que ya
#   existen salvo que haya un SVG más nuevo.
#
# Variables de configuración:
#   ATTACHMENTS_DIR   carpeta .attachments de la wiki — obligatoria.
#   DIAGRAMS_TSV      archivo con líneas "repo<TAB>doc-id-de-lucid" — obligatoria.
#
# Requiere: rsvg-convert (paquete librsvg2-bin / librsvg en la mayoría de distros).
set -u
ATTACHMENTS_DIR="${ATTACHMENTS_DIR:?define ATTACHMENTS_DIR}"
DIAGRAMS_TSV="${DIAGRAMS_TSV:?define DIAGRAMS_TSV}"
SRC="${1:-$HOME/Downloads}"
mkdir -p "$ATTACHMENTS_DIR"

total=$(grep -c . "$DIAGRAMS_TSV" 2>/dev/null || echo 0)
imported=0
while IFS=$'\t' read -r repo doc; do
  [ -z "$repo" ] && continue
  # Lección dura: no busques por substring plano del nombre del repo — "X-Cards" capturaría
  # también los SVG de "X-Cards-Management". Usa un patrón delimitado por el separador real que
  # pongas en el nombre de archivo al exportar desde Lucid (aquí, " — " tras el nombre del repo).
  hit=$(find "$SRC" -maxdepth 1 -iname '*.svg' 2>/dev/null | grep -F "· $repo —" | head -1)
  if [ -n "$hit" ]; then
    cp "$hit" "$ATTACHMENTS_DIR/$repo.svg"
    chmod 644 "$ATTACHMENTS_DIR/$repo.svg"
    rsvg-convert -b white -w 2400 "$ATTACHMENTS_DIR/$repo.svg" -o "$ATTACHMENTS_DIR/$repo.png"
    chmod 644 "$ATTACHMENTS_DIR/$repo.png"
    echo "importado  $repo  ($(stat -c%s "$ATTACHMENTS_DIR/$repo.svg") bytes)"
    imported=$((imported+1))
  fi
done < "$DIAGRAMS_TSV"

echo ""
echo "importados: $imported"
echo "en la wiki: $(ls "$ATTACHMENTS_DIR"/*.png 2>/dev/null | wc -l)/$total"
echo ""
echo "faltan:"
while IFS=$'\t' read -r repo doc; do
  [ -z "$repo" ] && continue
  [ -f "$ATTACHMENTS_DIR/$repo.png" ] || echo "  $repo  https://lucid.app/lucidchart/$doc/view"
done < "$DIAGRAMS_TSV"
