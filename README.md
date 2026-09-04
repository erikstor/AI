# AI setup portable

Respaldo portable de los skills y servidores MCP instalados para Claude Code, Cursor, Codex, Gemini CLI, GitHub Copilot/VS Code y OpenCode.

## Contenido

- `skills/`: copia canonica de 16 skills de usuario, incluidos los personalizados `ts-backend-development`, `wally-hu-writer`, `trabajos-universidad` y `mass-repo-documentation`.
- `mcp/servers.json`: manifiesto neutral de MCP. Actualmente contiene `wally-mcp`.
- `scripts/install.js`: instalador multiplataforma sin dependencias npm.
- `sources.json`: procedencia de skills de terceros y lista de plugins administrados por cada harness.

Los skills internos que Cursor, Codex o un plugin regeneran automaticamente no se versionan. `sources.json` conserva el inventario de esos plugins para evitar almacenar caches, binarios del runtime o versiones obsoletas.

## Requisitos

- Node.js 18 o superior.
- Los ejecutables declarados por los MCP deben estar instalados y disponibles en `PATH`. Para la configuracion actual, `wally-mcp` debe resolver como comando.

## Instalacion

Windows PowerShell:

```powershell
.\install.ps1
```

macOS o Linux:

```bash
./install.sh
```

Por defecto se instalan skills y MCP en todos los harnesses soportados. El instalador no sobrescribe skills ni entradas MCP existentes sin `--force`.

```bash
node scripts/install.js --dry-run
node scripts/install.js --harness=claude-code,cursor
node scripts/install.js --skills-only
node scripts/install.js --mcp-only --harness=codex,opencode
node scripts/install.js --force
```

Cuando se usa `--force`, cada configuracion o skill reemplazado se respalda con sufijo `.bak-<fecha>`.
Para pruebas automatizadas se puede redirigir el directorio de usuario con `AI_SETUP_HOME`.

## Destinos

| Harness | Skills | MCP |
| --- | --- | --- |
| Universal/OpenCode | `~/.agents/skills` | `~/.config/opencode/opencode.jsonc` |
| Claude Code | `~/.claude/skills` | `~/.claude/mcp.json` |
| Cursor | `~/.cursor/skills` | `~/.cursor/mcp.json` |
| Codex | `~/.codex/skills` | `~/.codex/config.toml` |
| Gemini CLI | `~/.gemini/skills` | `~/.gemini/settings.json` |
| GitHub Copilot | `~/.copilot/skills` | archivo MCP de VS Code |

OpenCode descubre automaticamente `~/.agents/skills`; al seleccionar solo `opencode`, el instalador usa ese destino universal.

## Secretos MCP

No guardes tokens, API keys ni passwords en `mcp/servers.json`. Declara en `env` solo referencias o nombres de variables que cada harness pueda resolver, y configura los valores reales fuera de Git. El inventario rescatado no contenia secretos MCP.

## Actualizar el respaldo

1. Modifica la copia canonica bajo `skills/` o `mcp/servers.json`.
2. Ejecuta `node scripts/install.js --dry-run`.
3. Ejecuta el instalador con `--force` solo cuando quieras reemplazar instalaciones existentes.
4. Reinicia las aplicaciones de IA para que recarguen skills y MCP.
