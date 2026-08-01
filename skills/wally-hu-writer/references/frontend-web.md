# Criterios de Aceptación — Frontend (React + TypeScript)

Bloque estándar para HU de frontend web React/TypeScript en Wally. Va después de los criterios funcionales propios del feature/pantalla.

## Diferencias clave vs backend

Respecto al bloque de back-TS, el bloque de React **omite** los siguientes puntos porque no aplican:

- ❌ Audit trail vía `@wallytech/sdk-audit` (eso lo registra el backend, no el cliente)
- ❌ Evidencias de CloudWatch / DynamoDB de auditoría

Y **cambia** la naturaleza de las evidencias: en lugar de logs y registros, se piden **videos o screenshots** del comportamiento de la app en el navegador.

A diferencia de Flutter, el bloque de React **sí incluye** una compuerta de calidad de código propia del ecosistema TS: el build debe pasar `tsc` y `eslint` sin errores en el código nuevo (equivalente web al `flutter analyze` limpio).

## Bloque a copiar literal

```markdown
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias y de componentes que cumplan con la cobertura mencionada anteriormente
* El código nuevo compila sin errores de tipado (`tsc --noEmit`) ni de lint (`eslint`)
* Se debe hacer el despliegue de los ajustes a los ambientes correspondientes (dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda)
* Se deben entregar las evidencias de las pruebas realizadas mediante videos o screenshots que demuestren el correcto funcionamiento en el ambiente de QA (incluir flujo completo, casos de error, estados de carga y estados vacíos cuando aplique)
* Generar/Actualización de documentación
```

> Si prefieres un bloque idéntico en tamaño al de Flutter (5 bullets), elimina la línea de `tsc`/`eslint` y trátala como un extra. Recomendado dejarla fija: en un repo TS esa compuerta no es negociable.

## Cuándo agregar bullets extra

- Si es responsive / multi-viewport: `* Validado en desktop, tablet y mobile (breakpoints definidos), sin overflow ni cortes de layout`
- Si aplica cross-browser: `* Validado en Chrome, Safari, Firefox y Edge (últimas 2 versiones)`
- Si hay cambios de assets: `* Assets (imágenes, íconos, lottie, fonts) optimizados en peso e integrados vía el bundler (lazy-load / code-splitting cuando aplique)`
- Si hay cambios de copy: `* Textos validados con producto/UX y centralizados en el archivo de i18n / localización`
- Si hay accesibilidad relevante: `* Cumplimiento de accesibilidad WCAG AA (roles/ARIA, HTML semántico, navegación por teclado, foco visible, contraste)`
- Si hay tracking analítico: `* Eventos de analytics disparados según la matriz de tracking definida`
- Si impacta performance / bundle: `* Sin regresión de performance: bundle dentro del presupuesto y métricas de Lighthouse / Core Web Vitals en verde`
- Si hay formularios: `* Formularios con validación, mensajes de error y estados deshabilitado/cargando manejados`
- Si hay consumo de datos remoto: `* Estados loading / error / empty / success manejados explícitamente en la UI`
- Si hay manejo de sesión/permisos: `* Rutas protegidas y estados de sesión (expirada, sin permisos) resueltos sin dejar la vista en blanco`

## Lista completa de ambientes

Misma lista que backend. En web no hay flavors: cada ambiente se resuelve con **variables de entorno / configuración de build** (p. ej. `.env.<ambiente>` o variables inyectadas en el pipeline) y se publica al bucket/distribución (S3 + CloudFront) correspondiente.

1. `dev`
2. `dev-cda`
3. `qa`
4. `qa-cda`
5. `qa-stratus`
6. `prod`
7. `prod-cda`