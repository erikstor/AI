# Patrones de Diseño (GoF) — Catálogo con ejemplos

> Referencia del skill `ts-backend-development` (sección 3). Consúltala al **implementar** un patrón concreto.
> La guía de selección "qué patrón usar" vive inline en `SKILL.md` §3.4.
>
> Cada patrón incluye: **intención**, **problema que resuelve**, **ejemplo TypeScript** y **caso de uso backend real**.

## Índice

- Creacionales: Factory Method, Builder, Singleton
- Estructurales: Adapter, Decorator, Facade, Proxy
- Comportamiento: Strategy, Observer, Command, Chain of Responsibility, Template Method

### 3.1 Creacionales

#### Factory Method

| Campo         | Descripción                                                                                           |
| ------------- | ----------------------------------------------------------------------------------------------------- |
| **Intención** | Definir una interfaz para crear objetos, pero permitir que las subclases decidan qué clase instanciar |
| **Problema**  | El cliente necesita crear objetos sin conocer la clase concreta                                       |
| **Backend**   | Crear diferentes tipos de notificaciones (email, SMS, push) según el canal del usuario                |

```typescript
interface Notification {
  send(message: string): Promise<void>;
}

class EmailNotification implements Notification {
  async send(message: string): Promise<void> {
    // Enviar email
  }
}

class SMSNotification implements Notification {
  async send(message: string): Promise<void> {
    // Enviar SMS
  }
}

abstract class NotificationFactory {
  abstract createNotification(): Notification;

  async notify(message: string): Promise<void> {
    const notification = this.createNotification();
    await notification.send(message);
  }
}

class EmailNotificationFactory extends NotificationFactory {
  createNotification(): Notification {
    return new EmailNotification();
  }
}
```

#### Builder

| Campo         | Descripción                                                                             |
| ------------- | --------------------------------------------------------------------------------------- |
| **Intención** | Separar la construcción de un objeto complejo (más de 6 atributos) de su representación |
| **Problema**  | Un objeto requiere muchos parámetros opcionales o pasos de construcción                 |
| **Backend**   | Construir consultas SQL dinámicas o filtros de búsqueda                                 |

```typescript
class QueryBuilder<T> {
  private filters: string[] = [];
  private sorts: string[] = [];
  private params: unknown[] = []; // acumula los valores que acompañan a cada placeholder
  private limit?: number;
  private offset?: number;

  where(field: keyof T, operator: string, value: unknown): this {
    this.params.push(value); // guarda el valor…
    // …y usa su posición como placeholder ($1, $2, …). El índice = nº de params.
    this.filters.push(`${String(field)} ${operator} $${this.params.length}`);
    return this;
  }

  orderBy(field: keyof T, direction: "ASC" | "DESC"): this {
    this.sorts.push(`${String(field)} ${direction}`);
    return this;
  }

  take(limit: number): this {
    this.limit = limit;
    return this;
  }

  skip(offset: number): this {
    this.offset = offset;
    return this;
  }

  build(): { sql: string; params: unknown[] } {
    let sql = "SELECT * FROM orders";
    if (this.filters.length) sql += ` WHERE ${this.filters.join(" AND ")}`;
    if (this.sorts.length) sql += ` ORDER BY ${this.sorts.join(", ")}`;
    if (this.limit !== undefined) sql += ` LIMIT ${this.limit}`;
    if (this.offset !== undefined) sql += ` OFFSET ${this.offset}`;
    return { sql, params: [...this.params] }; // copia inmutable de los valores
  }
}

// Uso
const { sql } = new QueryBuilder<Order>()
  .where("status", "=", "active")
  .orderBy("createdAt", "DESC")
  .take(20)
  .build();
```

#### Singleton

| Campo         | Descripción                                                                               |
| ------------- | ----------------------------------------------------------------------------------------- |
| **Intención** | Asegurar que una clase tenga una única instancia y proporcionar un punto de acceso global |
| **Problema**  | Controlar el acceso a un recurso compartido (conexión a DB, caché, logger)                |
| **Backend**   | Pool de conexiones a base de datos, cliente de Redis, configuración global                |

```typescript
// ✓ BIEN: Singleton con lazy initialization
class DatabaseConnection {
  private static instance?: DatabaseConnection;
  private constructor(private connectionString: string) {
    // Inicializar conexión real
  }

  static getInstance(connectionString: string): DatabaseConnection {
    if (!this.instance) {
      this.instance = new DatabaseConnection(connectionString);
    }
    return this.instance;
  }

  async query(sql: string): Promise<unknown> {
    // Ejecutar query
  }
}

// ✗ MAL: Singleton sin lazy init ni inyección
class Config {
  static instance = new Config(); // Se crea al importar
  private constructor() {}
}
```

### 3.2 Estructurales

#### Adapter

| Campo         | Descripción                                                                        |
| ------------- | ---------------------------------------------------------------------------------- |
| **Intención** | Convertir la interfaz de una clase en otra interfaz que el cliente espera          |
| **Problema**  | Dos clases con interfaces incompatibles necesitan colaborar                        |
| **Backend**   | Envolver SDKs externos (Stripe, SendGrid, AWS SDK) detrás de puertos de aplicación |

```typescript
// Puerto de aplicación (outbound port)
interface PaymentGatewayPort {
  authorize(input: {
    orderId: string;
    amountCents: number;
  }): Promise<{ authorizationId: string }>;
  capture(authorizationId: string): Promise<void>;
}

// Adaptador para Stripe
export class StripePaymentGateway implements PaymentGatewayPort {
  constructor(private readonly stripe: Stripe) {}

  async authorize(input: {
    orderId: string;
    amountCents: number;
  }): Promise<{ authorizationId: string }> {
    const intent = await this.stripe.paymentIntents.create({
      amount: input.amountCents,
      currency: "usd",
      metadata: { orderId: input.orderId },
    });
    return { authorizationId: intent.id };
  }

  async capture(authorizationId: string): Promise<void> {
    await this.stripe.paymentIntents.capture(authorizationId);
  }
}
```

#### Decorator

| Campo         | Descripción                                                                 |
| ------------- | --------------------------------------------------------------------------- |
| **Intención** | Añadir responsabilidades a un objeto dinámicamente sin modificar su clase   |
| **Problema**  | Necesitas extender comportamiento de forma combinatoria sin crear subclases |
| **Backend**   | Añadir caché, logging, retry o rate limiting a repositorios o servicios     |

```typescript
// Decorador de caché sobre un repositorio
class CachedOrderRepository implements OrderRepositoryPort {
  constructor(
    private readonly base: OrderRepositoryPort,
    private readonly cache: CacheClient,
  ) {}

  async findById(id: string): Promise<Order | null> {
    const cached = await this.cache.get(`order:${id}`);
    if (cached) return JSON.parse(cached) as Order;

    const order = await this.base.findById(id);
    if (order) {
      await this.cache.set(`order:${id}`, JSON.stringify(order), 300);
    }
    return order;
  }
}
```

#### Facade

| Campo         | Descripción                                                                                              |
| ------------- | -------------------------------------------------------------------------------------------------------- |
| **Intención** | Proporcionar una interfaz simplificada para un subsistema complejo                                       |
| **Problema**  | El cliente necesita interactuar con múltiples componentes de forma coordinada                            |
| **Backend**   | Orquestar onboarding (crear usuario, enviar email, inicializar workspace) tras un único punto de entrada |

```typescript
class OnboardingFacade {
  constructor(
    private readonly userRepo: UserRepositoryPort,
    private readonly emailService: EmailServicePort,
    private readonly workspaceRepo: WorkspaceRepositoryPort,
  ) {}

  async onboardUser(input: { email: string; name: string }): Promise<void> {
    const user = await this.userRepo.create(input);
    await this.workspaceRepo.initialize(user.id);
    await this.emailService.sendWelcome(user.email, user.name);
  }
}
```

#### Proxy

| Campo         | Descripción                                                                        |
| ------------- | ---------------------------------------------------------------------------------- |
| **Intención** | Proporcionar un sustituto o representante de otro objeto para controlar el acceso  |
| **Problema**  | Necesitas controlar acceso, lazy loading o logging sobre un objeto                 |
| **Backend**   | Proxy de autorización para verificar permisos antes de delegar en el servicio real |

```typescript
class AuthorizedOrderProxy {
  constructor(private readonly base: OrderService) {}

  async cancelOrder(orderId: string, userId: string): Promise<void> {
    // Control de acceso antes de delegar
    if (!(await this.hasPermission(userId, orderId))) {
      throw new ApiError(403, "Insufficient permissions");
    }
    return this.base.cancelOrder(orderId, userId);
  }

  private async hasPermission(
    userId: string,
    orderId: string,
  ): Promise<boolean> {
    // Lógica de permisos
    return true;
  }
}
```

### 3.3 Comportamiento

#### Strategy

| Campo         | Descripción                                                                      |
| ------------- | -------------------------------------------------------------------------------- |
| **Intención** | Definir una familia de algoritmos, encapsularlos y hacerlos intercambiables      |
| **Problema**  | Múltiples formas de hacer lo mismo que deben ser seleccionables en runtime       |
| **Backend**   | Diferentes estrategias de pricing, validación, formato de exportación o delivery |

```typescript
interface PricingStrategy {
  calculate(basePriceCents: number): number;
}

class StandardPricing implements PricingStrategy {
  calculate(basePriceCents: number): number {
    return basePriceCents;
  }
}

class PremiumDiscountPricing implements PricingStrategy {
  constructor(private readonly discountPercent: number) {}

  calculate(basePriceCents: number): number {
    return Math.round(basePriceCents * (1 - this.discountPercent / 100));
  }
}

class OrderPricingService {
  constructor(private readonly strategy: PricingStrategy) {}

  calculateTotal(basePriceCents: number): number {
    return this.strategy.calculate(basePriceCents);
  }
}

// Uso
const pricing = new OrderPricingService(
  user.isPremium ? new PremiumDiscountPricing(20) : new StandardPricing(),
);
```

#### Observer

| Campo         | Descripción                                                                                           |
| ------------- | ----------------------------------------------------------------------------------------------------- |
| **Intención** | Definir una dependencia uno-a-muchos entre objetos para que cuando uno cambie, todos sean notificados |
| **Problema**  | Un evento debe disparar múltiples acciones sin acoplar el emisor a los receptores                     |
| **Backend**   | Eventos de dominio (OrderPlaced → enviar email, actualizar inventario, notificar analytics)           |

```typescript
interface DomainEvent {
  type: string;
  payload: unknown;
}

interface EventHandler {
  handle(event: DomainEvent): Promise<void>;
}

class EventBus {
  private handlers = new Map<string, EventHandler[]>();

  subscribe(eventType: string, handler: EventHandler): void {
    const handlers = this.handlers.get(eventType) || [];
    handlers.push(handler);
    this.handlers.set(eventType, handlers);
  }

  async publish(event: DomainEvent): Promise<void> {
    const handlers = this.handlers.get(event.type) || [];
    await Promise.all(handlers.map((h) => h.handle(event)));
  }
}
```

#### Command

| Campo         | Descripción                                                                                         |
| ------------- | --------------------------------------------------------------------------------------------------- |
| **Intención** | Encapsular una solicitud como un objeto, permitiendo parametrizar clientes con distintas peticiones |
| **Problema**  | Necesitas encolar, deshacer o loguear operaciones                                                   |
| **Backend**   | Cola de jobs, operaciones undo/redo, transacciones saga                                             |

```typescript
interface Command<T> {
  execute(): Promise<T>;
}

class ProcessPaymentCommand implements Command<PaymentResult> {
  constructor(
    private readonly orderId: string,
    private readonly paymentGateway: PaymentGatewayPort,
  ) {}

  async execute(): Promise<PaymentResult> {
    return this.paymentGateway.authorize({
      orderId: this.orderId,
      amountCents: 5000,
    });
  }
}

class CommandBus {
  private queue: Command<unknown>[] = [];

  async dispatch<T>(command: Command<T>): Promise<T> {
    this.queue.push(command);
    return command.execute();
  }
}
```

#### Chain of Responsibility

| Campo         | Descripción                                                                                           |
| ------------- | ----------------------------------------------------------------------------------------------------- |
| **Intención** | Pasar una solicitud a través de una cadena de handlers, cada uno decide procesar o pasar al siguiente |
| **Problema**  | Múltiples validaciones o transformaciones secuenciales que pueden variar                              |
| **Backend**   | Pipeline de validación (auth → rate limit → sanitize → validate → handler)                            |

```typescript
abstract class MiddlewareHandler {
  constructor(protected readonly next?: MiddlewareHandler) {}

  abstract handle(request: Request): Promise<Response | null>;
}

class AuthMiddleware extends MiddlewareHandler {
  async handle(request: Request): Promise<Response | null> {
    if (!request.headers.get("authorization")) {
      return new Response("Unauthorized", { status: 401 });
    }
    return this.next?.handle(request) ?? null;
  }
}

class RateLimitMiddleware extends MiddlewareHandler {
  async handle(request: Request): Promise<Response | null> {
    // Verificar rate limit
    return this.next?.handle(request) ?? null;
  }
}

class ValidationMiddleware extends MiddlewareHandler {
  async handle(request: Request): Promise<Response | null> {
    // Validar body
    return this.next?.handle(request) ?? null;
  }
}

// Uso
const pipeline = new ValidationMiddleware(
  new RateLimitMiddleware(new AuthMiddleware(actualHandler)),
);
```

#### Template Method

| Campo         | Descripción                                                                              |
| ------------- | ---------------------------------------------------------------------------------------- |
| **Intención** | Definir el esqueleto de un algoritmo en una operación, delegando pasos a subclases       |
| **Problema**  | Varias implementaciones comparten la misma estructura pero difieren en pasos específicos |
| **Backend**   | Procesadores de archivos (CSV, JSON, XML) con mismo flujo pero distinto parseo           |

```typescript
abstract class FileProcessor {
  async process(filePath: string): Promise<ImportResult> {
    const content = await this.readFile(filePath);
    const records = this.parse(content);
    const validated = this.validate(records);
    return this.persist(validated);
  }

  protected abstract parse(content: string): unknown[];
  protected abstract validate(records: unknown[]): unknown[];

  private async readFile(path: string): Promise<string> {
    return fs.promises.readFile(path, "utf-8");
  }

  private async persist(records: unknown[]): Promise<ImportResult> {
    // Lógica común de persistencia
    return { imported: records.length };
  }
}

class CSVProcessor extends FileProcessor {
  protected parse(content: string): unknown[] {
    return parseCSV(content);
  }

  protected validate(records: unknown[]): unknown[] {
    return records.filter((r) => isValidCSVRow(r));
  }
}
```
