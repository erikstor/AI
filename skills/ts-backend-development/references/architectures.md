# Arquitecturas de Referencia (Wally) — Detalle por arquitectura

> Referencia del skill `ts-backend-development` (sección 4). Consúltala al **implementar o migrar** un servicio.
> La guía rápida de selección "qué arquitectura usar" vive inline en `SKILL.md` §4.
>
> Las cuatro comparten el mismo objetivo (dominio independiente de frameworks, transporte y persistencia) y la
> misma regla: **las dependencias apuntan hacia adentro**. Cambian en cómo organizan capas y orquestan el caso de uso.

## Índice

- 4.1 Layer Architecture + Repository Pattern (`ms-registry`)
- 4.2 Clean Architecture + Repository Pattern (`ms-login`)
- 4.3 Hexagonal Clásica (Ports & Adapters) (`ms-write-contracts`)
- 4.4 Hexagonal + Commands (`ms-recharge-confirmation`)
- 4.5 Anti-patrones comunes a todas

### 4.1 Layer Architecture + Repository Pattern

Capas técnicas horizontales apiladas: `index` → `useCase` → `services` → `adapters`/`repository`. Cada capa sólo conoce la inmediatamente inferior a través de interfaces (`interfaces/`). Es la opción más simple; encaja en servicios CRUD o de integración. Ejemplo: `ms-registry`.

Flujo de una request:

```
index.ts (handler)
  → UseCase (BackofficeUseCase / MobileUseCase)
       → Service (AuthService, CognitoAuthProvider)   [implementa IAuthProvider]
            → Adapter (ClientAdapter, BackofficeAdapter)  [HTTP a otros MS]
```

El wiring vive en el handler:

```typescript
// index.ts (ms-registry) — el use case elige el proveedor y orquesta services + adapters
export const handler = async (event, context) => {
  Logger.setInstance(context);
  const { code, uuid, username, credentials } = JSON.parse(event.body ?? "{}");
  const result =
    code && uuid
      ? await new MobileUseCase().handleMobileRequest(code, uuid)
      : await new BackofficeUseCase().handleWebRequest(username, credentials);
  return result;
};
```

**Anti-patrones (layer):**

- Saltarse una capa: que el `useCase` hable HTTP/DB crudo en vez de pasar por un `service`/`adapter`.
- `service` que instancia sus dependencias con `new` en vez de recibirlas por constructor (dificulta el test).
- Modelos anémicos que viajan como `any` entre capas (rompe 2.6).
- Lógica de negocio dentro de un `adapter` (debe ser sólo traducción de I/O).

### 4.2 Clean Architecture + Repository Pattern

Variante orientada a casos de uso: el `useCase` es el centro y depende de **interfaces** (`interfaces/`), no de implementaciones. Los `adapters` implementan esas interfaces (Cognito, Keycloak, Secrets, SessionStore) y la persistencia vive en `repository/` cuando aplica. Ejemplo: `ms-login`, cuya estructura de referencia es:

```
src/
├─ index.ts
├─ adapters/     # Clases para interactuar con servicios externos
├─ interfaces/   # Definiciones de interfaces (repositorios, adaptadores, etc.)
├─ useCase/      # "Casos de uso" o lógica principal
├─ repository/   # Repositorios (acceso a DB)
├─ models/       # Modelos, esquemas de validación, DTOs
└─ utils/        # Constantes, funciones helpers, manejo de errores, etc.
```

Flujo de una request:

```
index.ts (handler) → LoginUseCase
   → IAuthProvider    ← CognitoAuthAdapter / KeycloakAuthAdapter  (AuthProviderFactory decide cuál)
   → ISecretsProvider ← AwsSecretsProvider
   → SessionStoreAdapter (persistencia de sesión)
```

```typescript
// El use case depende de interfaces; el Factory decide la implementación concreta
const provider: IAuthProvider = AuthProviderFactory.create(type);
const tokens = await new LoginUseCase().execute(
  userName,
  password,
  type,
  grantType,
  meta,
);
```

**Anti-patrones (clean):**

- El caso de uso importando el SDK concreto (`CognitoIdentityProviderClient`) en vez de `IAuthProvider`/`ISecretsProvider`.
- Reglas de negocio dentro de un `adapter` (el adapter sólo traduce hacia el SDK/HTTP).
- Interfaces "de mentira": una única implementación acoplada 1:1 que no aporta inversión de dependencia real.
- DTOs de entrada sin validar antes de llegar al use case.

### 4.3 Hexagonal Clásica (Ports & Adapters)

Mantiene la lógica de negocio independiente de frameworks, transporte y persistencia. El núcleo depende de puertos abstractos (inbound/outbound) y los adaptadores implementan esos puertos en los bordes. Ejemplo: `ms-write-contracts`.

#### Diagrama

```mermaid
flowchart LR
  Client["Client (HTTP/CLI/Queue/Lambda)"] --> InboundAdapter["Inbound Adapter"]
  InboundAdapter -->|"calls"| UseCase["UseCase (Application Layer)"]
  UseCase -->|"uses"| OutboundPort["OutboundPort (Interface)"]
  OutboundAdapter["Outbound Adapter"] -->|"implements"| OutboundPort
  OutboundAdapter --> ExternalSystem["DB/API/Queue/S3"]
  UseCase --> DomainModel["DomainModel"]
```

#### Conceptos clave

- **Domain Model**: Entidades y Value Objects. Sin imports de frameworks, ORMs ni librerías externas.
- **Use Cases (Application Layer)**: Orquestan comportamiento del dominio y pasos del workflow.
- **Inbound Ports**: Contratos que describen lo que la aplicación puede hacer (interfaces de caso de uso).
- **Outbound Ports**: Contratos para dependencias que la aplicación necesita (repositorios, gateways, clock, UUID).
- **Adapters**: Implementaciones de infraestructura y delivery de los puertos (controladores HTTP, repos DB, wrappers de SDK).
- **Composition Root**: Único punto de wiring donde los adaptadores concretos se enlazan a los casos de uso.

La dirección de dependencia siempre es hacia adentro:

```
Adapters → Application/Domain
Application → Port interfaces (inbound/outbound contracts)
Domain → abstracciones solo del dominio (sin dependencias de framework/infra)
Domain → nada externo
```

#### Ejemplo TypeScript

```typescript
// application/ports/outbound/OrderRepositoryPort.ts
export interface OrderRepositoryPort {
  save(order: Order): Promise<void>;
  findById(orderId: string): Promise<Order | null>;
}

// application/use-cases/CreateOrderUseCase.ts
export class CreateOrderUseCase {
  constructor(
    private readonly orderRepository: OrderRepositoryPort,
    private readonly paymentGateway: PaymentGatewayPort,
  ) {}

  async execute(input: CreateOrderInput): Promise<CreateOrderOutput> {
    const order = Order.create({
      id: input.orderId,
      amountCents: input.amountCents,
    });
    const auth = await this.paymentGateway.authorize({
      orderId: order.id,
      amountCents: order.amountCents,
    });
    await this.orderRepository.save(order.markAuthorized(auth.authorizationId));
    return { orderId: order.id, authorizationId: auth.authorizationId };
  }
}
```

```typescript
// composition/contractsContainer.ts — Composition Root (wiring en un único lugar)
export const buildWriteContractUseCase = (deps: { s3: S3Client }) => {
  const repository = new S3ContractRepository(deps.s3);
  const clock = new SystemClock();
  return new WriteContractUseCase(repository, clock);
};
```

El adaptador inbound (`ApiGatewayWriteContractHandler`) traduce el evento HTTP hacia el `WriteContractPort` y mapea el resultado/errores de vuelta al protocolo; el caso de uso permanece agnóstico de HTTP.

**Anti-patrones (hexagonal clásica):**

- Entidades de dominio importando modelos ORM, tipos de framework web o SDKs.
- Casos de uso leyendo directamente de `req`, `res` o metadatos de cola.
- Retornar filas de base de datos directamente desde casos de uso sin mapeo.
- Adaptadores llamándose entre sí directamente en vez de fluir a través de puertos.
- Wiring esparcido por muchos archivos con singletons globales ocultos.

### 4.4 Hexagonal + Commands

Misma separación puerto/adaptador de la hexagonal clásica, pero el caso de uso se descompone en **comandos**: cada operación es un `Command` inmutable (datos ya validados y enriquecidos, a veces construido con una fábrica asíncrona `Command.create(...)`) y un `CommandHandler` que lo ejecuta contra un puerto. El `entrypoint` (controller) construye los comandos y encadena sus handlers. Escala bien cuando un endpoint tiene muchos pasos (obtener config → obtener customer → construir request → pagar → actualizar transacción). Ejemplo: `ms-recharge-confirmation`; referencia conceptual: repo `examples-api-backend/nodejs/hexagonal`.

Estructura: `domain/commands`, `domain/command_handlers`, `domain/ports`, `domain/model`, `adapters/{repository,service}`, `entrypoints/api`, `infra`, `utils`.

Command (objeto inmutable; su fábrica valida/enriquece y garantiza invariantes):

```typescript
export class PaymentCyberSourceCommand {
  private constructor(
    public readonly request: InputRecharge,
    public readonly transaction: Transaction,
    public readonly config: Config,
    public readonly cyberSourceRequestBuilder: ICyberSourceRequest,
  ) {}

  static async create(
    request,
    transaction,
    customer,
    config,
    savedCardRepo,
  ): Promise<PaymentCyberSourceCommand> {
    const builder = new CyberSourceRequestBuilder();
    // ...arma el request con builders y datos ya resueltos (billing, tokens, auth)...
    return new PaymentCyberSourceCommand(
      request,
      transaction,
      config,
      builder.build(),
    );
  }
}
```

Command Handler (ejecuta contra el puerto; no conoce el transporte):

```typescript
export class PaymentCyberSourceCommandHandler {
  constructor(private readonly paymentService: IPaymentService) {}

  async handle(
    command: PaymentCyberSourceCommand,
  ): Promise<CardTokenizationResponse> {
    const response = await this.paymentService.paymentCall(
      command.cyberSourceRequestBuilder,
      command.config,
    );
    if (response.status !== "AUTHORIZED") {
      throw new SystemException(
        getCyberSourceErrorDescription(
          response.processorInformation?.responseCode,
        ),
      );
    }
    return response;
  }
}
```

Composition root (`index.ts`): instancia repos/servicios (adaptadores), crea los handlers inyectando los puertos y se los pasa al controller, que orquesta el flujo:

```typescript
const paymentHandler = new PaymentCyberSourceCommandHandler(
  cyberSourcePaymentService,
);
const getCustomerHandler = new GetCustomerCommandHandler(customerRepository);
const controller = new RechargeController(
  auditService,
  getTransactionHandler,
  paymentHandler,
  getCustomerHandler /* ... */,
);
return controller.handle(event);
```

**Anti-patrones (hexagonal + commands):**

- `Command` con lógica de infraestructura (llamando a DynamoDB/HTTP en su `create`); eso es del handler/adapter.
- `CommandHandler` "gordo" que orquesta varios comandos: la orquestación es del `entrypoint`/controller; el handler ejecuta **un** comando.
- Commands mutables o construidos a mano en el controller sin la fábrica `create()` que garantiza sus invariantes.
- Puertos (`domain/ports`) que devuelven tipos del SDK (p.ej. `Item` de Dynamo) en vez de modelos de dominio.
- Reusar un handler para dos operaciones distintas en vez de un comando por operación.

### 4.5 Anti-patrones comunes a todas

- Dependencias apuntando hacia afuera (dominio importando adaptadores/SDKs/ORM).
- Casos de uso/handlers leyendo `req`/`res` o metadatos de cola en vez de un DTO/Command.
- Retornar filas de DB directamente sin mapear a modelo de dominio.
- Wiring esparcido con singletons globales ocultos en vez de un único composition root.
- Adaptadores llamándose entre sí directamente en vez de fluir por puertos/servicios.

La lista consolidada de acoplamientos por arquitectura está en 7.4.
