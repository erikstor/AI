# Tarea: página índice de repositorio para la wiki

Eres un agente de documentación técnica. **NO modifiques código fuente.**

## Skill obligatorio (si existe)

Lee y aplica `<TEAM_SKILL_PATH>`.

## Contexto

Las páginas de cada unidad (CDK y microservicios) del repositorio `<REPO_NAME>` **ya están
escritas** en `<WIKI_DIR>/`. Tu trabajo es escribir la página índice del repositorio, que las
resume y enlaza.

Antes de escribir: **lee todas** las páginas de `<WIKI_DIR>/` y el CDK del repo
(`<REPO_PATH>/cdk/`) para extraer nombres reales de stack, API, dominio y recursos.

## Entregable

Ruta exacta: `<WIKI_PATH>`

Plantilla (es la convención ya establecida en esta wiki, síguela):

```markdown
# <REPO_NAME>

[[_TOC_]]

Párrafo de 3-5 líneas: qué resuelve el módulo, nombre del stack CDK `...-{env}`, tipo de API y
base path sobre el dominio real.

Fuente: lista de los archivos CDK de los que sale esta información.

## Infraestructura del módulo

Ver [CDK](/Arquitectura/Repositorios/<REPO_NAME>/CDK).

- Viñetas con los recursos reales: API Gateway, tablas DynamoDB, buckets S3, colas SQS,
  secretos, authorizer, triggers de eventos.

<!-- DIAGRAM_PLACEHOLDER -->

## Microservicios

| Microservicio | Handler | HTTP | Auth |
| --- | --- | --- | --- |
| [nombre](/Arquitectura/Repositorios/<REPO_NAME>/nombre) | `{stack}-...-Lda` | `MÉTODO /ruta` | público / CUSTOM / NONE |

Una línea final con runtime y auditoría reales.

## Integraciones

Lista de módulos del proyecto y servicios externos con los que habla este repositorio, con la
dirección de la llamada.

## Hallazgos transversales

Los `> ⚠️` que se repiten en varias unidades del módulo. Omite la sección si no hay.
```

## Reglas

- Español. 100 % basado en el código y en las páginas ya escritas. Prohibido inventar.
- La línea `<!-- DIAGRAM_PLACEHOLDER -->` va sola, literal y exactamente una vez.
- Enlaces de wiki en ruta absoluta sin `.md`.
- Escribe también/actualiza `<WIKI_DIR>/.order` con los nombres de página (sin `.md`), `CDK`
  primero y los microservicios en orden de flujo de negocio, no alfabético.
- No toques ningún otro archivo. No ejecutes git.

## Al terminar

Imprime solo `DONE <REPO_NAME>-INDEX` y 3-5 bullets con los hallazgos transversales del módulo.
