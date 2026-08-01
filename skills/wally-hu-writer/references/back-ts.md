# Criterios de Aceptación — Backend (TypeScript / Node)

Este es el bloque estándar que va al final de la sección "Criterios de Aceptación" en TODA HU de backend-TS de Wally. Va después de los criterios funcionales propios del feature.

## Bloque a copiar literal

```markdown
* Audit trail registrado vía `@wallytech/sdk-audit` con action diferenciado para <recurso>
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias que cumplan con la cobertura mencionada anteriormente
* Se debe hacer el despliegue de los ajustes a los ambientes correspondientes ( dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda )
* Se deben entregar las evidencias de las pruebas realizadas a partir de los logs y los registros de auditoria (Links de CloudWatch, registro dynamoDB de auditoria, imágenes u otros elementos que puedan sustentar el funcionamiento en el ambiente de QA)
* Generacion/Actualización de documentación
```

## Cómo personalizar `<recurso>` en el audit trail

El primer bullet menciona "action diferenciado para <recurso>". Reemplaza `<recurso>` por la entidad principal que se está creando/modificando:

- Si la HU es sobre cotizaciones → `quotes`
- Si es sobre transacciones → `transactions`
- Si es sobre usuarios → `users`
- Si es sobre cuentas → `accounts`
- Si es sobre cualquier otra cosa → usa el nombre del recurso en inglés, plural, lowercase

Si la HU no involucra audit trail (ej: mejora de performance pura, refactor sin cambio de comportamiento), **omite ese bullet**. No lo dejes vacío.

## Cuándo agregar bullets extra al bloque

Si el feature tiene aspectos especiales, añade más criterios al bloque ANTES del checklist estándar:

- Si hay migración de datos: `* Script de migración ejecutado en QA y validado contra <criterio>`
- Si hay cambio de contrato API: `* Documentación OpenAPI actualizada y validada por consumidores`
- Si hay nueva variable de entorno: `* Variables de entorno configuradas en todos los ambientes (parameter store / secrets manager)`
- Si hay nueva dependencia o cambio en infra: `* Cambios en infra (terraform/SAM) revisados y aplicados en cada ambiente`

## Lista completa de ambientes

Si el usuario pide referenciar ambientes individualmente, usa exactamente este orden:

1. `dev`
2. `dev-cda`
3. `qa`
4. `qa-cda`
5. `qa-stratus`
6. `prod`
7. `prod-cda`
