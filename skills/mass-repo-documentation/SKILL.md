---
name: mass-repo-documentation
description: "Usa esta skill cuando haya que documentar masivamente varios repositorios (decenas de microservicios/CDK/apps) delegando el trabajo en agentes CLI (codex, cursor-agent, opencode) orquestados en paralelo, en vez de que el agente principal escriba cada documento uno por uno. Se activa con frases como 'documenta todos los repos de X', 'genera la wiki de arquitectura de estos N microservicios', 'orquesta agentes para documentar el monorepo/los repos de Azure DevOps', 'necesito README + wiki + diagramas para cada servicio', o cuando el volumen de unidades a documentar (>10) hace inviable hacerlo secuencialmente en la misma sesión. Cubre: generación de prompts por unidad a partir de una plantilla, reparto de trabajo entre carriles (paneles herdr + agentes CLI) con reserva de unidades y verificación de escritura real en disco, generación de diagramas de arquitectura como JSON de Lucid Standard Import, y auditoría de migración de runtime en repos CDK/Lambda. No es para escribir un solo README ni para documentar un único repo pequeño — para eso, hazlo directamente."
---

# Documentación masiva de repositorios vía agentes CLI orquestados

Encapsula el proceso usado para documentar 22 repositorios de Azure DevOps (109 unidades: CDK +
microservicios TypeScript sobre AWS Lambda, más una app Flutter) del proyecto CDA, generando por
unidad un README técnico, una página de wiki y tres diagramas de arquitectura, más una auditoría
y migración de runtime de Node.js en el CDK. El trabajo se delegó a agentes CLI (`codex`,
`cursor-agent`, `opencode`) orquestados desde **herdr** (multiplexor de terminales); el agente
principal actúa **solo de coordinador**, nunca escribe la documentación él mismo.

Esta skill es operativa: cada fase trae los comandos concretos. Adáptalos al proyecto nuevo
(rutas, nombres de repos, stack) antes de lanzar nada a escala.

## Requisitos

- `herdr` instalado y con paneles ya abiertos para cada agente que vayas a usar.
- Al menos uno de: `codex`, `cursor-agent`, `opencode` en el `PATH`, con cuota disponible.
- `rsvg-convert` (para convertir los SVG exportados de Lucid a PNG) y `python3`.
- Acceso de escritura a los repos (para el README y el commit) y a la wiki del proyecto.
- MCP de Lucid disponible en el agente coordinador, para instanciar los diagramas en lote.

## Variables de configuración que vas a fijar una vez por proyecto

```bash
ROOT=/ruta/al/workspace              # raíz donde están/estarán clonados los repos
DOCGEN_DIR="$ROOT/.docgen"           # directorio de trabajo (prompts, logs, ledger, specs)
WIKI_DIR="$ROOT/MiProyecto.wiki/Arquitectura/Repositorios"
ATTACHMENTS_DIR="$ROOT/MiProyecto.wiki/.attachments"
BRANCH=main                          # rama que se va a documentar
mkdir -p "$DOCGEN_DIR"/{prompts,logs,status,lucid-specs,templates}
cp references/templates/*.md "$DOCGEN_DIR/templates/"
cp references/*.sh "$DOCGEN_DIR/"
```

---

## Fase 1 — Inventario y verificación de rama

1. Clona (o actualiza) todos los repos del proyecto. Antes de dar por bueno un repo ya clonado
   previamente, **comprueba en qué rama está** — puede llevar tiempo en otra rama distinta a la
   que hay que documentar.
   ```bash
   for R in $(cat repos.txt); do
     [ -d "$ROOT/$R/.git" ] || git clone --branch "$BRANCH" "$BASE_URL/$R" "$ROOT/$R"
     b=$(git -C "$ROOT/$R" rev-parse --abbrev-ref HEAD)
     [ "$b" = "$BRANCH" ] || echo "REVISAR $R: está en $b, no en $BRANCH"
   done
   ```
2. Al cambiar a la rama correcta, vuelve a listar las unidades de cada repo (carpetas con su
   propio `package.json`/`pubspec.yaml`, más `cdk/` si existe): pueden aparecer unidades que no
   estaban en el inventario original porque solo existen en esa rama.
3. Escribe el inventario final como `repo<TAB>unidad1 unidad2 ...` (una línea por repo) — lo vas
   a necesitar para `gen-prompts.sh` y para el estado.

## Fase 2 — Mapa de dominio (antes de generar prompts)

No dejes que los agentes adivinen qué endpoints son propios y cuáles externos. Extrae, de la
documentación o el código ya existente, una tabla `base path → módulo/repo` y pégala como
contexto adicional en la plantilla base (o como un archivo que la plantilla referencie). Un
agente sin este mapa puede marcar un endpoint propio como "externo" simplemente por no saber que
tal módulo publica su API bajo tal base path.

## Fase 3 — Generar los prompts

Copia y ajusta `references/templates/ms-context-v2.md` (unidad), `repo-index.md` (índice de
repo), `runtime-audit.md` (auditoría de runtime) y `lucid-spec.md` (formato de diagramas) a
`$DOCGEN_DIR/templates/`. Rellena en `ms-context-v2.md` el stack real del proyecto donde diga
`<RUNTIME_TARGET>` y, si el equipo tiene un skill de estándares propio, la ruta en
`<TEAM_SKILL_PATH>`.

```bash
export ROOT WIKI_DIR DOCGEN_DIR BRANCH
RUNTIME_TARGET="nodejs24.x" TEAM_SKILL_PATH="$DOCGEN_DIR/mi-equipo.SKILL.md" \
  bash references/gen-prompts.sh MiRepo cdk ms-uno ms-dos
```

Cada prompt generado es un archivo `.md` en disco. Al agente **solo se le dice** "lee el archivo
X y ejecuta lo que indica" — nunca le pegues el prompt completo en el mensaje. Esto evita
problemas de escapado y de pegado en TUIs.

## Fase 4 — Orquestación con herdr

Arquitectura: **un panel herdr por agente**, cada uno corriendo `lane.sh` sobre una cola de
prompts en serie, y un despachador (`autofeed.sh`) que cada `POLL_SECONDS` mira qué panel está
libre (parado en el prompt del shell) y le asigna un lote nuevo vía `claim.sh`.

```bash
# un carril manual
herdr pane run w1:p1 "bash $DOCGEN_DIR/lane.sh codex $(bash $DOCGEN_DIR/claim.sh codex 3)"

# despachador automático para todos los carriles
LANES="w1:p1:codex w1:p2:cursor w1:p3:opencode" \
DOCGEN_DIR="$DOCGEN_DIR" bash references/autofeed.sh &
```

**Ejecuta siempre estos bucles con `bash`, nunca con `sh`/`zsh` sin comillas** — ver antipatrón 6.

Si un agente se queda sin cuota o un binario se rompe a media tanda, reasigna su cola a otro
carril con otro agente/modelo de respaldo (ver antipatrón 9) en vez de dejar el carril parado.

## Fase 5 — Verificar el estado real

No confíes en lo que reportan los agentes ni en los logs. Cuenta unidades hechas mirando si el
entregable (la página de wiki que el prompt declaró) existe y es reciente:

```bash
bash "$DOCGEN_DIR/claim.sh" --status
```

Si el ritmo se estanca, reconstruye el ledger (`$DOCGEN_DIR/claimed.txt`): elimina las claves
cuyo entregable siga sin existir y que lleven mucho tiempo reservadas, para que vuelvan a estar
disponibles.

## Fase 6 — Diagramas

Los agentes **no generan imágenes**: generan el JSON de Lucid Standard Import (formato en
`references/templates/lucid-spec.md`) con paleta fija por tipo de flujo. El orquestador los
instancia en lote por el MCP de Lucid.

1. Instancia en Lucid los `*.json` de `$DOCGEN_DIR/lucid-specs/` (uno por unidad y tipo:
   `arch`/`flow`/`class`).
2. En cada página de wiki con `<!-- DIAGRAM_PLACEHOLDER -->`, sustitúyelo por un bloque de enlace
   al documento de Lucid: `> 📐 **Diagrama...** [Título](https://lucid.app/lucidchart/<doc>/view)`.
3. **La exportación desde Lucid no se puede automatizar** con la extensión de navegador: el
   diálogo de exportación se renderiza en una capa que no recibe los clics. Da por hecho desde el
   principio que este paso es manual: exporta cada diagrama como SVG a tu carpeta de descargas,
   nombrando el archivo de forma que contenga `· <repo> —` (o el separador que definas) para que
   `import-svgs.sh` lo pueda emparejar sin ambigüedad.
4. **Azure DevOps no renderiza el SVG que exporta Lucid** (el texto viene como referencias `<use>`
   a glifos, no como `<text>`, y la wiki lo muestra en blanco). Conviértelo a PNG con fondo
   blanco y luego incrústalo:
   ```bash
   ATTACHMENTS_DIR="$ATTACHMENTS_DIR" DIAGRAMS_TSV="$DOCGEN_DIR/diagrams.tsv" \
     bash references/import-svgs.sh ~/Descargas
   WIKI_DIR="$WIKI_DIR" ATTACHMENTS_DIR="$ATTACHMENTS_DIR" DIAGRAMS_TSV="$DOCGEN_DIR/diagrams.tsv" \
     bash references/embed-images.sh
   ```
   Alternativa si quieres evitar el paso manual por completo: usa `mermaid` para los diagramas
   que la wiki de Azure DevOps sí renderiza nativamente (secuencia y, si el volumen de formas es
   bajo, flujo/clases), y reserva Lucid solo para lo que de verdad lo necesite.

## Fase 7 — Migración de runtime (si aplica)

Antes de cambiar un runtime de Lambda en masa, **audita primero** lo que rompe usando
`references/templates/runtime-audit.md`: handlers con `callback`, `context.done/succeed/fail`,
`engines` restrictivos en `package.json`, y **layers con `compatibleRuntime` fijado a la versión
vieja** (esta última señal es la que más se escapa y la que rompe el despliegue). Deja fuera de
la migración masiva cualquier Lambda que dependa de un layer sin build para la versión nueva, y
repórtalo en vez de migrarlo a ciegas. Aplica el cambio con un `grep`+`sed` acotado a los
directorios `cdk/` de los repos auditados, con exclusiones explícitas para lo bloqueado, y
verifica al final que no queden ocurrencias del runtime viejo fuera de esas exclusiones.

## Fase 8 — Calidad medible

Mide densidad de evidencia (citas `archivo:línea` por página) por agente para detectar quién está
produciendo documentación floja y reasignarle esas páginas a otro carril.

## Fase 9 — Cierre

Haz push de la rama de cada repo y de la wiki, comprobando primero que no haya divergencia con el
remoto (fetch + `git rev-list --count HEAD..origin/<rama>` antes de empujar).

## Convención de wiki (Azure DevOps)

Página de unidad, en este orden: `Propósito`, `Patrón de arquitectura y file system` (patrón +
árbol de `src/` comentado), `Flujo` (diagrama), `Secuencia` (mermaid `sequenceDiagram` con el
cliente real como primer participante), `Clases` (diagrama), `Infraestructura`, `Contrato`
(fragmento **OpenAPI 3.0.3** en YAML, no prosa). Páginas `.md` con una subcarpeta homónima para
las subpáginas, más un archivo `.order` por carpeta que fija el orden del árbol.

---

## Antipatrones — lecciones duras (cada una viene de un fallo real)

1. **Los agentes fallan en silencio.** Cuando un agente se queda sin cuota, puede terminar con
   código de salida 0 sin escribir nada. `lane.sh` **debe verificar que el archivo entregable
   existe y es reciente** antes de marcar la unidad como hecha; si no, la marca como fallida.
   *Síntoma real: 31 unidades "hechas" de las que solo 24 existían en disco.*

2. **Nunca edites un script de bash que se está ejecutando.** Bash lee el archivo de forma
   incremental; al editarlo, los procesos vivos leen desde un offset desplazado y revientan con
   errores de sintaxis absurdos. Si hay que cambiar un lane script en marcha, **crea una copia
   con otro nombre** y lanza esa; no toques el original hasta que el proceso viejo termine.

3. **El estado real está en el disco, no en lo que reporta el agente.** Cuenta unidades hechas
   comprobando los archivos entregables y sus fechas de modificación, nunca los logs de salida
   del agente ni contadores que el propio agente imprime.

4. **Verifica la rama de cada repo antes de documentar.** Un repo clonado previamente puede estar
   en otra rama; documentar con el código equivocado obliga a rehacer el trabajo. Además, al
   cambiar a la rama correcta pueden aparecer unidades que solo existen ahí y que no estaban en
   el inventario original.

5. **El registro de reservas debe liberar lo que no se completó.** Reservar antes de ejecutar
   evita duplicados, pero si el agente muere la unidad queda reservada para siempre y nadie la
   vuelve a coger. Reconstruye el registro desde el disco periódicamente.

6. **`zsh` no hace word-splitting de variables sin comillas.** Un bucle `for u in $units` que en
   `bash` itera N veces, en `zsh` pasa la cadena entera como un solo argumento y genera basura
   silenciosamente. Ejecuta los bucles de generación y de orquestación con `bash -c` (o
   directamente `bash script.sh`), nunca dependiendo del shell interactivo del usuario.

7. **Cuidado con el emparejamiento por subcadena.** Buscar archivos por nombre de repo hace que
   `X-Cards` capture también los de `X-Cards-Management`. Usa un patrón delimitado (por ejemplo,
   un separador fijo justo después del nombre) en vez de un `grep`/`find` por substring plano.

8. **Da a los agentes el mapa de dominio, no dejes que adivinen.** Un agente marcó endpoints
   propios como "externos" por no saber que cierto módulo publica su API bajo un base path que no
   coincide con su nombre. Extrae el mapa (base path → módulo) de la propia documentación e
   inyéctalo en el prompt.

9. **Cuotas.** Los agentes CLI se agotan. Ten modelos de respaldo configurados (por ejemplo,
   `cursor-agent --model composer-2.5`, `opencode run --model <modelo-free>`) y reasigna la cola
   del agente caído a otro carril. Un binario también puede romperse: si un agente falla con un
   error de dependencia faltante, limpiar su caché (p. ej. la de `npx`) suele arreglarlo.

10. **Calidad medible.** Mide densidad de evidencia (citas `archivo.ts:línea` por página) por
    agente para detectar quién está produciendo documentación floja y reasignar esas páginas.

## Archivos de la skill

```
mass-repo-documentation/
├── SKILL.md                        (este archivo)
├── README.md                       (arranque rápido en 20 líneas)
└── references/
    ├── lane.sh                     (ejecuta la cola de un carril, con verificación de escritura)
    ├── claim.sh                    (registro de reservas / qué está pendiente)
    ├── autofeed.sh                 (despachador automático entre carriles)
    ├── gen-prompts.sh              (genera un prompt por unidad desde la plantilla)
    ├── import-svgs.sh              (SVG exportado de Lucid → PNG con fondo blanco en la wiki)
    ├── embed-images.sh             (sustituye el enlace a Lucid por la imagen embebida)
    └── templates/
        ├── ms-context-v2.md        (plantilla de prompt por unidad)
        ├── repo-index.md           (plantilla de página índice de repositorio)
        ├── runtime-audit.md        (plantilla de auditoría + migración de runtime)
        └── lucid-spec.md           (formato de diagramas Lucid Standard Import)
```
