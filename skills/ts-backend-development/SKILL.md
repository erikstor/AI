---
name: ts-backend-development
description: >
  Estándares y patrones para los microservicios backend en TypeScript/Node.js del
  proyecto Wally (Lambdas sobre AWS). Úsala SIEMPRE que se cree, modifique,
  refactorice o revise un microservicio de Wally, o al trabajar en: arquitectura
  (layer+repository, clean+repository, hexagonal clásica, hexagonal+commands),
  patrones GoF, APIs REST, repositorios y capa de servicio, base de datos y N+1,
  caché cache-aside en la Lambda, auth vía Lambda Authorizer, rate limiting en API
  Gateway, logging y tracing con AWS Lambda Powertools, ofuscación de PII/PAN,
  auditoría con @wallytech/sdk-audit, testing (use cases, adaptadores y E2E de
  Lambdas), infraestructura con AWS CDK, webpack, dependencias con pnpm y la
  verificación final pre-commit. Aplica aunque el usuario solo describa la feature o
  el bug sin nombrar "arquitectura" ni "patrón". Es específica de Wally: NO la uses
  para imponer pnpm/webpack/CDK en repos ajenos a Wally, ni para frontend
  (React/Vue/Flutter). Puedes usarla si el desarrollador la pide por fuera de Wally
---

# TS Backend Development

Skill para construir y mantener sistemas backend en TypeScript con código limpio, arquitectura sostenible y pruebas en todas las capas.

## Cuándo Activar

- Iniciar un nuevo proyecto, matenimiento de un microservicio o módulo backend en TypeScript
- Revisar código para calidad, mantenibilidad y consistencia
- Refactorizar código existente para seguir convenciones
- Diseñar APIs REST
- Implementar cualquiera de las cuatro arquitecturas de Wally: layer + repository, clean + repository, hexagonal clásica o hexagonal + commands
- Aplicar patrones de diseño GoF para resolver problemas concretos
- Escribir pruebas unitarias y E2E (incluyendo Lambdas)
- Optimizar consultas a base de datos, caching (cache-aside) o manejo de errores
- Configurar autorización (lambda authorizer), rate limiting y logs en API Gateway
- Definir infraestructura como código con AWS CDK siguiendo el patrón de carpetas de Wally
- Correr la verificación final pre-commit (tests, build y auditoría de vulnerabilidades)
- Migrar sistemas legacy o framework-heavy hacia dominio desacoplado

## Límites de Alcance

Este skill cubre:

- TypeScript/Node.js backend (Lambdas, Express, Next.js API routes, NestJS, etc.)
- Principios y convenciones de código agnósticos de framework
- Patrones de diseño clásicos con ejemplos TypeScript
- Las cuatro arquitecturas de Wally (layer + repository, clean + repository, hexagonal clásica y hexagonal + commands) aplicadas a servicios backend
- Patrones de API, base de datos, caché (cache-aside), auth (lambda authorizer), rate limiting y logging (Powertools)
- Testing de dominio (opcional), use cases/command handlers y E2E serverless
- Infraestructura como código con AWS CDK

No usar como fuente principal para:

- Patrones específicos de frontend (React, Vue, etc.)

---

## 1. Principios de Calidad de Código

### 1.1 Legibilidad Primero

El código se lee más de lo que se escribe. Nombres claros, código auto-documentado, formato consistente.

### 1.2 KISS (Keep It Simple, Stupid)

Solución más simple que funcione. Evitar sobreingeniería. Sin optimización prematura. Fácil de entender > código inteligente.

### 1.3 DRY (Don't Repeat Yourself)

Extraer lógica común en funciones. Compartir utilidades entre módulos. Evitar programación por copiar y pegar.

### 1.4 YAGNI (You Aren't Gonna Need It)

No construir features antes de que sean necesarias. Evitar generalidad especulativa. Empezar simple, refactorizar cuando sea requerido.

### 1.5 Documentacion del codigo

El codigo debe ser documentado usando JSDocs y en caso de agregar comentarios deben ser puntuales. Todas las clases y todos los metodos deben ser documentados.
Además los metodos que reciban parametros deben tener su respectivo @param, @example, @returns, @error, etc.

### 1.5.1 Documentacion general

Para la documentacion general se debera usar la carpeta "docs" en donde se encontrarán:

* Diagramas de arquitectura
* Diagrama de flujo
* Diagrama de secuencia
* Diagrama de clases
* Infraestructura empleada para ese microservicio
* Swagger u openapi
* Otros: son todos los archivos que considere el desarrollador importantes para que la documentacion sea clara.

El Readme de cada microservicio debera recopilar toda esa información en un solo lugar en la raiz de la carpeta que aloja el microservicio.


### 1.6 No hardcoding ni magic numbers

En caso de necesitar strings o numeros especificos para el funcionamiento del sistema estos deberan ir en una constante. Aplica para regex también.

---

## 2. Estándares TypeScript

### 2.1 Nomenclatura de Variables

```typescript
// ✓ BIEN: Nombres descriptivos
const marketSearchQuery = "election";
const isUserAuthenticated = true;
const totalRevenue = 1000;

// ✗ MAL: Nombres poco claros
const q = "election";
const flag = true;
const x = 1000;
```

### 2.2 Nomenclatura de Funciones

```typescript
// ✓ BIEN: Patrón verbo-sustantivo
async function fetchMarketData(marketId: string): Promise<MarketData> {}
function calculateSimilarity(a: number[], b: number[]): number {}
function isValidEmail(email: string): boolean {}

// ✗ MAL: Poco claro o solo sustantivo
async function market(id: string) {}
function similarity(a, b) {}
function email(e) {}
```

### 2.3 Inmutabilidad (CRÍTICO)

```typescript
// ✓ BIEN: Siempre usar operador spread
const updatedUser = { ...user, name: "New Name" };
const updatedArray = [...items, newItem];

// ✗ MAL: Nunca mutar directamente
user.name = "New Name";
items.push(newItem);
```

### 2.4 Manejo de Errores

Regla base: nunca dejar un `await` sin control de fallo. Toda operación de IO (HTTP, DB, colas) valida su resultado y traduce el fallo a un error tipado; los errores se propagan como **clases** (no strings) y se mapean a HTTP en el borde (controller/adapter de entrada).

```typescript
// ✓ BIEN: valida la respuesta y lanza un error tipado
async function fetchData(url: string): Promise<Data> {
  const response = await fetch(url);
  if (!response.ok) {
    throw new ApiError(
      response.status,
      `HTTP ${response.status}: ${response.statusText}`,
    );
  }
  return response.json();
}

// ✗ MAL: sin manejo de errores (un 4xx/5xx se cuela como body "válido")
async function fetchData(url: string) {
  const response = await fetch(url);
  return response.json();
}
```

#### 2.4.1 Llamadas HTTP: `fetch` vs `axios`

En Wally conviven los dos clientes. La diferencia clave en el manejo de errores: **`fetch` no lanza en HTTP 4xx/5xx** (hay que revisar `response.ok`), mientras que **`axios` sí lanza** y el detalle viaja en `error.response`.

**Con `fetch`** (verificar `response.ok` explícitamente):

```typescript
// adapters/CatalogAdapter.ts (patrón Wally)
async fetchCardStatusList(): Promise<CardStatus[]> {
  const response = await fetch(this.catalogUrl, {
    method: 'GET',
    headers: { 'Content-Type': 'application/json' },
  })

  if (!response.ok) {
    const text = await response.text().catch(() => '')   // no romper si el body no es texto
    throw new BusinessError({
      statusCode: response.status,
      code: 'CATALOG_ERROR',
      message: 'No se pudo obtener catálogo',
      title: 'Service Error',
      details: `Status ${response.status}: ${text}`,
    })
  }

  return (await response.json()).CardStatus
}
```

**Con `axios`** (lanza en no-2xx; el detalle va en `error.response`):

```typescript
// services/TransferServices.ts (patrón Wally)
private handlerError(e: any): never {
  if (e.response) {
    // Error HTTP del servicio remoto: status + body del upstream
    throw new ServiceError(e.response.data, e.response.status)
  }
  // Error de red/timeout (sin respuesta): re-propagar
  throw e
}

async fetchFees(params: FeesInput): Promise<Fees> {
  try {
    const response = await axios.post(this.serviceUrl, params, {
      headers: { Authorization: this.auth },
    })
    return { commission: response.data.commission, tax: response.data.tax }
  } catch (error) {
    this.handlerError(error)
  }
}
```

Guía: normalizar SIEMPRE hacia una clase de error de negocio/servicio (`BusinessError`/`ServiceError`) para que el borde no dependa de si el cliente fue `fetch` o `axios`. Distinguir error HTTP (`e.response` / `!response.ok`) de error de red/timeout (sin respuesta).

#### 2.4.2 Clases de Errores de Negocio

Los errores se modelan como una **jerarquía de clases** con una base que conoce su `code`, `statusCode`, `title` y sabe serializarse a HTTP (`toResponse`). Las excepciones de dominio extienden esa base; el `code` es estable (contrato para el cliente) y el `message` legible.

```typescript
// domain/exceptions/core/BaseException.ts (patrón Wally)
export class BaseException extends Error implements IResponse {
  constructor(
    message: string,
    public readonly code: string,
    public readonly statusCode: number = HTTP_STATUS_CODES.INTERNAL_SERVER_ERROR,
    public readonly data: unknown = {},
    public readonly title: string = "Error",
  ) {
    super(message);
    this.name = this.constructor.name; // nombre real de la subclase en logs/stack
  }

  toResponse(): APIGatewayProxyResult {
    return {
      statusCode: this.statusCode,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: this.title,
        code: this.code,
        message: this.message,
        error: { detail: this.data },
      }),
    };
  }
}
```

Subclases por caso (semántica + `statusCode` fijos), separando errores de dominio (4xx esperables) de errores del sistema (5xx inesperados):

```typescript
// Errores de negocio esperables → 4xx
export class NotFoundException extends BaseException {
  constructor(message: string, data?: unknown) {
    super(
      message,
      "NOT_FOUND",
      HTTP_STATUS_CODES.NOT_FOUND,
      data,
      "Recurso no encontrado",
    );
  }
}

export class TransactionException extends BaseException {
  constructor(message: string, data?: unknown) {
    super(
      message,
      "TRANSACTION_ERROR",
      HTTP_STATUS_CODES.UNPROCESSABLE_ENTITY,
      data,
      "Error de transacción",
    );
  }
}

// Error inesperado del sistema → 5xx
export class SystemException extends BaseException {
  constructor(message: string, data?: unknown) {
    super(
      message,
      "INTERNAL_ERROR",
      HTTP_STATUS_CODES.INTERNAL_SERVER_ERROR,
      data,
      "Error interno",
    );
  }
}
```

Reglas:

- Nada de `throw new Error('...')` suelto en dominio/aplicación: usar una subclase de `BaseException`.
- Los `code`/mensajes van en constantes (`exceptions/constants/`), no hardcodeados (ver 1.6).
- El borde captura, decide por `instanceof` (dominio → su `statusCode`; desconocido → `SystemException`/500) y responde con `toResponse()`.

```typescript
// index.ts / controller — mapeo en el borde
try {
  return await controller.handle(event);
} catch (error) {
  if (error instanceof BaseException) return error.toResponse(); // 4xx de dominio
  Logger.getInstance().error("Error no controlado", error);
  return new SystemException(ERROR_MESSAGES.INTERNAL_ERROR).toResponse(); // 500
}
```

#### 2.4.3 Errores en Promesas con Callbacks (`.then/.catch`)

Cuando se encadena con callbacks en vez de `async/await`, el manejo de error va en `.catch`. El riesgo típico es **tragarse** el error (no re-lanzar) y continuar con un valor `undefined`. La regla: el `.catch` normaliza y **re-lanza** (o retorna un fallback explícito), nunca deja pasar el fallo en silencio.

```typescript
// services/TransferServices.ts (patrón Wally): normaliza en el .catch
const response = await axios
  .post(url)
  .then((r) => r.data as Auth)
  .catch((e) => this.handlerError(e)); // handlerError SIEMPRE lanza (: never)
```

```typescript
// ✗ MAL: el .catch se traga el error → 'user' queda undefined y el fallo se pierde
getUser(id)
  .then((user) => process(user))
  .catch((err) => console.log(err)); // no re-lanza ni retorna fallback

// ✓ BIEN: re-lanzar tipado (o retornar un fallback explícito)
getUser(id)
  .then((user) => process(user))
  .catch((err) => {
    throw new SystemException("No se pudo obtener el usuario", err);
  });
```

Para callbacks en paralelo: `Promise.all` corta ante el primer rechazo; si se necesita recoger todos los resultados y fallos usar `Promise.allSettled` y decidir por cada uno.

#### 2.4.4 Validación de Inputs (`class-validator` + `class-transformer`)

Los DTOs de entrada se declaran como clases con **decoradores** de `class-validator` y mensajes desde constantes; en el borde se hidrata el DTO con `plainToInstance` (`class-transformer`) y se valida con `validate`. Los `ValidationError` se aplanan a mensajes legibles antes de responder 400.

```typescript
// entrypoints/api/model/InputRecharge.ts (patrón Wally)
export class InputRecharge {
  @IsString({
    message: InputRechargeMessageException.INTERNAL_ID_MUST_BE_STRING,
  })
  @IsNotEmpty({ message: InputRechargeMessageException.INTERNAL_ID_REQUIRED })
  internalId!: string;

  @ValidateIf((v: InputRecharge) => v.cardSaved === true) // validación condicional
  @IsNotEmpty({ message: "tokenizeId es requerido cuando cardSaved es true" })
  tokenizeId?: string;

  @IsString({ message: InputRechargeMessageException.NUMBER_MUST_BE_STRING })
  @Matches(/^\d{16}$/, {
    message: InputRechargeMessageException.NUMBER_MAX_16_DIGITS,
  })
  number!: string;

  @IsNumber()
  @IsPositive({
    message: InputRechargeMessageException.AMOUNT_MUST_BE_POSITIVE,
  })
  amount!: number;
}
```

```typescript
// entrypoints/api/RechargeController.ts (patrón Wally)
import { plainToInstance } from "class-transformer";
import { validate } from "class-validator";

const request = plainToInstance(InputRecharge, { ...body, ...params });
const validationErrors = await validate(request);

if (validationErrors.length > 0) {
  const extracted = extractValidationErrors(validationErrors); // agrupa por campo (incluye anidados)
  const messages = flattenErrorMessages(extracted); // lista plana de mensajes
  Logger.getInstance().error("Errores de validación", JSON.stringify(messages));
  throw new InvalidDataException(messages); // → 400 en el borde
}
```

Reglas:

- Un DTO por endpoint; regex de `@Matches` y mensajes en constantes (evita magic strings, ver 1.6 y 2.6).
- `plainToInstance` ANTES de `validate` (los decoradores operan sobre la instancia, no sobre el objeto plano).
- `@ValidateIf` para reglas condicionales; `@IsOptional` para campos realmente opcionales.
- Aplanar los `ValidationError` (helpers `extractValidationErrors` / `flattenErrorMessages`) y devolver 400 con los mensajes; nunca exponer el stack de validación crudo.

### 2.5 Async/Await

```typescript
// ✓ BIEN: Ejecución paralela
const [users, markets, stats] = await Promise.all([
  fetchUsers(),
  fetchMarkets(),
  fetchStats(),
]);

// ✗ MAL: Secuencial cuando no es necesario
const users = await fetchUsers();
const markets = await fetchMarkets();
const stats = await fetchStats();
```

### 2.6 Seguridad de Tipos

```typescript
// ✓ BIEN: Tipos explícitos
interface Market {
  id: string;
  name: string;
  status: "active" | "resolved" | "closed";
  created_at: Date;
}

function getMarket(id: string): Promise<Market> {}

// ✗ MAL: Usar 'any'
function getMarket(id: any): Promise<any> {}
```

### 2.7 Organización de Archivos

En Wally cada microservicio es una Lambda y su carpeta `src/` sigue **una** de estas cuatro estructuras según la arquitectura elegida (ver sección 4). Todas comparten `index.ts` como handler + composition root y una carpeta `utils`/`shared` para helpers, constantes y errores.

#### a) Layer Architecture + Repository Pattern

Capas técnicas horizontales. Ejemplo real: `WA0002-Wallet-Auth/ms-registry`.

```
src/
├─ index.ts                 # Handler Lambda + wiring
├─ adapters/                # Adaptadores a servicios externos (Backoffice, Client, ...)
├─ interfaces/              # Contratos (IAuthProvider, IAuthResponse, ...)
├─ services/                # Lógica de negocio / proveedores (AuthService, CognitoAuthProvider)
├─ useCase/                 # Casos de uso que orquestan services y adapters
├─ models/                  # Modelos y DTOs (Client, ...)
└─ utils/                   # Constants, ErrorHandler, Logger, LogSanitizer, Response, config
test/
└─ adapters/  services/  useCase/  utils/
```

#### b) Clean Architecture + Repository Pattern

Ejemplo real: `WA0002-Wallet-Auth/ms-login`.

```
src/
├─ index.ts                 # Handler Lambda + wiring
├─ adapters/                # Clases para interactuar con servicios externos
├─ interfaces/              # Definiciones de interfaces (repositorios, adaptadores, etc.)
├─ useCase/                 # "Casos de uso" o lógica principal
├─ repository/              # Repositorios (acceso a DB) — cuando hay persistencia propia
├─ models/                  # Modelos, esquemas de validación, DTOs
└─ utils/                   # Constantes, funciones helpers, manejo de errores, etc.
test/
└─ adapters/  useCase/  utils/  mocks/
```

> `ms-login` concentra la persistencia y los SDK externos dentro de `adapters/` (CognitoAuthAdapter, SessionStoreAdapter, AwsSecretsProvider). Cuando un servicio tiene una capa de repositorio explícita se usa la carpeta `repository/`, como en `WA0001-Transfer-Services/ms-cache-token`.

#### c) Hexagonal + Commands (hexagonal con sistema de comandos)

Combina la separación de responsabilidades de la hexagonal clásica con un **sistema de comandos**: cada operación del dominio se modela como un `Command` (objeto inmutable con los datos ya validados/enriquecidos) y su `CommandHandler` (ejecuta la operación contra los puertos). Los puertos viven en `domain/ports`, los adaptadores los implementan y `entrypoints/` son los adaptadores primarios.

```
src/
├─ index.ts                      # Handler Lambda + composition root
├─ adapters/                     # Adaptadores secundarios (implementan los ports)
│  ├─ repository/                # DynamoTransactionRepository, DynamoCustomerRepository, ...
│  └─ service/                   # CyberSourcePaymentService, AwsSecretService, ...
├─ domain/                       # Núcleo de negocio (sin frameworks)
│  ├─ commands/                  # Objetos Command (GetCustomerCommand, PaymentCommand, ...)
│  ├─ command_handlers/          # Handlers que ejecutan cada Command
│  ├─ model/                     # Entidades, builders y sus interfaces
│  ├─ ports/                     # Interfaces de puertos (ITransactionRepository, IPaymentService)
│  ├─ exceptions/                # Excepciones de dominio + core + constants
│  └─ common/                    # Respuestas y consts compartidas del dominio
├─ entrypoints/                  # Adaptadores primarios (puntos de entrada)
│  └─ api/                       # RechargeController + model/ (InputRecharge DTOs)
├─ infra/                        # Logger, Tracer, Dynamodb, Audit (infraestructura transversal)
└─ utils/                        # Helpers, consts, validación de env
test/                            # Espeja src/: domain/, entrypoints/, adapters/*
```

#### d) Hexagonal clásica (Ports & Adapters con use-cases)

Puertos inbound/outbound explícitos y casos de uso sin sistema de comandos. Ejemplo real: `WA0002-Wallet-Terms/ms-write-contracts`.

```
src/
├─ index.ts
├─ domain/                       # Entidades, value objects y errores de dominio
│  └─ errors/
├─ application/                  # Capa de aplicación
│  ├─ dto/                       # WriteContractInput / WriteContractOutput
│  ├─ ports/inbound/             # WriteContractPort (contrato del caso de uso)
│  ├─ ports/outbound/            # ContractRepositoryPort, ClockPort
│  └─ use-cases/                 # WriteContractUseCase
├─ adapters/
│  ├─ inbound/http/              # ApiGatewayWriteContractHandler (driving adapter)
│  └─ outbound/s3|clock/         # S3ContractRepository, SystemClock (driven adapters)
├─ composition/                  # contractsContainer (wiring)
└─ utils/                        # Logger, Tracer (Powertools)
```

**Reglas transversales de organización (todas las arquitecturas):**

- `index.ts` es el handler de la Lambda y el composition root: valida env, arma el grafo de dependencias y delega en el controller/use case.
- No hay `magic numbers`/strings sueltos: van en `utils/Constants.ts` o `consts/` (ver 1.6).
- Los errores se modelan como clases (`exceptions/`, `errors/` o `utils/Errors.ts`) y se mapean a HTTP en el adaptador/controller de entrada.
- El logging y el tracing viven en `infra/` o `utils/` como singletons de Powertools (ver 5.8).

---

## 3. Patrones de Diseño (GoF)

El catálogo completo de cada patrón (intención, problema que resuelve, ejemplo TypeScript y caso de uso backend real) está en **`references/design-patterns.md`**. Consúltalo al implementar un patrón concreto. Abajo, la guía rápida para elegir cuál usar.

### 3.4 Guía de Selección de Patrones

| Problema                                    | Patrón Recomendado      |
| ------------------------------------------- | ----------------------- |
| Crear objetos sin conocer la clase concreta | Factory Method          |
| Construir objetos complejos paso a paso     | Builder                 |
| Asegurar una única instancia                | Singleton               |
| Interfaces incompatibles                    | Adapter                 |
| Añadir comportamiento dinámicamente         | Decorator               |
| Simplificar un subsistema complejo          | Facade                  |
| Controlar acceso a un objeto                | Proxy                   |
| Algoritmos intercambiables                  | Strategy                |
| Eventos → múltiples reacciones              | Observer                |
| Encapsular operaciones para cola/undo       | Command                 |
| Pipeline de validación/procesamiento        | Chain of Responsibility |
| Esqueleto de algoritmo con pasos variables  | Template Method         |

---

## 4. Arquitecturas de Referencia (Wally)

Wally usa cuatro arquitecturas backend. Todas comparten el mismo objetivo —mantener la lógica de negocio independiente de frameworks, transporte y persistencia— y la misma regla: **las dependencias apuntan hacia adentro** (los adaptadores dependen del núcleo, nunca al revés). Cambian en cómo organizan las capas y cómo orquestan el caso de uso.

Guía rápida de selección:

| Arquitectura         | Cuándo usarla                                                | Ejemplo Wally              |
| -------------------- | ------------------------------------------------------------ | -------------------------- |
| Layer + Repository   | Servicios pequeños / CRUD con capas técnicas claras          | `ms-registry`              |
| Clean + Repository   | Servicio con reglas de negocio y varios proveedores externos | `ms-login`                 |
| Hexagonal clásica    | Dominio rico con puertos inbound/outbound y use cases        | `ms-write-contracts`       |
| Hexagonal + Commands | Flujos con muchos pasos orquestados (cada paso = comando)    | `ms-recharge-confirmation` |

El detalle de cada arquitectura (flujo de una request, estructura de carpetas, ejemplos de wiring y anti-patrones específicos) está en **`references/architectures.md`**, junto con los anti-patrones comunes a todas. Consúltalo al implementar o migrar un servicio; la tabla de arriba basta para elegir cuál usar.

---

## 5. Patrones Backend

### 5.1 Diseño de APIs REST

```
GET    /api/orders              # Listar recursos
GET    /api/orders/:id          # Obtener recurso
POST   /api/orders              # Crear recurso
PUT    /api/orders/:id          # Reemplazar recurso
PATCH  /api/orders/:id          # Actualizar recurso
DELETE /api/orders/:id          # Eliminar recurso

GET /api/orders?status=active&sort=volume&limit=20&offset=0
```

#### Formato de Respuesta Consistente

Un **único** envelope en toda la API. El de error DEBE coincidir con lo que serializa `BaseException.toResponse()` (ver 2.4.2); no existe una tercera forma.

```typescript
// Éxito
interface ApiSuccess<T> {
  success: true;
  data: T;
}

// Error — EXACTAMENTE lo que emite BaseException.toResponse()
interface ApiError {
  title: string; // categoría legible ("Error de validación")
  code: string; // código ESTABLE, contrato con el cliente ("VALIDATION_ERROR")
  message: string; // mensaje legible
  error: { detail: unknown }; // datos de apoyo (es un OBJETO, no un string)
}
```

- Toda respuesta de error (4xx/5xx) sale por `toResponse()` (`ApiError`); el éxito usa `ApiSuccess`.
- Los tests asertan sobre `body.code` / `body.message` (contrato estable), **nunca** sobre `body.error` (que es un objeto `{ detail }`). Ver 6.5.

### 5.2 Repository Pattern

```typescript
interface OrderRepository {
  findAll(filters?: OrderFilters): Promise<Order[]>;
  findById(id: string): Promise<Order | null>;
  create(data: CreateOrderDto): Promise<Order>;
  update(id: string, data: UpdateOrderDto): Promise<Order>;
  delete(id: string): Promise<void>;
}
```

### 5.3 Service Layer Pattern

```typescript
const DEFAULT_SEARCH_LIMIT = 10; // sin magic numbers (ver 1.6)

class OrderService {
  constructor(private readonly orderRepo: OrderRepository) {}

  async searchOrders(
    query: string,
    limit = DEFAULT_SEARCH_LIMIT,
  ): Promise<Order[]> {
    const embedding = await generateEmbedding(query);
    const results = await this.vectorSearch(embedding, limit);
    const orders = await this.orderRepo.findByIds(results.map((r) => r.id));

    // score por id: O(1) en el comparador (evita find O(n²))
    const scoreById = new Map(results.map((r) => [r.id, r.score]));
    // copia inmutable (ver 2.3) + orden por score DESC (más relevante primero)
    return [...orders].sort(
      (a, b) => (scoreById.get(b.id) ?? 0) - (scoreById.get(a.id) ?? 0),
    );
  }
}
```

### 5.4 Base de Datos

#### Prevención de N+1

```typescript
// ✗ MAL: N+1 queries
const orders = await getOrders();
for (const order of orders) {
  order.creator = await getUser(order.creatorId); // N queries
}

// ✓ BIEN: Batch fetch
const orders = await getOrders();
const creatorIds = orders.map((o) => o.creatorId);
const creators = await getUsers(creatorIds); // 1 query
const creatorMap = new Map(creators.map((c) => [c.id, c]));
orders.forEach((order) => {
  order.creator = creatorMap.get(order.creatorId);
});
```

### 5.5 Caching

**Regla Wally: priorizar cache-aside en memoria del contenedor de la Lambda.** No introducir Redis, Memcached ni ElastiCache salvo que se especifique explícitamente (implican VPC, mayor cold start y costo). La caché vive **fuera** del handler: se llena en cold start y se reutiliza en invocaciones _warm_ de la misma instancia; se descarta al reciclar el contenedor.

Patrón cache-aside con TTL en memoria (`ms-parametrics`):

```typescript
// TtlCache: caché en memoria con expiración por TTL. Vive en el contenedor de ejecución.
export class TtlCache<T> {
  private readonly store = new Map<string, { value: T; expiresAt: number }>();
  constructor(private readonly ttlMs: number) {}

  get(key: string): T | undefined {
    const entry = this.store.get(key);
    if (!entry) return undefined;
    if (Date.now() >= entry.expiresAt) {
      this.store.delete(key);
      return undefined;
    }
    return entry.value;
  }
  set(key: string, value: T): void {
    this.store.set(key, { value, expiresAt: Date.now() + this.ttlMs });
  }
}
```

Se antepone como **decorador** del repositorio (implementa el mismo puerto), transparente para el caso de uso:

```typescript
// CachedCatalogRepository decora al repo real y aplica cache-aside
export class CachedCatalogRepository implements CatalogRepositoryPort {
  private readonly cache = new TtlCache<CatalogGroupResult>(this.ttlMs);
  constructor(
    private readonly inner: CatalogRepositoryPort,
    private readonly ttlMs: number,
  ) {}

  async getByGroup(query: CatalogQuery): Promise<CatalogGroupResult> {
    const key = `${query.group}|${query.codeCountry ?? ""}|${query.parent ?? ""}`;
    const hit = this.cache.get(key);
    if (hit) return hit; // cache hit
    const result = await this.inner.getByGroup(query); // miss → consulta el origen
    this.cache.set(key, result); // y guarda
    return result;
  }
}
```

Para valores únicos (secretos, tokens) basta una variable a nivel de módulo:

```typescript
// SecretsCache (ms-cache-token): cold start ~150ms, warm <1ms
const SECRET_TTL_MS = 15 * 60 * 1000; // TTL: alinear con la rotación en Secrets Manager
let cached: { value: SecretModel; expiresAt: number } | null = null;

export async function getCachedSecret(force = false): Promise<SecretModel> {
  if (!force && cached && Date.now() < cached.expiresAt) return cached.value; // warm y vigente
  const value = await fetchFromSecretsManager(); // cold o expirado: refresca
  cached = { value, expiresAt: Date.now() + SECRET_TTL_MS };
  return value;
}
```

> Sin TTL, un contenedor _warm_ conserva un secreto **rotado** hasta reciclarse. Con TTL expira solo; ante un 401/403 del proveedor (secreto ya rotado), reintentar **una** vez con `getCachedSecret(true)`.

Cuando se necesita caché **compartida entre instancias** (no es lo habitual), Wally usa una tabla DynamoDB como store con TTL y locks (ej. `ms-cache-token`: `getTokenCache`, `saveTokenCache`, `lockRecord`) en vez de Redis/Memcached.

### 5.6 Autenticación y Autorización

En Wally la autenticación y la autorización **no** se resuelven dentro de cada microservicio: las centraliza una **Lambda Authorizer** enganchada al API Gateway. Cada servicio confía en que, si la petición llegó al handler, ya fue autenticada y autorizada por el authorizer; el handler sólo lee del contexto lo que inyecta el authorizer (claims/identidad) si lo necesita.

El authorizer se declara **una sola vez** en la `BaseApi` (CDK) como `RequestAuthorizer` que apunta a la Lambda autorizadora (referenciada por ARN desde `parameters.ts`), tomando el token del header `Authorization`:

```typescript
// cdk/services/apis.ts — se crea el authorizer una sola vez
private setAuthorizer(): void {
  const authLambda = Function.fromFunctionArn(this.stack, `...-auth`,
    `arn:aws:lambda:${this.stack.region}:${this.stack.account}:function:${this.stack.props?.parameters.authorizerLambda}`)

  this._authorizer = new RequestAuthorizer(this.stack, `${this.stack.stackName}-authorizer`, {
    handler: authLambda,
    identitySources: [IdentitySource.header('Authorization')],
    resultsCacheTtl: Duration.seconds(0),
    assumeRole: authRoleLambda,
  })
  this._authorizer._attachToApi(this.api)
}
```

Cada endpoint se protege declarando `authorizationType: CUSTOM` y reutilizando ese authorizer:

```typescript
// cdk/services/list-tokenization/ListTokenizationApi.ts
resource.addMethod("GET", new LambdaIntegration(lambda), {
  methodResponses: [
    { statusCode: "200" },
    { statusCode: "401" },
    { statusCode: "500" },
  ],
  authorizer: {
    authorizationType: AuthorizationType.CUSTOM,
    authorizerId: baseApi._authorizer.authorizerId,
  },
});
```

Implicaciones para el código del microservicio:

- **No** implementar verificación de JWT ni RBAC dentro del handler; eso vive en la Lambda autorizadora compartida (`parameters.authorizerLambda` / `authorizerRole`).
- El ARN y el rol del authorizer son parámetros por entorno en `parameters.ts` (`authorizerLambda`, `authorizerRole`), nunca hardcodeados.
- Si el servicio necesita la identidad, la lee de `event.requestContext.authorizer` (claims propagados), no de un secreto local.
- Un endpoint público es la excepción y debe documentarse explícitamente al omitir el authorizer.

### 5.7 Rate Limiting

En Wally el rate limiting **no** se implementa en el código de la Lambda: se configura en el **API Gateway** vía throttling (rate y burst) en las `deployOptions` del stage. Hoy los valores están hardcodeados en `apis.ts`; la regla es **moverlos a `parameters.ts`** para tratarlos como constantes por entorno y evitar magic numbers (ver 1.6).

Estado actual (a corregir — valores mágicos en `apis.ts`):

```typescript
// cdk/services/apis.ts (deployOptions del stage) — ANTES
deployOptions: {
  // ...
  throttlingBurstLimit: 12,   // ✗ magic number
  throttlingRateLimit: 12,    // ✗ magic number
}
```

Objetivo — los límites viven en `parameters.ts` por entorno:

```typescript
// cdk/config/parameters.ts — DESPUÉS
const envParameters = (env: string): IEnvParameters => ({
  region: "us-east-1",
  // ...resto de parámetros...
  // Throttling del API Gateway (rate/burst) como parámetros por entorno
  apiThrottlingRateLimit: 12,
  apiThrottlingBurstLimit: 12,
});
```

```typescript
// cdk/services/apis.ts — DESPUÉS, consumiendo los parámetros
deployOptions: {
  // ...
  throttlingRateLimit: this.stack.props?.parameters.apiThrottlingRateLimit,
  throttlingBurstLimit: this.stack.props?.parameters.apiThrottlingBurstLimit,
}
```

Ventajas: un único lugar por entorno para ajustar la capacidad, sin tocar la lógica de construcción de la API; `parameters.ts` funciona como archivo de constantes/configuración (igual que las tablas, URLs y ARNs que ya viven ahí). Para límites por-cliente/plan se usarían Usage Plans + API Keys de API Gateway, también parametrizados.

### 5.8 Logging Estructurado y Tracing

Wally usa **AWS Lambda Powertools** para logs estructurados y trazas: `@aws-lambda-powertools/logger` y `@aws-lambda-powertools/tracer`. Ambos se exponen como **singletons por contenedor** (una instancia por invocación) para correlacionar todos los logs/segmentos de una misma ejecución. La capa de Powertools se adjunta a la Lambda vía `parameters.powerToolsLayer` en CDK.

Logger (singleton ligado al `Context` de la Lambda):

```typescript
// utils/Logger.ts (ms-write-contracts)
import { Logger as LoggerPower } from "@aws-lambda-powertools/logger";
import { Context } from "aws-lambda";

const DEFAULT_SERVICE_NAME =
  process.env.AWS_LAMBDA_FUNCTION_NAME ?? "ms-write-contracts";

class Logger {
  private static instance: LoggerPower;

  /** Crea una instancia por defecto de forma perezosa (para adapters y tests). */
  static getInstance(): LoggerPower {
    if (!Logger.instance)
      Logger.instance = new LoggerPower({ serviceName: DEFAULT_SERVICE_NAME });
    return Logger.instance;
  }

  /** En el handler: liga el logger al Context (requestId, coldStart, functionName, ...). */
  static setInstance(context: Context): void {
    Logger.instance = new LoggerPower({ serviceName: context.functionName });
    Logger.instance.addContext(context);
  }
}
export default Logger;
```

Tracer (singleton; instrumenta clientes del AWS SDK v3 con X-Ray):

```typescript
// utils/Tracer.ts
import { Tracer as TracerPower } from "@aws-lambda-powertools/tracer";
const SERVICE_NAME =
  process.env.AWS_LAMBDA_FUNCTION_NAME ?? "ms-write-contracts";

class Tracer {
  private static instance: TracerPower;
  static getInstance(): TracerPower {
    if (!Tracer.instance)
      Tracer.instance = new TracerPower({ serviceName: SERVICE_NAME });
    return Tracer.instance;
  }
}
export default Tracer;
```

Uso en el handler (primero se liga el Context, luego se loguea; se instrumentan los clientes AWS):

```typescript
export const handler = async (event, context) => {
  Logger.setInstance(context); // enriquece todos los logs
  Logger.getInstance().info("Evento recibido", { path: event.path });
  const db = Tracer.getInstance().captureAWSv3Client(new DynamoDBClient({})); // subsegmentos X-Ray
  // ...
};
```

Buenas prácticas:

- Un logger/tracer por contenedor (singleton), ligado al `Context` en el `index.ts`.
- Requiere `tracing: Tracing.ACTIVE` en la Lambda (CDK) para emitir trazas; si no, el tracer es no-op.
- Nunca loguear PII/PAN completos: enmascarar (`maskToken`, `****` + últimos 4) y sanitizar (ver `LogSanitizer`).
- La capa Powertools se referencia desde `parameters.powerToolsLayer`, no se hardcodea el ARN.

### 5.9 Ofuscación de Datos Sensibles (PII y PAN)

**Regla: ningún dato sensible del usuario se registra, responde ni persiste en claro.** Se ofusca (enmascara) o se elimina antes de logs, respuestas de API, mensajes de auditoría y trazas. Para **tarjetas bancarias (PAN)** la única parte que puede conservarse son el **BIN (primeros 6 dígitos) + los últimos 4**; los dígitos intermedios van enmascarados.

Datos sensibles típicos: PAN/número de tarjeta, CVV/CVN (nunca se conserva, ni enmascarado), fecha de expiración, tokens/JWT, `client_secret`/secretos, contraseñas, email, teléfono y documentos de identidad.

Enmascarado de tarjeta — conserva solo BIN (6) + últimos 4:

```typescript
// utils/maskCardNumber.ts
const CARD_KEEP_FIRST = 6; // BIN
const CARD_KEEP_LAST = 4;

/** 4111111111111111 → 411111******1111 (solo primeros 6 y últimos 4). */
export function maskCardNumber(pan: string): string {
  const digits = pan.replace(/\D/g, ""); // normaliza (quita espacios/guiones)
  if (digits.length < CARD_KEEP_FIRST + CARD_KEEP_LAST) return "****";
  const bin = digits.slice(0, CARD_KEEP_FIRST);
  const last4 = digits.slice(-CARD_KEEP_LAST);
  const masked = "*".repeat(digits.length - CARD_KEEP_FIRST - CARD_KEEP_LAST);
  return `${bin}${masked}${last4}`;
}

// utils/maskToken.ts — tokens/JWT/credenciales (patrón Wally)
export function maskToken(token: string): string {
  const t = token.trim();
  if (t.length <= 8) return "****";
  return `${t.slice(0, 4)}****${t.slice(-4)}`;
}
```

Enmascarado de PII y sanitización de objetos antes de loguear (patrón Wally, `LogSanitizer`):

```typescript
// Longitudes en constantes (ver 1.6) — sin magic numbers
const EMAIL_MASK = "***";
const PHONE_KEEP_START = 2;
const PHONE_KEEP_END = 2;
const PHONE_MIN_MASKED = 3;

export class LogSanitizer {
  /** "user@dominio.com" → "u***@d***.com". Bordes seguros: sin local o sin dominio → "***". */
  static maskEmail(email: string): string {
    const at = email.indexOf("@");
    // at<=0: no hay parte local ("@dom.com"); at===len-1: no hay dominio ("user@")
    if (at <= 0 || at === email.length - 1) return EMAIL_MASK;

    const local = email.slice(0, at);
    const domain = email.slice(at + 1);
    const dot = domain.lastIndexOf(".");
    const tld = dot >= 0 ? domain.slice(dot + 1) : "";
    const localHead = local[0] ?? "*";
    const domainHead = domain[0] ?? "*";

    return tld
      ? `${localHead}***@${domainHead}***.${tld}`
      : `${localHead}***@${domainHead}***`; // dominio sin punto (p.ej. "localhost")
  }

  /** Enmascara dejando pocos dígitos y SIEMPRE parte oculta. 8 dígitos ya NO se exponen enteros. */
  static maskPhone(phone: string): string {
    const digits = phone.replace(/\D/g, "");
    const keep = PHONE_KEEP_START + PHONE_KEEP_END;
    if (digits.length < keep + PHONE_MIN_MASKED) return EMAIL_MASK; // muy corto: enmascarar entero
    const start = digits.slice(0, PHONE_KEEP_START);
    const end = digits.slice(-PHONE_KEEP_END);
    const masked = "*".repeat(digits.length - keep);
    return `${start}${masked}${end}`; // "12345678" → "12****78"
  }

  // Tokens cortos: SOLO match exacto (así "shipping" no matchea "pin", "monkey" no matchea "key", …)
  private static readonly SECRET_EXACT = new Set([
    "pin",
    "key",
    "cvv",
    "cvn",
    "otp",
  ]);

  // Tokens largos: match por inclusión sobre la clave normalizada (lowercase + sin separadores).
  // Captura Authorization, client_secret, apiKey, x-api-key, refresh_token, accessToken, privateKey, …
  private static readonly SECRET_SUBSTRINGS = [
    "password",
    "passwd",
    "secret",
    "token",
    "authorization",
    "apikey",
    "credential",
    "privatekey",
    "accesskey",
  ];

  private static normalizeKey(key: string): string {
    return key.toLowerCase().replace(/[^a-z0-9]/g, "");
  }

  /** True si la clave (en cualquier casing/formato) corresponde a un secreto. */
  private static isSecretKey(key: string): boolean {
    const norm = this.normalizeKey(key);
    if (this.SECRET_EXACT.has(norm)) return true;
    return this.SECRET_SUBSTRINGS.some((s) => norm.includes(s));
  }

  private static isEmailKey(key: string): boolean {
    return this.normalizeKey(key) === "email";
  }
  private static isPhoneKey(key: string): boolean {
    return ["phone", "telefono", "mobile", "celular", "movil"].includes(
      this.normalizeKey(key),
    );
  }
  private static isPanKey(key: string): boolean {
    return ["number", "pan", "cardnumber", "card"].includes(
      this.normalizeKey(key),
    );
  }

  /**
   * Elimina secretos y enmascara PII/PAN de forma recursiva.
   * - Arrays: se preservan como arrays (antes se corrompían a objeto por typeof [] === 'object').
   * - Campos PII no-string: se dejan pasar en vez de crashear (un `number` numérico no es un PAN).
   */
  static sanitize(value: unknown): unknown {
    if (Array.isArray(value)) return value.map((v) => this.sanitize(v));
    if (value instanceof Date) return value;
    if (value === null || typeof value !== "object") return value;

    const out: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(value as Record<string, unknown>)) {
      if (this.isSecretKey(k)) continue; // secretos: se ELIMINAN (no se enmascaran)

      if (typeof v === "string" && this.isEmailKey(k)) {
        out[k] = this.maskEmail(v);
      } else if (typeof v === "string" && this.isPhoneKey(k)) {
        out[k] = this.maskPhone(v);
      } else if (typeof v === "string" && this.isPanKey(k)) {
        out[k] = maskCardNumber(v); // PAN → BIN(6) + últimos 4
      } else {
        out[k] = this.sanitize(v); // recursión (con la guarda de tipo, ningún .replace revienta)
      }
    }
    return out;
  }

  /** @deprecated Usar sanitize(). Alias temporal para no romper llamadas existentes. */
  static sanitizeObject(obj: unknown): unknown {
    return this.sanitize(obj);
  }
}
```

> Decisión de seguridad: el match por inclusión **sobre-enmascara** antes que dejar pasar un secreto (un `author` o `publicKey` puede quedar redactado). Es el tradeoff correcto para un helper anti-PII: un falso positivo cuesta un log menos legible; un falso negativo filtra credenciales. Si prefieres dejar rastro en vez de borrar la clave, cambia `continue` por `out[k] = "[REDACTED]"`.

Uso en el borde (antes de loguear o responder):

```typescript
Logger.getInstance().info(
  "Recarga recibida",
  LogSanitizer.sanitize(payload),
);
Logger.getInstance().info("Tarjeta", { pan: maskCardNumber(request.number) }); // 411111******1111
```

Reglas:

- **PAN**: solo BIN (6) + últimos 4; el resto `*`. Nunca el PAN completo en logs, respuestas, auditoría ni DB en claro.
- **Secretos y CVV/CVN**: se **eliminan**, no se enmascaran (no deben existir en logs ni almacenarse).
- Enmascarar SIEMPRE en el borde: antes de cada log/respuesta/mensaje de auditoría (conecta con 5.10 logging).
- Umbrales y longitudes (BIN 6, últimos 4, `PHONE_KEEP_*`) en constantes (ver 1.6); nada de números mágicos.
- El match de secretos es **case-insensitive** y por clave normalizada: cubre `Authorization`, `client_secret`, `apiKey`, `x-api-key`, etc. No compares claves por igualdad exacta.
- `sanitize` NO asume tipos: enmascara solo campos PII que sean `string` y preserva arrays; un campo numérico llamado `number` no revienta.
- Al construir requests a proveedores (p.ej. CyberSource) se loguea la versión enmascarada (`'****' + number.slice(-4)` o `maskCardNumber`), nunca el dato crudo.

### 5.10 Auditoría por Defecto (`@wallytech/sdk-audit`)

**Regla: toda Lambda implementa la librería de auditoría `@wallytech/sdk-audit` por defecto.** Solo se omite si el requerimiento del servicio indica **explícitamente** que no debe auditar. El tracker se crea al inicio del handler (tras ligar el Logger) y registra el desenlace: `success` en el camino feliz y `error` en el `catch`.

```typescript
// index.ts (patrón Wally — ms-list-tokenization)
import { Audit } from "@wallytech/sdk-audit";
import { APIGatewayProxyHandler } from "aws-lambda";

export const handler: APIGatewayProxyHandler = async (event, context) => {
  Logger.setInstance(context);

  // Tracker de auditoría: se crea SIEMPRE, antes del try
  const auditTracker = await Audit.createTracker(event as any, context, {
    action: context.functionName,
  });

  try {
    const result = await controller.handle(event); // o el use case correspondiente
    await auditTracker.success(result); // desenlace OK
    return result;
  } catch (error: any) {
    const statusCode =
      error?.statusCode ?? HTTP_STATUS_CODES.INTERNAL_SERVER_ERROR;
    await auditTracker.error(statusCode, error); // desenlace con error
    return new SystemException(ERROR_MESSAGES.INTERNAL_ERROR).toResponse();
  }
};
```

Reglas:

- Crear el tracker con `Audit.createTracker(event, context, { action: context.functionName })` al inicio del handler, **antes** del `try`.
- Registrar el resultado exactamente una vez: `auditTracker.success(payload)` en éxito y `auditTracker.error(statusCode, error)` en el `catch` (la firma de `error` puede variar por versión del SDK; en algunos servicios es `error(error)`).
- El `action` por defecto es `context.functionName`; sobrescribir solo si el flujo lo requiere.
- Combinar con 5.9: los payloads auditados también se sanitizan/enmascaran (no auditar PAN completo, CVV ni secretos).
- Warm-up: si el servicio maneja peticiones de calentamiento, responder antes de crear el tracker (no se audita el warm-up).
- **Excepción**: la auditoría solo se omite si el requerimiento del servicio lo dice explícitamente.
- La url debe venir como una variable de entorno configurada en cdk en el archivo cdk/config/parameters.ts debe existir la key auditURL: `https://wally-billetera.${env}.wally.tech/audit/v1/save` la cual se debera pasar en la lambda como una variable de entorno llamada AUDIT_SERVICE_URL

---

## 6. Testing

### 6.1 Pirámide de Tests

**Todos los tests son unitarios y con mocks: no hay tests de integración contra infraestructura real** (nada de DynamoDB, Redis o APIs externas reales). Los **adaptadores** (repositorios/servicios) se prueban como **tests unitarios mockeando el SDK o el cliente HTTP** (`aws-sdk-client-mock`, mock de `fetch`/`axios`), nunca conectándose a la infraestructura. Los **tests de dominio** puro son **opcionales/saltables** (su lógica ya se ejercita vía use cases / command handlers, que dependen de mocks). El foco está en **use cases / command handlers** y en **E2E de Lambda**.

```
        ╱╲
       ╱ E2E ╲                 ← handler completo, SDK AWS mockeado (foco)
      ╱────────╲
     ╱Adaptadores╲             ← repos/servicios con SDK y HTTP MOCKEADOS (no infra real)
    ╱──────────────╲
   ╱ Use Cases / App ╲         ← command handlers / casos de uso con puertos fake (foco)
  ╱────────────────────╲
 ╱ Dominio (opcional)    ╲     ← lógica pura; saltable si ya se cubre vía use cases
╱────────────────────────╲
```

Regla clave: los adaptadores se testean **mockeando sus dependencias externas** (SDK / cliente HTTP), no contra DB/Redis/APIs reales.

### 6.2 Tests de Dominio (opcionales)

Lógica de negocio pura, sin IO. **Saltables**: como dependen de fixtures/mocks para armar entidades y su comportamiento ya se ejercita desde el use case/command handler correspondiente, sólo se escriben cuando la regla no queda cubierta arriba y aporta valor real.

```typescript
test("order marks as authorized correctly", () => {
  const order = Order.create({ id: "1", amountCents: 5000 });
  const authorized = order.markAuthorized("auth_123");
  expect(authorized.status).toBe("authorized");
  expect(authorized.authorizationId).toBe("auth_123");
});
```

### 6.3 Tests de Use Cases / Command Handlers (foco principal)

Orquestación con fakes/stubs de los puertos outbound. Es la capa con mayor retorno y donde se concentra el esfuerzo.

```typescript
class FakeOrderRepository implements OrderRepositoryPort {
  private orders = new Map<string, Order>();
  async save(order: Order): Promise<void> {
    this.orders.set(order.id, order);
  }
  async findById(id: string): Promise<Order | null> {
    return this.orders.get(id) ?? null;
  }
}

test("creates order and authorizes payment", async () => {
  const orderRepo = new FakeOrderRepository();
  const paymentGateway: PaymentGatewayPort = {
    authorize: async () => ({ authorizationId: "auth_123" }),
  };
  const useCase = new CreateOrderUseCase(orderRepo, paymentGateway);

  const result = await useCase.execute({ orderId: "1", amountCents: 5000 });

  expect(result.authorizationId).toBe("auth_123");
  expect((await orderRepo.findById("1"))?.status).toBe("authorized");
});
```

Para hexagonal + commands se testea cada `CommandHandler` inyectando un puerto fake, igual que un use case:

```typescript
test("PaymentCyberSourceCommandHandler lanza si el pago no queda AUTHORIZED", async () => {
  const paymentService: IPaymentService = {
    paymentCall: async () => ({
      status: "DECLINED",
      processorInformation: { responseCode: "05" },
    }),
  };
  const handler = new PaymentCyberSourceCommandHandler(paymentService);
  await expect(handler.handle(command)).rejects.toBeInstanceOf(SystemException);
});
```

### 6.4 Tests de Adaptadores (unitarios, mockeados)

Los adaptadores (repositorios Dynamo, servicios HTTP/SDK, wrappers de secretos) **sí** se testean, pero como **tests unitarios con las dependencias externas mockeadas**, nunca contra infraestructura real (DB, Redis, APIs externas). Para el AWS SDK v3 se usa `aws-sdk-client-mock`; para HTTP se mockea `fetch`/`axios`.

Adaptador de DynamoDB con `aws-sdk-client-mock`:

```typescript
import { mockClient } from "aws-sdk-client-mock";
import { DynamoDBDocumentClient, GetCommand } from "@aws-sdk/lib-dynamodb";
import { DynamoTransactionRepository } from "../../src/adapters/repository/DynamoTransactionRepository";

const ddbMock = mockClient(DynamoDBDocumentClient);
beforeEach(() => ddbMock.reset());

test("findById mapea el item de Dynamo a modelo de dominio", async () => {
  ddbMock
    .on(GetCommand)
    .resolves({ Item: { id: "1", amountCents: 5000, status: "authorized" } });

  const repo = new DynamoTransactionRepository("transactions-table");
  const tx = await repo.findById("1");

  expect(tx?.id).toBe("1");
  expect(ddbMock.commandCalls(GetCommand)).toHaveLength(1); // sin tocar Dynamo real
});
```

Adaptador HTTP con `fetch` mockeado:

```typescript
test("CatalogAdapter lanza BusinessError ante HTTP no-ok", async () => {
  global.fetch = jest.fn().mockResolvedValue({
    ok: false,
    status: 502,
    text: async () => "bad gateway",
  } as any);

  const adapter = new CatalogAdapter("https://catalog.local");
  await expect(adapter.fetchCardStatusList()).rejects.toBeInstanceOf(
    BusinessError,
  );
});
```

Reglas:

- Mockear el borde externo (SDK / cliente HTTP), no la infraestructura: los tests corren sin red ni contenedores.
- Verificar tanto el mapeo (item/DTO → modelo de dominio) como el manejo de error (HTTP no-ok, fallo del SDK, timeouts).
- Nunca apuntar a DB/Redis/APIs reales en tests unitarios; el flujo completo se cubre en 6.5.

### 6.5 Tests E2E de Lambdas

Pruebas que ejercitan el handler Lambda completo desde el evento de entrada hasta la respuesta, validando las interacciones con servicios AWS mediante mocks del SDK (o LocalStack/SST para escenarios más realistas).

```typescript
import type { Context } from "aws-lambda";
import { mockClient } from "aws-sdk-client-mock";
import {
  DynamoDBDocumentClient,
  PutCommand,
  GetCommand,
} from "@aws-sdk/lib-dynamodb";

// El handler audita SIEMPRE (ver 5.10): mockear para que sea no-op en E2E (no pega a AUDIT_SERVICE_URL).
jest.mock("@wallytech/sdk-audit", () => ({
  Audit: {
    createTracker: jest
      .fn()
      .mockResolvedValue({ success: jest.fn(), error: jest.fn() }),
  },
}));

import { handler } from "./index"; // importar DESPUÉS de jest.mock

const ddbMock = mockClient(DynamoDBDocumentClient);
beforeEach(() => ddbMock.reset());

// Context mínimo válido: el handler lee context.functionName (Logger.setInstance + Audit).
// Sin esto, el handler documentado revienta en Logger.setInstance(context).
const fakeContext = (overrides: Partial<Context> = {}): Context => ({
  callbackWaitsForEmptyEventLoop: false,
  functionName: "ms-orders-test",
  functionVersion: "$LATEST",
  invokedFunctionArn:
    "arn:aws:lambda:us-east-1:000000000000:function:ms-orders-test",
  memoryLimitInMB: "256",
  awsRequestId: "test-request-id",
  logGroupName: "/aws/lambda/ms-orders-test",
  logStreamName: "test-stream",
  getRemainingTimeInMillis: () => 30_000,
  done: () => undefined,
  fail: () => undefined,
  succeed: () => undefined,
  ...overrides,
});

const invoke = (event: unknown) =>
  handler(event as any, fakeContext(), () => undefined) as Promise<any>;

test("lambda creates order and persists to DynamoDB", async () => {
  ddbMock.on(PutCommand).resolves({});

  const event = {
    httpMethod: "POST",
    path: "/orders",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ orderId: "1", amountCents: 5000 }),
  };

  const response = await invoke(event);

  expect(response.statusCode).toBe(201);
  const body = JSON.parse(response.body);
  expect(body.success).toBe(true); // envelope ApiSuccess (ver 5.1)
  expect(body.data).toBeDefined();

  const putCalls = ddbMock.calls();
  expect(putCalls).toHaveLength(1);
  expect(putCalls[0].args[0].input).toMatchObject({
    TableName: expect.any(String),
    Item: { id: "1", amountCents: 5000 },
  });
});

test("lambda returns 400 on invalid input", async () => {
  const event = {
    httpMethod: "POST",
    path: "/orders",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({}), // faltan campos requeridos
  };

  const response = await invoke(event);

  // Envelope ApiError (ver 5.1): asertar sobre code/message, NO sobre body.error (que es { detail }).
  expect(response.statusCode).toBe(400);
  const body = JSON.parse(response.body);
  expect(body.code).toBe(ERROR_CODES.VALIDATION); // p.ej. 'VALIDATION_ERROR' (InvalidDataException.code)
  expect(body.message).toEqual(expect.any(String));
  expect(typeof body.error).toBe("object");
});

test("lambda handles DynamoDB failure gracefully", async () => {
  ddbMock.on(PutCommand).rejects(new Error("Service unavailable"));

  const event = {
    httpMethod: "POST",
    path: "/orders",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ orderId: "1", amountCents: 5000 }),
  };

  const response = await invoke(event);

  expect(response.statusCode).toBe(500);
  const body = JSON.parse(response.body);
  expect(body.code).toBe(ERROR_CODES.INTERNAL); // 'INTERNAL_ERROR' (SystemException)
});

test("lambda handles cold start and timeout scenarios", async () => {
  // Cold start: la primera invocación debe funcionar sin estado previo
  ddbMock.on(PutCommand).resolves({});

  const event = {
    httpMethod: "POST",
    path: "/orders",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ orderId: "1", amountCents: 5000 }),
  };

  const coldResponse = await invoke(event);
  expect(coldResponse.statusCode).toBe(201);

  const warmResponse = await invoke(event); // segunda invocación (warm)
  expect(warmResponse.statusCode).toBe(201);
});

test("lambda interacts with multiple AWS services (SQS + DynamoDB)", async () => {
  // Probar handler que escribe en DynamoDB y encola un mensaje en SQS
  // Usar mocks individuales para cada servicio
});
```

> `ERROR_CODES.*` son las constantes de código de tus excepciones (`InvalidDataException`, `SystemException`, …), no strings sueltos. Los asserts van sobre `code`/`message` porque `body.error` es el objeto `{ detail }` del envelope (ver 5.1); asertar `body.error === 'Validation failed'` es lo que ponía los tests en rojo al copiar el handler real.

**Prácticas recomendadas para E2E de Lambdas:**

- Usar `aws-sdk-client-mock` para mockear SDK v3 sin levantar infraestructura real
- Para entornos más realistas: LocalStack + Jest globalSetup
- Probar el handler de punta a punta: `(event, context) → handler → response`. El `context` es obligatorio (Logger/Audit lo leen); mockear `@wallytech/sdk-audit` para no auditar de verdad.
- Validar: statusCode, body, headers, calls a servicios mockeados
- Cubrir: input válido, input inválido, error de servicio AWS, cold start, timeouts

---

## 7. Anti-patrones y Code Smells

### 7.1 Funciones Largas

```typescript
// ✗ MAL: Función > 50 líneas
function processOrder() {
  /* 100 líneas */
}

// ✓ BIEN: Dividir en funciones más pequeñas
function processOrder() {
  const validated = validateOrder();
  const transformed = transformOrder(validated);
  return saveOrder(transformed);
}
```

### 7.2 Anidamiento Profundo

```typescript
// ✗ MAL: 5+ niveles de anidamiento
if (user) {
  if (user.isAdmin) {
    if (order) {
      if (order.isActive) {
        /* hacer algo */
      }
    }
  }
}

// ✓ BIEN: Retornos tempranos
if (!user) return;
if (!user.isAdmin) return;
if (!order) return;
if (!order.isActive) return;
/* hacer algo */
```

### 7.3 Números Mágicos

```typescript
// ✗ MAL
if (retryCount > 3) {
}
setTimeout(callback, 500);

// ✓ BIEN
const MAX_RETRIES = 3;
const DEBOUNCE_DELAY_MS = 500;
if (retryCount > MAX_RETRIES) {
}
setTimeout(callback, DEBOUNCE_DELAY_MS);
```

### 7.4 Acoplamiento por Arquitectura

Anti-patrones de acoplamiento específicos de cada arquitectura de Wally (además de los transversales de 4.5).

**Layer + Repository (`ms-registry`):**

- `useCase` saltándose la capa de `service` y hablando HTTP/DB directamente.
- `service` que instancia sus `adapters` con `new` en vez de recibirlos inyectados.
- Modelos que viajan como `any` entre capas (rompe la frontera de tipos).
- Lógica de negocio dentro de un `adapter` (debe ser sólo traducción de I/O).

**Clean + Repository (`ms-login`):**

- El caso de uso importando el SDK concreto (`CognitoIdentityProviderClient`) en vez de `IAuthProvider`/`ISecretsProvider`.
- `interfaces/` con una sola implementación 1:1 que no aporta inversión real de dependencia.
- Persistencia mezclada en el use case en vez de en `repository/` / `adapters/`.
- DTOs de entrada sin validar antes del use case.

**Hexagonal clásica (`ms-write-contracts`):**

- Dominio importando ORM/SDK: `import { PrismaClient }` o `S3Client` dentro de una entidad.
- Use case leyendo de `req`/`res` en vez de un DTO (`WriteContractInput`).
- Retornar filas/`Item` de DB directamente desde el caso de uso.
- Service locator oculto: `db = getDb()` dentro del use case en vez de inyectar el puerto.
- Adaptadores acoplados entre sí (un adapter outbound llamando a otro).

**Hexagonal + Commands (`ms-recharge-confirmation`):**

- `Command` con acceso a infraestructura (llamando a DynamoDB/HTTP en su `create`).
- `CommandHandler` orquestando varios comandos (la orquestación es del `entrypoint`/controller).
- Commands mutables o creados sin su fábrica `create()` que garantiza invariantes.
- Puertos (`domain/ports`) que devuelven tipos del SDK en vez de modelos de dominio.
- Un handler reutilizado para dos operaciones en vez de un comando por operación.

---

## 8. Playbook de Migración a las Arquitecturas de Wally

Migrar un microservicio legacy o "framework-heavy" hacia una de las cuatro arquitecturas objetivo (sección 4) **sin reescrituras big-bang**, endpoint por endpoint (Strangler Fig adaptado a Lambdas). El `index.ts` (handler) se mantiene estable mientras su interior se reordena.

### 8.1 Pasos

1. **Elegir la arquitectura destino** según el servicio (ver tabla de la sección 4): CRUD/integración → layer; reglas + varios proveedores → clean; dominio rico → hexagonal clásica; flujo multi-paso → hexagonal + commands.
2. **Elegir un vertical slice** (un endpoint/handler) de alta rotación o alta fricción.
3. **Fijar el boundary**: definir el DTO/`Command` de entrada y el tipo de salida explícitos (sin `req`/`res`).
4. **Introducir puertos**: envolver cada llamada a infraestructura existente (Dynamo, HTTP, secretos) detrás de una interfaz (`domain/ports` o `interfaces/`) implementada por un adaptador.
5. **Mover la orquestación** desde el handler/servicio legacy hacia el use case o los command handlers.
6. **Centralizar el wiring** en el composition root (composition freeze): un `index.ts` o un módulo dedicado (`utils/container.ts`, `composition/`) que instancia y arma el grafo una sola vez; las dependencias dejan de filtrarse al dominio.
7. **Cubrir el nuevo boundary con tests**: use cases/command handlers con puertos fake + E2E de la Lambda con SDK mockeado (adaptadores mockeados, sin infra real; ver sección 6).
8. **Correr la verificación final** (sección 12) antes de cada commit.
9. **Repetir slice por slice**, manteniendo el handler estable y el comportamiento observable.

### 8.2 Reglas

- **Strangler, no big-bang**: el `index.ts` sigue siendo el mismo handler; se migra un caso de uso a la vez.
- **Facade first**: envolver el servicio/SDK legacy detrás de un puerto antes de reescribir su interior.
- **Preservar comportamiento**: characterization tests / E2E antes de tocar la lógica.
- **Slice selection**: priorizar flujos de alto tráfico y bajo radio de explosión primero.
- **Rollback por slice**: mantener el camino viejo hasta verificar el nuevo en el entorno (`sb` → prod).
- **Infra como código**: los cambios de recursos acompañan al slice en el CDK (sección 9), parametrizados en `parameters.ts`.

### 8.3 Caso de Referencia: `ms-physical-request` (layer + container)

`WA0002-Wallet-Cards-Management/ms-physical-request` es un servicio **layer + repository** maduro (muchas integraciones) que corrobora el playbook y muestra la forma objetivo de una migración:

- **Composition root dedicado** (`utils/container.ts`): instancia providers, facades, servicios, repositorios, el use case y el adapter **una sola vez** y los exporta; el `index.ts` solo los consume. Confirma el paso 6 — el composition root puede ser un `container.ts`, no forzosamente el `index.ts`.
- **Boundary por facades + adapter**: el `index.ts` valida en cadena con facades (`environment` → `headers` → `authorizer` → `identity` → modelo de dominio) usando `class-validator` / `plainToInstance`, y luego delega en `adapter.adaptee(...)`, que envuelve al `useCase`. Es "Facade first" + "boundary con DTO explícito" (pasos 2-3) aplicados.
- **Providers como puertos de infra**: `dynamodbProvider`, `secretsManagerProvider`, `environmentProvider`, `auditProvider` encapsulan la infraestructura tras interfaces (`interfaces/I...Impl`) inyectadas por constructor (paso 4).
- **Orquestación en el use case**: `RequestPhysicalCardUseCase` recibe todos los servicios/repositorios por constructor y coordina el flujo (paso 5).
- **Errores normalizados en el borde** con un pipeline de filtros (Chain of Responsibility; ver 3.4 y `references/design-patterns.md`): el `catch` del handler delega en `FilterManager.manage(error)`, que recorre `InfrastructureFilterError → BusinessFilterError → TypeFilterError → UncontrolledFilterError` y además **audita** el desenlace. Es el mecanismo concreto para "preservar comportamiento" (regla 8.2).
- **Cross-cutting alineado con el skill**: auditoría por defecto (`auditProvider`, ver 5.10), logging Powertools + X-Ray (5.8), ofuscación (`sanitizeCardData` / `sanitizeError`, ver 5.9), validación con `class-validator` (2.4.4) y empaquetado con webpack (sección 11).

Resultado de la corroboración: el playbook aplica sin cambios de fondo. Las dos precisiones que aporta este caso son que **el composition root puede vivir en un módulo `container.ts`** (no solo en `index.ts`) y que el **pipeline de filtros de error** (Chain of Responsibility) es la técnica recomendada para mapear/normalizar y auditar errores en el borde durante y después de la migración.

---

## 9. Infraestructura como Código (AWS CDK)

La infraestructura de cada componente Wally vive en su carpeta `cdk/` (TypeScript, AWS CDK v2). Un **stack base** compone servicios; cada servicio ("feature") se organiza como una tríada de constructs: **Roles → Lambda → Api**. La configuración por entorno se centraliza en `config/parameters.ts` (constantes: tablas, URLs, ARNs, capas, throttling), evitando magic numbers (1.6).

### 9.1 Estructura de carpetas

```
cdk/
├─ index.ts                      # Stack base: instancia BaseApi, Dynamo y cada feature (Roles→Lambda→Api)
├─ config/
│  └─ parameters.ts              # Parámetros por entorno (tablas, URLs, ARNs, layers, throttling)
├─ interfaces/
│  └─ IBaseStackProps.ts         # Tipado de props del stack y de IEnvParameters
├─ services/
│  ├─ apis.ts                    # BaseApi: RestApi + dominio + RequestValidator + Authorizer
│  ├─ dynamo.ts                  # Tablas DynamoDB
│  └─ <feature>/                 # Una carpeta por endpoint/feature
│     ├─ <Feature>Roles.ts       # IAM roles/políticas de la Lambda
│     ├─ <Feature>Lambda.ts      # Function (runtime, env, layers, tracing)
│     └─ <Feature>Api.ts         # Método(s) del API Gateway + integración + authorizer
├─ resources/utils.ts
├─ cdk.json  ·  package.json  ·  azure-pipelines.yml  ·  *.sh (deploy)
```

### 9.2 Convenciones

- **Stack base como orquestador** (`index.ts`): crea `DynamoDBService`, `BaseApi` y, por cada feature, en orden, `Roles` → `Lambda` → `Api`. Las dependencias entre features (p.ej. reutilizar un `resource`) se resuelven por orden de instanciación.
- **Parámetros por entorno** (`parameters.ts`): función `getParameters(env)` que devuelve `IEnvParameters`. Todo valor específico de entorno (nombres de tabla, dominios, ARNs de authorizer, `powerToolsLayer`, throttling) vive aquí. Nombres siguen `WA000X-<Componente>-<env>-...`.
- **Naming**: recursos prefijados con `${stack.stackName}` para trazabilidad y evitar colisiones.
- **Authorizer central** (5.6): se define una vez en `BaseApi` y cada `<Feature>Api` lo reutiliza con `authorizationType: CUSTOM`.
- **Throttling parametrizado** (5.7): `throttlingRateLimit`/`throttlingBurstLimit` desde `parameters.ts`.
- **Powertools layer** (5.8): se adjunta a cada Lambda vía `parameters.powerToolsLayer`; `tracing: Tracing.ACTIVE` para X-Ray.
- **Tags obligatorios** en el stack (`project-id`, `component-name`, `cost-center`, `environment`, ...).
- **Logging en cloudwatch** TODOS los apigateways y servicios adyacentes como lambdas, ec2, fargates, etc. tienen que tener logs en cloudwatch.

### 9.3 Ejemplo — tríada de un feature

```typescript
// services/recharge-confirmation/RechargeConfirmationLambda.ts
this.rechargeConfirmationLambda = new LambdaFunction(
  this.stack,
  `${stack.stackName}-recharge-confirmation-Lda`,
  {
    functionName: `${stack.stackName}-recharge-confirmation-Lda`,
    runtime: Runtime.NODEJS_22_X, // alinear con el resto de Wally; verificar que el runtime esté GA en la región antes de subir de versión
    handler: "dist/src/index.handler",
    timeout: Duration.seconds(30),
    role: this.stack.rechargeConfirmationRoles.rechargeConfirmation,
    tracing: Tracing.ACTIVE, // X-Ray (Powertools tracer)
    environment: {
      // nombres de tabla/URLs desde parameters.ts
      TRANSACTIONS_TABLE_NAME: stack.dynamoDBService.rechargesTable.tableName,
      CYBERSOURCE_SECRET_ARN:
        stack.props?.parameters.cybersourceSecretName ?? "",
      CONFIG_TABLE_NAME: stack.props?.parameters.configTable ?? "",
    },
    layers: [
      LayerVersion.fromLayerVersionArn(
        this.stack,
        `${stack.stackName}-Layer`,
        `arn:aws:lambda:${this.stack.region}:${this.stack.props?.parameters.powerToolsLayer}`,
      ),
    ],
  },
);
```

```typescript
// index.ts — el stack compone las tríadas en orden
this.rechargeConfirmationRoles = new RechargeConfirmationRoles(this);
this.rechargeConfirmationLambda = new RechargeConfirmationLambda(this);
this.rechargeConfirmationApi = new RechargeConfirmationApi(this);
```

---

## 10. Gestión de Paquetes (pnpm)

El gestor de paquetes de Wally es **pnpm** (no `npm` ni `yarn`). Cada servicio incluye `pnpm-lock.yaml` y `pnpm-workspace.yaml`, y el bundle de webpack incluso resuelve desde `.pnpm/node_modules`.

**Versionar los archivos de pnpm.** El `.gitignore` debe estar configurado para que los archivos de pnpm **queden versionados** (no ignorados): `pnpm-lock.yaml` y `pnpm-workspace.yaml` se commitean siempre — el lockfile garantiza instalaciones reproducibles y builds deterministas. Lo único que se ignora es lo generado (`node_modules`, `dist`, coverage, el store local de pnpm).

```gitignore
# .gitignore — dependencias y artefactos generados (IGNORADOS)
node_modules/
dist/
coverage/
.pnpm-store/

# NO ignorar — DEBEN versionarse:
#   pnpm-lock.yaml
#   pnpm-workspace.yaml
```

Comandos (todo se ejecuta con pnpm):

```bash
pnpm install                    # instala según el lockfile
pnpm install --frozen-lockfile  # CI: falla si el lockfile no coincide (build reproducible)           # agrega dependencia y ACTUALIZA el lockfile (commitearlo)
pnpm run build                  # = webpack (sección 11)
pnpm test                       # = jest
pnpm audit --fix "update"       # auditoría de vulnerabilidades
```

Reglas:

- No mezclar gestores: nada de `package-lock.json` (npm) ni `yarn.lock`; el único lockfile es `pnpm-lock.yaml`.
- Todo cambio de dependencias regenera `pnpm-lock.yaml`: **commitear el lockfile** en el mismo PR/commit.
- En CI/pipeline usar `pnpm install --frozen-lockfile` para builds reproducibles.
- Recomendado fijar la versión con `"packageManager": "pnpm@<versión>"` en `package.json` (Corepack) para que todos usen la misma.
- Todos los scripts (`build`, `test`, `audit` y la verificación final de la sección 12) se ejecutan con `pnpm`, nunca con `npm`.
- Tendras máximo 3 iteraciones para solventar todos los problemas.

---

## 11. Empaquetado con Webpack (bundling)

Cada microservicio se empaqueta con **webpack** antes de desplegar. El archivo de configuración **debe llamarse `webpack.config.js`** (en la raíz del servicio), sí o sí: es el nombre que webpack detecta por convención y el que espera el script `build`; no usar otros nombres ni extensiones (`.cjs`, `.ts`, `webpack.prod.js`, etc.). El bundle resultante **debe minimizarse** (`optimization.minimize: true`) para reducir el tamaño del artefacto y el cold start de la Lambda.

Script en `package.json`:

```json
{
  "scripts": {
    "build": "webpack --mode production",
    "build:dev": "webpack --mode development"
  }
}
```

Configuración base (`webpack.config.js`):

```javascript
const path = require("path");

/**
 * Bundle de la Lambda con webpack.
 * - target 'node': se ejecuta en el runtime de Lambda.
 * - AWS SDK marcado como external: ya viene en el runtime → bundle más liviano.
 * - Salida CommonJS en dist/, con el handler exportado.
 * - optimization.minimize: true → bundle minificado (obligatorio).
 */
module.exports = {
  entry: "./src/index.ts",
  target: "node",
  mode: "production",
  devtool: "source-map",
  externals: [
    /^@aws-sdk\//, // AWS SDK v3 lo provee el runtime de Lambda
    "aws-sdk",
  ],
  module: {
    rules: [
      {
        test: /\.ts$/,
        use: [
          {
            loader: "ts-loader",
            options: { configFile: "tsconfig.build.json" },
          },
        ],
        exclude: /node_modules/,
      },
    ],
  },
  resolve: {
    extensions: [".ts", ".js"],
  },
  output: {
    path: path.resolve(__dirname, "dist"),
    filename: "index.js",
    libraryTarget: "commonjs2",
    clean: true,
  },
  optimization: {
    minimize: true, // OBLIGATORIO: minifica el bundle
  },
};
```

Puntos clave (obligatorios):

- **Nombre del archivo**: `webpack.config.js`, sí o sí, en la raíz del servicio.
- **`optimization.minimize: true`**: el bundle siempre va minificado.
- `target: 'node'` y `mode: 'production'`.
- `libraryTarget: 'commonjs2'` con `output.filename: 'index.js'`, para que el handler quede en el `dist/` al que apunta el CDK.
- **Externals**: no empaquetar lo que el runtime ya trae (`@aws-sdk/*`, `aws-sdk`); reduce tamaño y cold start. La capa de Powertools también viaja como layer, no en el bundle.
- Excluir `node_modules` y `test` del `ts-loader`; compilar con `tsconfig.build.json`.

Coherencia con el `output.path`: el `handler` del CDK debe apuntar al bundle generado. Si `output.path` es `dist`, el CDK usa `handler: 'dist/index.handler'`; si es `dist/src`, `handler: 'dist/src/index.handler'` (ver 9.3).

Dependencias problemáticas: cuando una librería no resuelve bien sus imports (p.ej. `cybersource-rest-client`), se añade un plugin de resolución y `resolve.alias`/`modules` **dentro del mismo `webpack.config.js`** (ver `ms-recharge-confirmation`), sin cambiar el nombre del archivo ni desactivar la minificación:

```javascript
resolve: {
  extensions: ['.tsx', '.ts', '.js'],
  alias: {
    ApiClient: path.resolve(nodeModules, 'cybersource-rest-client/src/ApiClient.js'),
    model: path.resolve(nodeModules, 'cybersource-rest-client/src/model'),
  },
},
plugins: [new CybersourceResolvePlugin()],
optimization: { minimize: true },
```

---

## 12. Verificación Final (Pre-Commit)

Antes de commitear, correr —en este orden— la verificación final. Si un paso falla, corregir la causa raíz y volver a ejecutar todo desde el inicio hasta que quede en verde. **Este flujo NO hace `git commit`**: el commit lo realiza `wally-pnpm-commit` (que tiene su propia confirmación). La verificación deja el árbol listo; el commit es un paso aparte y gobernado.

### 12.1 Pasos (bloqueantes)

1. **Tests unitarios**: `pnpm test` (use cases/command handlers + E2E de Lambda). Deben pasar todos y respetar el umbral de cobertura del servicio.
2. **Build**: `pnpm run build` (compilación TypeScript `tsc`, sin errores de tipos). Es lo que se despliega (`dist/src/index.handler`).
3. **Auditoría de vulnerabilidades** (solo lectura): `pnpm audit --audit-level high`. Si reporta vulnerabilidades relevantes, **se detiene y decide una persona** (ver 12.2). El gate automático NO corre `--fix`.
4. **Actualizar documentación**: crear/revisar-actualizar la documentación del microservicio (código + `.md` de `docs/`).

### 12.2 Bucle de auto-corrección (con tope y sin auto-parcheo de dependencias)

- Tests y build **sí** se auto-corrigen: arreglar código/tipos/imports y reiniciar el bucle.
- Vulnerabilidades **no** se auto-parchean en silencio: `pnpm audit --fix` cambia dependencias y puede romper tests/build. Es un paso **manual y con confirmación**; tras aplicarlo, reiniciar el bucle.
- **Tope de 3 iteraciones** (coherente con la sección 10). Si a las 3 no queda en verde, parar y escalar en vez de seguir iterando a ciegas.

```
repetir (máx. 3 iteraciones):
  1. pnpm test                     → si falla: arreglar código/test y reiniciar
  2. pnpm run build                → si falla: arreglar tipos/imports y reiniciar
  3. pnpm audit --audit-level high → si falla: DETENERSE; `pnpm audit --fix` es manual/confirmado y reinicia
  4. Actualizar documentación
hasta que (1), (2) y (3) pasen sin errores
→ el commit se hace con wally-pnpm-commit (NO aquí)
```

### 12.3 Ejemplo de gate

```bash
#!/usr/bin/env bash
set -euo pipefail

echo "▶ 1/3 Unit tests"      && pnpm test
echo "▶ 2/3 Build"           && pnpm run build
echo "▶ 3/3 Vulnerabilities" && pnpm audit --audit-level high   # SOLO lectura: nada de --fix aquí

echo "✓ Verificación OK. Actualiza la documentación y commitea con wally-pnpm-commit."
```

Reglas:

- El orden importa: tests → build → auditoría; un fallo temprano evita trabajo posterior.
- El gate es **read-only** en dependencias: `pnpm audit --fix` queda fuera del script, es manual y confirmado (evita mutar dependencias sin supervisión).
- **No** silenciar fallos (`|| true`) ni bajar umbrales para "pasar"; se arregla la causa raíz.
- **No** commitear desde este flujo: el commit (con su confirmación) es responsabilidad de `wally-pnpm-commit`.
- Tras el verde, crear/revisar-actualizar la documentación antes de commitear.

---

## Resumen de Conceptos Clave

| Concepto            | Principio Rector                                                                                                     |
| ------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Código limpio       | Legibilidad > inteligencia, KISS, DRY, YAGNI, sin magic numbers                                                      |
| TypeScript          | Tipos estrictos, inmutabilidad, async paralelo, sin `any`                                                            |
| Patrones GoF        | Soluciones probadas para problemas recurrentes                                                                       |
| Arquitecturas Wally | Layer, Clean, Hexagonal y Hexagonal + Commands; dependencias hacia adentro, DI en el composition root                |
| Backend             | API REST, repositorio, servicio, caché cache-aside (sin Redis por defecto)                                           |
| Auth / Rate limit   | Lambda authorizer y throttling en API Gateway, parametrizados en `parameters.ts`                                     |
| Logging             | AWS Lambda Powertools (logger + tracer) como singletons por contenedor                                               |
| Datos sensibles     | Ofuscar PII; PAN solo BIN (6) + últimos 4; CVV/secretos se eliminan; nunca en logs/respuestas/DB                     |
| Auditoría           | `@wallytech/sdk-audit` por defecto en toda Lambda (success/error), salvo excepción explícita                         |
| Testing             | Todo unitario con mocks (sin infra real): adaptadores mockeados + use cases/command handlers + E2E; dominio opcional |
| Infraestructura     | AWS CDK, tríada Roles→Lambda→Api por feature, config en `parameters.ts`                                              |
| Gestión de paquetes | pnpm; `pnpm-lock.yaml` y `pnpm-workspace.yaml` versionados; scripts con `pnpm`, nunca `npm`/`yarn`                   |
| Empaquetado         | Webpack en `webpack.config.js` (obligatorio), `target: node`, `optimization.minimize: true`, AWS SDK como external   |
| Migración           | Strangler Fig hacia las arquitecturas Wally, slice por slice, sin big-bang                                           |
| Verificación final  | Pre-commit: tests → build → `pnpm audit` (read-only, sin `--fix` en el gate); commit vía `wally-pnpm-commit`         |
