# Cómo instalar la skill `wally-hu-writer`

Esta skill está lista para usar. Tienes dos formas de activarla:

## Opción A — Usarla en esta sesión (sin instalar)

Basta con que me digas algo como:

> "Necesito una HU para <descripción del feature>"

Yo voy a leer manualmente el `SKILL.md` y los archivos de referencia, y aplicaré el formato. Funciona pero tienes que recordarme que use la skill.

## Opción B — Instalarla permanentemente para que se dispare sola

Para que Claude la cargue automáticamente cada vez que detecte que estás pidiendo una HU, copia este folder completo a:

```
C:\Users\Usuario\AppData\Roaming\Claude\local-agent-mode-sessions\skills-plugin\<id>\<id>\skills\
```

(donde los `<id>` son los identificadores que ya existen en tu equipo). Una vez copiado, reinicia Cowork y la skill aparecerá en tu lista de skills disponibles. A partir de ahí cualquier mensaje como "redacta una HU" o "ayúdame con el ticket de Azure" la disparará automáticamente.

Alternativamente, si prefieres mantener el folder donde está y solo crear un acceso directo simbólico (Windows: `mklink /D`), también funciona.

## Estructura

```
wally-hu-writer/
├── SKILL.md             (entrada principal — descripción + flujo de trabajo)
├── INSTALACION.md       (este archivo)
├── assets/
│   └── template.md      (esqueleto vacío de la HU)
└── references/
    ├── back-ts.md       (criterios estándar para backend TypeScript)
    ├── flutter.md       (criterios estándar para frontend Flutter)
    └── examples.md      (HUs completas de ejemplo)
```

## Cómo modificarla

Si quieres cambiar los criterios de aceptación estándar (por ejemplo si Wally agrega un nuevo ambiente o si cambia el SDK de auditoría), edita directamente:

- `references/back-ts.md` para tocar el bloque de backend
- `references/flutter.md` para tocar el bloque de frontend
- `references/examples.md` si quieres cambiar el tono de los ejemplos
- `SKILL.md` solo si quieres ajustar el flujo de trabajo o cómo decide entre back-TS y Flutter

No necesitas reiniciar nada después de editar — los cambios se reflejan en la próxima invocación.
