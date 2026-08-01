# HUs de ejemplo

Estas son HUs reales con el formato de Wally para que tomes el tono. Una de back-TS, una de Flutter y una de frontend web (React).

## Ejemplo 1 — Back-TS

**Título:** Habilitar cancelación de cotizaciones expiradas

## Descripción

Como ejecutivo comercial, necesito poder cancelar cotizaciones (quotes) que ya superaron su fecha de vigencia para mantener la base de datos limpia y evitar que estas cotizaciones aparezcan en reportes o sean utilizadas accidentalmente por error.

Hoy las cotizaciones expiradas siguen en estado `ACTIVE` y deben marcarse como `EXPIRED` mediante una acción manual del ejecutivo. Se requiere exponer un endpoint que reciba el `quoteId` y haga la transición de estado validando que la cotización esté efectivamente vencida.

Esta HU es prerrequisito para la PBI #1234 (job automático de limpieza de cotizaciones).

## Detalle Técnico

* Crear endpoint `POST /v1/quotes/:quoteId/expire` en el servicio `quotes-service` que reciba el `quoteId` por path y retorne `{ quoteId, status, expiredAt }`.
* Implementar caso de uso `ExpireQuoteUseCase` con las validaciones: (a) la cotización existe, (b) está en estado `ACTIVE`, (c) `expirationDate < now()`. Si alguna falla, retornar 409 con código de error específico.
* Actualizar registro en tabla DynamoDB `Quotes` cambiando `status` a `EXPIRED` y agregando atributo `expiredAt` con timestamp ISO.
* Publicar evento `quotes.expired` en SNS topic `quotes-events` con payload `{ quoteId, expiredAt, expiredBy }`.
* Integrar `@wallytech/sdk-audit` con action `quotes.expire` registrando `quoteId`, `userId` que ejecutó, y resultado de las validaciones.
* Agregar pruebas unitarias para el caso de uso cubriendo happy path y los tres errores de validación.

## Criterios de Aceptación

* Endpoint responde 200 con el cuerpo definido cuando la cotización es válida y está vencida.
* Endpoint responde 409 con código `QUOTE_NOT_EXPIRED` cuando la cotización aún no vence.
* Endpoint responde 409 con código `QUOTE_NOT_ACTIVE` cuando el estado no es `ACTIVE`.
* Endpoint responde 404 cuando la cotización no existe.
* Después de expirar la cotización, el evento `quotes.expired` se publica correctamente en SNS.
* Audit trail registrado vía `@wallytech/sdk-audit` con action diferenciado para quotes
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias que cumplan con la cobertura mencionada anteriormente
* Se debe hacer el despliegue de los ajustes a los ambientes de dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda
* Se deben entregar las evidencias de las pruebas realizadas a partir de los logs y los registros de auditoria (Links de CloudWatch, registro dynamoDB de auditoria, imágenes u otros elementos que puedan sustentar el funcionamiento en el ambiente de QA)
* Actualización de documentación

---

## Ejemplo 2 — Flutter

**Título:** Mostrar estado de cotización expirada en pantalla de detalle

## Descripción

Como ejecutivo comercial usando la app móvil de Wally, necesito ver claramente cuándo una cotización ya está vencida para no presentarla al cliente y evitar confusiones. Hoy la pantalla de detalle muestra todas las cotizaciones igual sin distinción visual de estado.

Se requiere agregar un badge visual en la parte superior de la pantalla de detalle de cotización que muestre el estado actual (`ACTIVE`, `EXPIRED`, `CONVERTED`) con colores diferenciados, y deshabilitar las acciones de "Enviar al cliente" y "Convertir a venta" cuando la cotización esté en estado `EXPIRED`.

## Detalle Técnico

* Modificar widget `QuoteDetailScreen` ubicado en `lib/features/quotes/presentation/screens/quote_detail_screen.dart` para agregar el componente `QuoteStatusBadge` en la parte superior del Scaffold.
* Crear nuevo widget `QuoteStatusBadge` en `lib/features/quotes/presentation/widgets/` que reciba `QuoteStatus` y retorne un Container con color y texto según el estado: verde para `ACTIVE`, gris para `EXPIRED`, azul para `CONVERTED`.
* Actualizar el BLoC `QuoteDetailBloc` para exponer el estado de la cotización en su `state` y permitir que la UI determine si las acciones están habilitadas o no.
* Deshabilitar visualmente (con opacidad reducida y `onPressed: null`) los botones "Enviar al cliente" y "Convertir a venta" cuando `status == EXPIRED`.
* Agregar tests de widget para `QuoteStatusBadge` cubriendo los tres estados, y test de integración para `QuoteDetailScreen` validando los botones deshabilitados.

## Criterios de Aceptación

* La pantalla de detalle de cotización muestra un badge visual con el estado actual.
* Los colores del badge corresponden con la convención: verde ACTIVE, gris EXPIRED, azul CONVERTED.
* Los botones "Enviar al cliente" y "Convertir a venta" se ven deshabilitados cuando la cotización está expirada.
* Tocar un botón deshabilitado no ejecuta ninguna acción.
* La pantalla mantiene su comportamiento actual para cotizaciones en estado `ACTIVE`.
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias que cumplan con la cobertura mencionada anteriormente
* Se debe hacer el despliegue de los ajustes a los ambientes de dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda
* Se deben entregar las evidencias de las pruebas realizadas mediante videos o screenshots que demuestren el correcto funcionamiento en el ambiente de QA (incluir flujo completo, casos de error y estados vacíos cuando aplique)
* Actualización de documentación

---

## Ejemplo 3 — Frontend web (React + TypeScript)

**Título:** Mostrar estado de cotización expirada en el detalle del panel web

## Descripción

Como ejecutivo comercial que trabaja desde el panel web (back-office) de Wally, necesito ver claramente cuándo una cotización ya está vencida para no presentarla al cliente y evitar confusiones. Hoy la vista de detalle en el panel muestra todas las cotizaciones igual, sin distinción visual de estado.

Se requiere agregar un badge visual en la cabecera de la vista de detalle de cotización que muestre el estado actual (`ACTIVE`, `EXPIRED`, `CONVERTED`) con colores diferenciados, y deshabilitar las acciones de "Enviar al cliente" y "Convertir a venta" cuando la cotización esté en estado `EXPIRED`.

## Detalle Técnico

* Modificar el componente `QuoteDetailPage` en `src/features/quotes/pages/QuoteDetailPage.tsx` para renderizar el componente `QuoteStatusBadge` en la cabecera de la vista.
* Crear el componente `QuoteStatusBadge` en `src/features/quotes/components/QuoteStatusBadge.tsx` que reciba una prop `status: QuoteStatus` y renderice un chip con color y texto según el estado: verde para `ACTIVE`, gris para `EXPIRED`, azul para `CONVERTED`. Tipar `QuoteStatus` como union type (`'ACTIVE' | 'EXPIRED' | 'CONVERTED'`), sin `any`.
* Exponer el estado de la cotización desde el hook `useQuoteDetail` (React Query) para que la UI derive si las acciones están habilitadas.
* Deshabilitar los botones "Enviar al cliente" y "Convertir a venta" (`disabled` + `aria-disabled`) cuando `status === 'EXPIRED'`, evitando que se dispare el handler.
* Manejar en la vista los estados de carga (skeleton), error y vacío mientras se resuelve la query.
* Agregar tests de componente con React Testing Library para `QuoteStatusBadge` (los tres estados) y para `QuoteDetailPage` validando que los botones se ven deshabilitados y que el click no dispara ninguna acción.

## Criterios de Aceptación

* La vista de detalle de cotización muestra un badge visual con el estado actual.
* Los colores del badge corresponden con la convención: verde ACTIVE, gris EXPIRED, azul CONVERTED.
* Los botones "Enviar al cliente" y "Convertir a venta" se ven deshabilitados cuando la cotización está expirada.
* Hacer click en un botón deshabilitado no ejecuta ninguna acción.
* La vista muestra estados de carga, error y vacío mientras resuelve o falla la consulta.
* La vista mantiene su comportamiento actual para cotizaciones en estado `ACTIVE`.
* Cobertura de tests ≥ 90% en código nuevo
* Se deben hacer/corregir pruebas unitarias y de componentes que cumplan con la cobertura mencionada anteriormente
* El código nuevo compila sin errores de tipado (`tsc --noEmit`) ni de lint (`eslint`)
* Se debe hacer el despliegue de los ajustes a los ambientes de dev, dev-cda, qa, qa-cda y qa-stratus, prod y prod-cda
* Se deben entregar las evidencias de las pruebas realizadas mediante videos o screenshots que demuestren el correcto funcionamiento en el ambiente de QA (incluir flujo completo, casos de error, estados de carga y estados vacíos cuando aplique)
* Actualización de documentación
* Validado en desktop, tablet y mobile (breakpoints definidos), sin overflow ni cortes de layout
* Validado en Chrome, Safari, Firefox y Edge (últimas 2 versiones)
* Cumplimiento de accesibilidad WCAG AA (roles/ARIA, HTML semántico, navegación por teclado, foco visible, contraste)