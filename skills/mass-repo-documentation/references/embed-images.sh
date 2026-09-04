#!/usr/bin/env bash
# Sustituye el bloque de enlace a Lucid ("> 📐 **Diagrama...** [...](https://lucid.app/...)") por
# la imagen PNG ya convertida (ver import-svgs.sh) más un enlace a la fuente editable.
# Idempotente: si una página ya está embebida no la toca; solo actúa si existe el PNG.
#
# uso: embed-images.sh
#
# Variables de configuración:
#   WIKI_DIR          raíz de las páginas de repositorio en la wiki — obligatoria.
#   ATTACHMENTS_DIR   carpeta .attachments de la wiki — obligatoria.
#   DIAGRAMS_TSV      archivo con líneas "repo<TAB>doc-id-de-lucid" — obligatoria.
#
# Requiere: python3.
set -u
WIKI_DIR="${WIKI_DIR:?define WIKI_DIR}"
ATTACHMENTS_DIR="${ATTACHMENTS_DIR:?define ATTACHMENTS_DIR}"
DIAGRAMS_TSV="${DIAGRAMS_TSV:?define DIAGRAMS_TSV}"

python3 - "$WIKI_DIR" "$ATTACHMENTS_DIR" "$DIAGRAMS_TSV" <<'PY'
import os, re, sys
wiki, att, diagrams_tsv = sys.argv[1], sys.argv[2], sys.argv[3]
link_re = re.compile(r'^> 📐 \*\*Diagrama[^\n]*?\]\(https://lucid\.app/lucidchart/([0-9a-f-]+)/view\)[^\n]*$', re.M)

pairs = {}
for line in open(diagrams_tsv, encoding='utf-8'):
    repo, doc = line.rstrip('\n').split('\t')
    pairs[doc] = repo

changed = total = 0
for dirpath, _, files in os.walk(wiki):
    for fn in files:
        if not fn.endswith('.md'):
            continue
        p = os.path.join(dirpath, fn)
        s = open(p, encoding='utf-8').read()

        def repl(m):
            global total
            doc = m.group(1)
            repo = pairs.get(doc)
            if not repo or not os.path.exists(f'{att}/{repo}.png'):
                return m.group(0)
            total += 1
            return (f'![Diagrama de arquitectura de {repo}](/.attachments/{repo}.png)\n\n'
                    f'_Fuente editable: [{repo} en Lucidchart]'
                    f'(https://lucid.app/lucidchart/{doc}/view)_')

        new = link_re.sub(repl, s)
        if new != s:
            open(p, 'w', encoding='utf-8').write(new)
            changed += 1

print(f'{total} diagramas embebidos en {changed} páginas')
PY
