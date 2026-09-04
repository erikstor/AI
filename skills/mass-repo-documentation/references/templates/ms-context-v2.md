# Tarea: documentar una unidad (microservicio / CDK / módulo) de un proyecto TypeScript + AWS Lambda

Eres un agente de documentación técnica. **NO modificas código fuente.**

## Lecturas obligatorias antes de empezar

1. Skill de estándares del equipo (si existe en el proyecto): `<TEAM_SKILL_PATH>`
2. Formato de diagramas: `<LUCID_SPEC_PATH>` (usa `references/templates/lucid-spec.md` de esta skill)
3. Mapa de dominio del proyecto (base path → módulo / repo), si lo has generado — ver fase 2 del
   `SKILL.md`. **No adivines si un endpoint es propio o externo: consulta el mapa.**

## Reglas duras

- Español. 100 % basado en el código real de la rama indicada abajo. **Prohibido inventar.**
- Ignora `node_modules/`, `dist/`, `cdk.out/`, `*.lock`, `package-lock.json`, `pnpm-lock.yaml`.
- No ejecutes `git`. No instales dependencias.
- **No incluyas ninguna sección de "Hallazgos"** ni avisos `> ⚠️` salvo que el `SKILL.md` del
  proyecto que invoca esta plantilla diga explícitamente lo contrario.
- El runtime objetivo del proyecto es **<RUNTIME_TARGET>** (ajusta este marcador al stack real
  antes de generar los prompts; en el proyecto de origen de esta skill era `nodejs24.x`).
  Documenta ese valor.

---

## Entregable 1 — Página de wiki

Ruta exacta: `<WIKI_PATH>`

Estructura exacta (respeta títulos y orden):

```markdown
# <UNIT_NAME>

[[_TOC_]]

## Propósito

2-4 líneas: qué resuelve, carpeta del repo y nombre del recurso desplegado.

## Patrón de arquitectura y file system

Patrón real (layer+repository, hexagonal, script plano…) y dónde está la composition root.
Después, árbol de `src/` comentado en bloque de código, con una línea por carpeta explicando
su responsabilidad.

<!-- DIAGRAM_ARCH -->

## Flujo

<!-- DIAGRAM_FLOW -->

## Secuencia

Un bloque ```mermaid``` con `sequenceDiagram`. Incluye al cliente real (app móvil, web o
backoffice) como primer participante.

## Clases

<!-- DIAGRAM_CLASS -->

## Infraestructura

Ver [CDK](/Arquitectura/Repositorios/<REPO_NAME>/CDK).

- Env: variables de entorno reales
- Handler: valor real
- Runtime: <RUNTIME_TARGET>, arquitectura real (ARM64/x86_64)
- Recursos: tablas, buckets, colas y secretos con nombre real

## Contrato

Bloque ```yaml``` con un fragmento **OpenAPI 3.0.3** válido que describa esta unidad:
`openapi`, `info` (title, version), `paths` con el método y ruta reales, `parameters` (headers
obligatorios), `requestBody` con su `schema`, y `responses` con 200 y los códigos de error
reales. Define los esquemas en `components.schemas`.
Si la unidad no expone HTTP (consumer de cola, trigger de bucket, invocación directa), sustituye
el OpenAPI por un bloque ```yaml``` describiendo el evento de entrada y su esquema, y dilo en una
línea encima.
```

Las tres líneas `<!-- DIAGRAM_* -->` van solas, literales y exactamente una vez cada una.

---

## Entregable 2 — README del repo

Ruta exacta: `<UNIT_PATH>/README.md`

Mismas secciones que la wiki pero con más detalle, y con el contrato también en OpenAPI 3.0.3.
Añade `## Tests` al final (qué cubre `test/`, cómo se ejecuta). En el README usa bloques
```mermaid``` para flujo y clases en vez de los marcadores.

---

## Entregable 3 — Tres specs de Lucid

Escribe **tres archivos JSON**, cada uno con el formato de `references/templates/lucid-spec.md`:

1. `<SPEC_DIR>/<UNIT_KEY>__arch.json`
   Arquitectura **solo de esta unidad**: el cliente que la consume, su puerta de entrada (API
   Gateway con la ruta real, o la cola/bucket que la dispara), el propio cómputo, y únicamente
   los recursos y servicios que **esta unidad** toca. **No incluyas el resto de unidades del
   módulo** — el objetivo es quitar ruido.
   Título: `<PROYECTO> · <REPO_NAME> · <UNIT_NAME> — Arquitectura`

2. `<SPEC_DIR>/<UNIT_KEY>__flow.json`
   Flujo funcional como diagrama: empieza por el cliente real, pasa por los pasos del happy path
   y marca las bifurcaciones relevantes. Usa `rectangle` para los pasos y `diamond` para las
   decisiones.
   Título: `<PROYECTO> · <REPO_NAME> · <UNIT_NAME> — Flujo`

3. `<SPEC_DIR>/<UNIT_KEY>__class.json`
   Diagrama de clases con `umlClass`: casos de uso, repositorios, adaptadores y modelos reales,
   con sus propiedades y métodos principales, y las líneas de dependencia entre ellos.
   Título: `<PROYECTO> · <REPO_NAME> · <UNIT_NAME> — Clases`

---

## Al terminar

Imprime solo `DONE <UNIT_NAME>` y una línea diciendo cuántos endpoints documentaste en el OpenAPI.
