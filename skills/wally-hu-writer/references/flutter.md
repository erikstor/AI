# Criterios de Aceptación — Frontend (Flutter)

Bloque estándar para HU de frontend Flutter en Wally. Va después de los criterios funcionales propios del feature/pantalla.

## Diferencias clave vs backend

Respecto al bloque de back-TS, el bloque de Flutter **omite** los siguientes puntos porque no aplican:

- ❌ Audit trail vía `@wallytech/sdk-audit` (eso lo registra el backend, no el cliente)
- ❌ Evidencias de CloudWatch / DynamoDB de auditoría

Y **cambia** la naturaleza de las evidencias: en lugar de logs y registros, se piden **videos o screenshots** del comportamiento de la app.

## Bloque a copiar literal

```markdown
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias que cumplan con la cobertura mencionada anteriormente
* Se debe hacer el despliegue de los ajustes a los ambientes correspondientes (dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda)
* Se deben entregar las evidencias de las pruebas realizadas mediante videos o screenshots que demuestren el correcto funcionamiento en el ambiente de QA (incluir flujo completo, casos de error y estados vacíos cuando aplique)
* Generar/Actualización de documentación
```

## Cuándo agregar bullets extra

- Si toca múltiples plataformas: `* Validado en Android (mínimo 2 tamaños de pantalla) y iOS`
- Si hay cambios de assets: `* Assets (imágenes, lottie, fonts) agregados al pubspec y optimizados en peso`
- Si hay cambios de copy: `* Textos validados con producto/UX y centralizados en archivo de localización`
- Si hay accesibilidad relevante: `* Cumplimiento de accesibilidad (semantics, contraste, tamaños mínimos táctiles)`
- Si hay tracking analítico: `* Eventos de analytics disparados según matriz de tracking definida`

## Lista completa de ambientes

Misma lista que backend (los builds van con flavors apuntando a cada ambiente):

1. `dev`
2. `dev-cda`
3. `qa`
4. `qa-cda`
5. `qa-stratus`
6. `prod`
7. `prod-cda`
