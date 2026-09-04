# mass-repo-documentation

Skill para documentar masivamente decenas de repositorios (README + wiki + diagramas) delegando
el trabajo en agentes CLI (`codex`, `cursor-agent`, `opencode`) orquestados en paralelo desde
`herdr`, en vez de escribirlo todo secuencialmente en una sola sesión.

## Arranque en un proyecto nuevo

1. Copia las plantillas y scripts a un directorio de trabajo del proyecto:
   ```bash
   ROOT=/ruta/al/workspace
   DOCGEN_DIR="$ROOT/.docgen"
   mkdir -p "$DOCGEN_DIR"/{prompts,logs,status,lucid-specs,templates}
   cp references/templates/*.md "$DOCGEN_DIR/templates/"
   cp references/*.sh "$DOCGEN_DIR/"
   ```
2. En `$DOCGEN_DIR/templates/ms-context-v2.md`, rellena `<RUNTIME_TARGET>` y, si aplica,
   `<TEAM_SKILL_PATH>` con los valores reales del proyecto.
3. Clona los repos verificando la rama de cada uno (fase 1 de `SKILL.md`) y arma el inventario de
   unidades por repo.
4. Genera los prompts: `ROOT WIKI_DIR DOCGEN_DIR BRANCH bash references/gen-prompts.sh <repo> <unidad>...`.
5. Abre un panel herdr por agente y lanza `lane.sh` sobre lotes de `claim.sh`, o levanta
   `autofeed.sh` para que reparta el trabajo solo.
6. Verifica el avance con `claim.sh --status` (nunca con los logs de los agentes).
7. Instancia los diagramas JSON en Lucid, expórtalos manualmente a SVG y conviértelos con
   `import-svgs.sh` + `embed-images.sh`.

Lee `SKILL.md` para las fases completas, los antipatrones (10 lecciones de fallos reales) y las
convenciones de la wiki.
