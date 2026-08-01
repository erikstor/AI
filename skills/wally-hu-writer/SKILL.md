---
name: wally-hu-writer
description: "Use this skill whenever the user (Erik, dev backend en Wally) needs to write, draft, or refine a Historia de Usuario (HU) for Azure DevOps. Trigger on phrases like 'HU', 'historia de usuario', 'user story', 'ticket de Azure', 'redacta una HU', 'arma la historia para...', 'criterios de aceptación', 'detalle técnico', or whenever the user describes a feature/bug/refactor and wants it formatted as an Azure DevOps work item. The skill produces three structured sections — Descripción, Detalle Técnico, Criterios de Aceptación — and adapts the acceptance-criteria checklist depending on whether the work is backend (TypeScript/Node) or frontend (Flutter). It generates Markdown ready to paste into Azure plus optional .md and .docx files. Use this skill even if the user only gives a short description of the feature — that's the normal entry point."
---

# Wally HU Writer — Generador de Historias de Usuario para Azure DevOps

## Para qué sirve

Erik trabaja en Wally como dev backend y todos los tickets en Azure DevOps siguen un formato fijo con tres bloques: **Descripción**, **Detalle Técnico** y **Criterios de Aceptación**. Los criterios de aceptación tienen un checklist estandarizado que cambia entre backend (TypeScript), frontend web (React, Typescript ) y frontend mobile (Flutter). Esta skill toma una descripción libre del feature/bug y produce la HU completa lista para pegar en Azure.

## Cuándo se dispara

Cualquier mensaje que pida redactar, mejorar o estructurar una HU, ticket, PBI, o user story en Azure. Si el usuario solo describe un feature sin pedir explícitamente la HU, igual se dispara — ese es el caso más común.

## Flujo de trabajo

### 1. Detectar el perfil

Antes de escribir, identifica si la HU es **backend** o **frontend** mirando pistas en el mensaje del usuario:

- **Backend (TypeScript/Node por defecto)**: menciones a endpoints, lambdas, DynamoDB, SQS, SNS, S3, audit trail, microservicios, repos de servicio, `@wallytech/...`, controladores, casos de uso, queries, pruebas con Jest/Vitest. Si no es claramente front, asume backend-TS.
- **Frontend (Web)**: menciones a pantallas, backoffie, navegación, UI/UX, responsive, accesibilidad, consumos de servicios backend.
- **Frontend (Flutter)**: menciones a pantallas, widgets, BLoC/Riverpod/Provider, navegación, UI/UX, screenshots, dispositivo móvil, iOS/Android, `pubspec`, dart, build runner.

Si hay ambigüedad real (p. ej. una integración full-stack), pregunta brevemente: "¿Es para back-TS, frontend web, fullstack o Flutter?". No preguntes si está claro.

### 2. Recopilar lo mínimo necesario

Con la descripción libre del usuario deberías poder inferir:

- **Título corto** (5-10 palabras, en imperativo, con prefijo "[ BACKEND ]|[ FRONTEND ]|[ APP ]")
- **Contexto de negocio** (qué problema resuelve, para quién, resumen de máximo 200 caracteres)
- **Alcance técnico** (qué módulos/servicios/pantallas tocan)
- **Reglas de negocio** explícitas (validaciones, estados, edge cases)

Si falta algo crítico (por ejemplo el módulo no se entiende, o no hay regla de negocio), pregunta solo lo imprescindible — máximo 10 preguntas. No hagas un interrogatorio.

### 3. Redactar la HU

Usa la plantilla de `assets/template.md` como esqueleto. Lee `references/back-ts.md`, `references/frontend-ts.md` `references/flutter.md` según el perfil para sacar el bloque exacto de criterios de aceptación.

Estructura obligatoria:

```
**Título:** <título>

## Descripción
<2–4 párrafos en prosa explicando qué se necesita y por qué.
Incluye persona/rol cuando aplique en formato "Como <rol>, quiero <acción>, para <beneficio>".>

## Detalle Técnico
<lista de tareas técnicas concretas: archivos, servicios, endpoints,
contratos de datos, librerías, flags, migraciones, diagramas (arquitectura, secuencia, flujo, etc.) etc.>

## Criterios de Aceptación
<checklist de criterios — el bloque cambia según back-TS, front-TS o Flutter>
```

### 4. Entregar al usuario

Por defecto, entrega tres salidas:

1. **Markdown en el chat** — bloque listo para copiar-pegar en Azure DevOps. Azure renderiza Markdown bien en los campos de descripción, así que esto es suficiente para el 95% de los casos.
2. **Archivo `.md`** — guarda en `C:\Users\Usuario\Desktop\Wally\HUs\<slug-del-titulo>.md` para tener backup local.
3. **Archivo `.docx`** — solo cuando el usuario lo pida explícitamente o cuando el ticket sea para presentar fuera del equipo. Usa la skill `docx` para generarlo.

Termina la respuesta con links `computer://` a los archivos generados.

## Reglas de redacción

Estas son lecciones de cómo Erik prefiere los tickets — respétalas porque ahorran ida y vuelta:

**Descripción**
- Habla en presente, voz activa, español neutro.
- No uses "el sistema deberá..." — suena a contrato. Mejor "se debe", "se requiere", "el endpoint expone".
- Si hay un bug, describe el comportamiento actual vs esperado en dos párrafos cortos.
- Si es feature nueva, explica el "por qué de negocio" en una frase antes del "qué".

**Detalle Técnico**
- Lista en bullets, cada uno accionable.
- Nombra módulos/servicios/archivos concretos cuando los conozcas. Si no, deja un placeholder claro `<módulo X>` para que Erik lo complete.
- Incluye contratos de datos (entrada/salida usando swagger u openapi) cuando se trate de endpoints.
- Menciona explícitamente integraciones con `@wallytech/sdk-audit`, SQS, SNS, DynamoDB, etc., si aplica.
- Si hay flags de feature, ambientes condicionales o migraciones, dilo.

**Criterios de Aceptación**
- Son checklist con asterisco simple (`*`). Erik usa bullets sin checkbox.
- El primer bloque siempre son criterios funcionales específicos del feature (qué se considera "hecho" desde negocio).
- Después viene el bloque estándar de Wally — backend, frontend web o Flutter — copiado tal cual desde la referencia.

## Ejemplo de tono

Mira `assets/template.md` para ver un esqueleto completo y `references/examples.md` para ver una HU de back-TS, frontend web y otra de Flutter ya completas. Léelas antes de escribir tu primera HU para captar el tono.

## Archivos de la skill

```
wally-hu-writer/
├── SKILL.md           (este archivo)
├── references/
│   ├── back-ts.md     (criterios de aceptación back-TS)
│   ├── flutter.md     (criterios de aceptación Flutter)
│   ├── frontend-web.md     (criterios de aceptación frontend web)
│   └── examples.md    (HUs de ejemplo completas)
└── assets/
    └── template.md    (esqueleto vacío de la HU)
```
