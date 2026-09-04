# Tarea: auditoría de runtime Node.js y handlers callback

Eres un agente de análisis. En esta tarea **NO modificas nada**: solo lees y produces un informe.

## Contexto

El objetivo del equipo es unificar todas las Lambdas del proyecto en el runtime
`<RUNTIME_TARGET>` (ej. `NODEJS_24_X` / `nodejs24.x`).

**Riesgo crítico:** Node.js 24 en Lambda **elimina el soporte de handlers basados en callback**.
Solo admite `async/await`. Una Lambda cuyo handler use la firma `(event, context, callback)` o
llame a `callback(...)` **se romperá** al migrar. Ajusta este riesgo a la versión real que estés
auditando.

## Repositorios a auditar

<REPOS>

## Qué buscar

Para **cada repositorio** de la lista:

1. **Runtime declarado en el CDK**: busca en `<repo>/cdk/` todas las apariciones de
   `Runtime.NODEJS_*` y de cadenas `nodejs*.x`. Anota archivo, línea, y a qué Lambda corresponde.

2. **Handlers callback en el código de los microservicios**: en cada `<repo>/*/src/`, localiza el
   handler exportado (lo que el CDK declara como `handler`, típicamente `index.handler` o
   `index.main`) y determina si:
   - es `async` y devuelve la respuesta → **compatible**
   - recibe un tercer parámetro `callback` o invoca `callback(...)` → **ROMPE**
   - usa `context.done`, `context.succeed` o `context.fail` → **ROMPE**

3. **Otras señales de incompatibilidad** que veas con evidencia: dependencias nativas ancladas a
   una versión de Node, uso de APIs eliminadas, `engines` en `package.json` que fije una versión
   anterior a la objetivo.

4. **Layers con `compatibleRuntime` fijado a la versión vieja.** Es la señal que más se escapa y
   la que rompe el despliegue con más frecuencia: un layer (p. ej. uno con un binario de
   Chromium) puede seguir compilado para el runtime antiguo aunque la Lambda declare el nuevo.
   Búscalo explícitamente en las definiciones de `LayerVersion` / `compatibleRuntimes` del CDK.

## Entregable

Un único archivo: `<OUT>`

Formato:

```markdown
# Auditoría de runtime — <lote>

## Resumen

| Repositorio | Lambdas | Runtimes actuales | Handlers que romperían | Layers desfasados |
|---|---|---|---|---|

## Detalle por repositorio

### <repo>

**Runtimes declarados**
| Archivo:línea | Lambda | Runtime |
|---|---|---|

**Handlers**
| Microservicio | Handler | Firma | ¿Compatible? | Evidencia |
|---|---|---|---|---|

**Layers**
| Layer | compatibleRuntimes declarado | ¿Tiene build para el runtime objetivo? |
|---|---|---|

**Bloqueantes**
Lista de lo que hay que corregir antes de migrar, con `archivo.ts:línea`. Si no hay, escribe
"Ninguno: todos los handlers son async y todos los layers tienen build para el runtime objetivo".
```

## Reglas

- Español. 100 % basado en el código real de la rama indicada. Prohibido inventar.
- Si un microservicio no tiene `src/`, dilo explícitamente.
- No modifiques ningún archivo salvo `<OUT>`. No ejecutes git.

## Al terminar

Imprime solo `DONE AUDIT <lote>` y el número de handlers y layers incompatibles encontrados.

---

## Después de la auditoría: aplicar la migración

Deja fuera del cambio masivo cualquier Lambda que dependa de un layer sin build para la versión
nueva, y repórtalo en vez de migrarlo a ciegas. Para el resto, un cambio de runtime en bloque es
un `grep` + `sed` acotado a los directorios `cdk/` de los repos auditados, con una lista explícita
de exclusiones (una por cada Lambda bloqueada en el paso anterior). Verifica después que no queden
ocurrencias del runtime viejo fuera de las exclusiones.
