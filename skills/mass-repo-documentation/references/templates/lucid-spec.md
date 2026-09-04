# Formato Lucid Standard Import (resumen operativo)

Genera un JSON con esta estructura. Debe ser **JSON válido** (comillas dobles, sin comas
colgantes, sin comentarios). Se importa tal cual en Lucidchart.

```json
{"version":1,"pages":[{"id":"p1","title":"<titulo>","shapes":[...],"lines":[...]}]}
```

## Shapes

Propiedades comunes: `id` (único), `type`, `boundingBox` {x,y,w,h}, `text` (opcional),
`style` (opcional).

Tipos que debes usar:

- `"rectangle"` — cajas genéricas (clientes, servicios externos, otros módulos del proyecto).
- `"namedShape"` con `className` — iconos AWS. Ajusta este catálogo a los servicios reales que
  use tu proyecto; estos son los que aplicaban al proyecto de origen de esta skill:
  - `ArchAWSLambdaAWS2024` — Lambda
  - `ArchAmazonAPIGatewayAWS2024` — API Gateway
  - `ArchAmazonDynamoDBAWS2024` — DynamoDB
  - `ArchAmazonSimpleStorageServiceAWS2024` — S3
  - `ArchAmazonSimpleQueueServiceAWS2024` — SQS
  - `ArchAmazonSimpleNotificationServiceAWS2024` — SNS
  - `ArchAmazonEventBridgeAWS2024` — EventBridge
  - `ArchAmazonCloudFrontAWS2024` — CloudFront
  - `ArchAmazonRoute53AWS2024` — Route 53
  - `ArchAmazonEC2AWS2024` — EC2
  - `ResElasticLoadBalancingApplicationLoadBalancerAWS2024` — ALB
  - `ArchAWSIdentityandAccessManagementAWS2024` — IAM
  - `ArchAmazonCloudWatchAWS2024` — CloudWatch
  Tamaño recomendado para iconos AWS: `"w":80,"h":80`.
- `"umlClass"` — **solo para el diagrama de clases**. Usa `title`, `properties` (array de
  strings) y `methods` (array de strings). **No** acepta `text`.

`style`: `{"fill":{"type":"color","color":"#RRGGBB"},"stroke":{"color":"#242F3E","width":2,"style":"solid"},"textColor":"#FFFFFF"}`

En `text` puedes usar HTML simple: `<b>`, `<br>`, `<p style="text-align:center">`. Escapa las
comillas internas. **Sin emojis.**

## Lines

```json
{"id":"l1","lineType":"elbow",
 "endpoint1":{"type":"shapeEndpoint","style":"none","shapeId":"a"},
 "endpoint2":{"type":"shapeEndpoint","style":"arrow","shapeId":"b"},
 "stroke":{"color":"#242F3E","width":2,"style":"solid"},
 "text":[{"text":"etiqueta","position":0.5,"side":"top"}]}
```

- `lineType`: `"elbow"` (por defecto), `"straight"` o `"curved"`.
- `style` del endpoint: `"none"` en el origen, `"arrow"` en el destino.
- `stroke.style`: `"solid"` para síncrono, `"dashed"` para asíncrono / no bloqueante / opcional.

## Colores por tipo de flujo (usa una paleta fija por tipo para que todo el proyecto sea
coherente; estos son los valores del proyecto de origen — reemplázalos por los de tu propia
paleta si el proyecto ya tiene una)

| Flujo | Color |
|---|---|
| HTTP público (sin auth) | `#7AA116` |
| HTTP autenticado (authorizer) | `#8C4FFF` |
| Autorización / secretos | `#DD344C` |
| Persistencia (base de datos) | `#C925D1` |
| Almacenamiento (S3 / blobs) | `#7AA116` |
| Mensajería (colas / eventos) | `#E7157B` |
| Invocación función→función | `#ED7100` |
| Externo / genérico | `#242F3E` |

## Reglas de layout

- Coloca las formas de izquierda a derecha siguiendo el sentido del flujo, con al menos 120 px
  de separación horizontal y 100 px vertical entre cajas.
- No superpongas formas.
- Mantén el diagrama por debajo de 25 formas: si no cabe, quédate con lo esencial.
