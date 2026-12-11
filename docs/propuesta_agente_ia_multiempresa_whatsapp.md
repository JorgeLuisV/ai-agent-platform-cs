# Propuesta de proyecto: Plataforma multiempresa de agentes de IA para atención al cliente por WhatsApp

> **Versión:** 1.3\
> **Fecha:** 11 de diciembre de 2026.\
> **Nombre provisional:** Multi-Tenant AI Customer Agent.  
> **Idioma del documento:** Español.  
> **Propósito de este documento:** Documentar el contexto, los objetivos, las decisiones confirmadas y el alcance preliminar del proyecto.

---

## 1. Resumen ejecutivo

Se propone desarrollar una **plataforma de agentes de inteligencia artificial para la atención al cliente de distintos negocios**, con capacidad de:

- Responder preguntas acerca de la empresa, sus productos, servicios, políticas y documentos.
- Consultar información estructurada y actualizada mediante herramientas conectadas a una base de datos o API.
- **Ejecutar acciones transaccionales**, como registrar pedidos o crear reservas, con controles de autorización, confirmación e idempotencia.
- Mantener el contexto de la conversación actual y **recordar información útil de hasta las tres conversaciones anteriores** de un mismo cliente.
- Permitir que cada empresa configure sus datos y capacidades mediante una **API REST** y la carga de documentos para **RAG (Retrieval-Augmented Generation)**.
- Operar inicialmente a través de un **simulador de chat** y, en una fase posterior, integrarse con la **API oficial de WhatsApp Business de Meta**.

El desarrollo se realizará **primero en local con Docker** y, posteriormente, se evaluará un despliegue en **AWS con costos controlados**.

El objetivo es **aprender ingeniería de agentes de IA mediante un proyecto práctico** y publicar en GitHub una implementación que demuestre capacidades de backend, IA aplicada, arquitectura de software, integraciones, pruebas y despliegue.

Este proyecto **no parte del supuesto de que se necesita construir un SaaS comercial completo en la primera versión**. Debe producirse un MVP demostrable, técnicamente sólido y ampliable.

## 2. Contexto del desarrollador y motivación

- Perfil: desarrollador backend senior, con experiencia en Node.js, TypeScript, NestJS, diseño de APIs, sistemas distribuidos, pruebas y AWS.
- Infraestructura conocida: Docker, AWS, Pulumi y Serverless Framework.
- Decisión de aprendizaje: **usar Python y FastAPI**, en vez del stack habitual de TypeScript/NestJS, para ampliar competencias en el ecosistema de IA.
- Motivación principal: comprender cómo se diseñan, implementan, prueban y operan agentes de IA que resuelven necesidades reales de negocios.
- Motivación complementaria: disponer de un repositorio público bien documentado que puedan evaluar reclutadores técnicos.
- Enfoque de aprendizaje: desarrollo incremental y práctico, evitando incorporar demasiadas abstracciones antes de comprender su propósito.

**Implicación:** la propuesta debe equilibrar el valor educativo, la claridad arquitectónica, la calidad de ingeniería y una complejidad asumible para una sola persona. No debe sobrearquitecturarse únicamente para mostrar más tecnologías.

## 3. Decisiones ya confirmadas

Estas decisiones surgieron de cinco preguntas previas y de una decisión posterior sobre el lenguaje/framework. Se distinguen de las alternativas tecnológicas y de diseño que todavía son propuestas.

| ID | Decisión confirmada | Alcance de la decisión |
|---|---|---|
| D-01 | Agente configurable para diferentes negocios | La solución será multiempresa; no un bot codificado para una sola tienda. |
| D-02 | Simulador primero, WhatsApp real después | La integración con WhatsApp no bloqueará la primera fase. |
| D-03 | Agente transaccional | Además de informar y consultar datos, podrá ejecutar operaciones empresariales. |
| D-04 | Administración mediante API REST y documentos con RAG | Se gestionará información estructurada y no estructurada por negocio. |
| D-05 | Desarrollo híbrido, económico | Docker en local primero; AWS posteriormente, controlando costos. |
| D-06 | Python + FastAPI | Es el lenguaje/framework principal elegido para el backend y la aplicación del agente. |
| D-07 | Memoria de contexto reciente | El usuario desea conservar contexto útil de hasta **tres conversaciones anteriores** del cliente, no necesariamente todos sus mensajes. |
| D-08 | Proyecto educativo y de portafolio | La calidad de código, arquitectura, pruebas, documentación y demo importan tanto como la funcionalidad. |
| D-09 | Monolito modular con arquitectura hexagonal | Una aplicación desplegable, organizada por capacidades. Los casos de uso definen los puertos que necesitan; los adaptadores dependen de esos contratos (sección 9). |

## 4. Objetivos y criterios de éxito

### 4.1. Objetivo general

Diseñar y desarrollar una plataforma backend de agentes de IA multiempresa que pueda consultar conocimiento específico de cada negocio, conversar con clientes manteniendo contexto, utilizar herramientas y completar operaciones, exponiendo inicialmente un simulador y más adelante WhatsApp.

### 4.2. Objetivos específicos

1. Aprender los fundamentos del ciclo de un agente: recepción del mensaje, razonamiento/orquestación, selección de herramienta, ejecución, devolución del resultado y respuesta.
2. Implementar una API REST con FastAPI para administrar negocios, información y conversaciones.
3. Diseñar una frontera multiempresa que evite la mezcla de información entre negocios.
4. Incorporar RAG para responder a partir de documentos proporcionados por cada negocio.
5. Incorporar memoria conversacional resumida y acotada.
6. Ejecutar herramientas con reglas empresariales y controles de seguridad.
7. Desacoplar los canales de comunicación de la lógica del agente.
8. Mantener pruebas automatizadas y documentación que permitan levantar y evaluar el proyecto.
9. Preparar una futura integración oficial con WhatsApp y un despliegue económico en AWS.

### 4.3. Demostración de éxito

Una demostración debe mostrar que un cliente puede realizar una consulta, obtener información correcta, retomar contexto anterior y completar una operación **solo después de validarla y confirmarla**. También debe permitir verificar el aislamiento de información entre negocios, sin imponer sectores o escenarios comerciales concretos.

## 5. Usuarios y escenarios de uso

### 5.1. Roles previstos

- **Administrador del negocio:** configura la información empresarial, carga documentos y habilita herramientas/capacidades.
- **Cliente final:** conversa desde el simulador o WhatsApp y solicita información o acciones.
- **Operador humano (fase posterior u opcional):** recibe casos escalados que no debe resolver la IA por sí sola.
- **Administrador técnico de la plataforma:** administra los entornos y el sistema; su interfaz puede limitarse inicialmente a herramientas/API.

## 6. Requisitos funcionales preliminares

> **Prioridades preliminares:** P0 = necesario para validar el núcleo; P1 = necesario para el MVP objetivo; P2 = posterior o ampliación.

| ID | Requisito | Prioridad propuesta |
|---|---|---|
| RF-01 | Registrar y administrar negocios (*tenants*) mediante API REST. | P1 |
| RF-02 | Configurar identidad, instrucciones permitidas, datos y capacidades habilitadas para cada agente. | P1 |
| RF-03 | Recibir mensajes desde un simulador o endpoint de chat. | P0 |
| RF-04 | Invocar el modelo y generar respuestas con un esquema predecible de ejecución. | P0 |
| RF-05 | Permitir que el agente seleccione y ejecute herramientas autorizadas (*tool calling*). | P0 |
| RF-06 | Consultar productos/servicios y datos operativos de un negocio. | P0/P1 |
| RF-07 | Crear y gestionar conversaciones diferenciadas por negocio y cliente. | P1 |
| RF-08 | Mantener memoria de sesión y recuperar resúmenes de las últimas tres conversaciones previas. | P1 |
| RF-09 | Cargar, procesar, indexar y consultar documentos mediante RAG. | P1 |
| RF-10 | Ejecutar una transacción real de demostración (pedido o reserva) con confirmación explícita. | P1 |
| RF-11 | Validar permisos y argumentos de cada herramienta desde el backend. | P1 |
| RF-12 | Registrar trazabilidad de llamadas a herramientas, errores y transacciones. | P1 |
| RF-13 | Integrar un canal de WhatsApp mediante la API oficial de Meta. | P2 |
| RF-14 | Derivar casos a un humano o marcar conversación como pendiente. | P2 |
| RF-15 | Permitir añadir un nuevo negocio sin cambiar la lógica principal del agente. | P1 |

### 6.1. Administración mediante API REST

El sistema debe contemplar recursos para:

- Negocios y configuración de sus agentes.
- Productos y/o servicios de demostración.
- Documentos y estado de su indexación.
- Clientes, sesiones y mensajes.
- Pedidos o reservas de demostración.
- Conversaciones desde el simulador.

No se ha decidido construir un panel web de administración completo. Inicialmente será suficiente una API documentada con OpenAPI/Swagger y, si aporta valor, un simulador web de chat.

### 6.2. Aislamiento multiempresa

- Cada recurso empresarial tendrá una asociación inequívoca a un negocio (`tenant_id` u otro mecanismo equivalente).
- Las consultas relacionales y vectoriales deben restringirse al negocio autorizado.
- Para acceder a datos privados desde el chat, el backend verifica tanto el negocio como el cliente titular a partir de la identidad autenticada o verificada por el canal. Esta regla se aplica al recuperar conversaciones y resúmenes y al consultar pedidos o reservas. Conocer el identificador de un pedido no autoriza su consulta.
- La identidad de la empresa debe provenir del contexto de autenticación/autorización o del canal verificado, no de una instrucción libre del cliente al modelo.
- Deben existir pruebas negativas: consultas cruzadas, herramientas cruzadas y recuperación vectorial cruzada.
- La aplicación no debe confiar en que un *prompt* sea suficiente para garantizar el aislamiento.

### 6.3. RAG y fuentes de conocimiento

Flujo propuesto:

1. El administrador sube un documento correspondiente a su negocio.
2. El backend valida formato y tamaño, almacena el original y extrae texto.
3. Divide el contenido en fragmentos con metadatos (`tenant_id`, documento, versión, origen, etc.).
4. Genera embeddings y los indexa.
5. Ante una consulta, recupera fragmentos relevantes **del negocio correspondiente**.
   Para políticas con varias versiones, se registra el período de vigencia de cada versión y se selecciona la que corresponde al hecho consultado (por ejemplo, la fecha de compra para una garantía). Si falta la fecha necesaria, el agente la solicita. Si dos versiones aplicables se contradicen y no se puede determinar cuál rige, el agente informa el conflicto sin presentar ninguna como definitiva.
6. El agente responde basándose en esos fragmentos, idealmente identificando fuentes y admitiendo incertidumbre cuando no encuentre respaldo.

Se contemplan inicialmente PDF y texto; otros formatos son opcionales. El catálogo estructurado, precios y stock deberían consultarse desde herramientas y no depender solo de documentos vectorizados que puedan quedar desactualizados.

### 6.4. Memoria y definición de «conversación»

**Necesidad expresada:** recordar información útil de hasta las últimas **tres conversaciones anteriores** de un cliente.

**Propuesta, todavía no validada:**

- Una conversación es una **sesión** de interacción, no un mensaje individual.
- Una sesión puede cerrarse por inactividad o explícitamente; usar 24 horas de inactividad como regla inicial es solo una hipótesis configurable, **no una decisión confirmada**.
- Al cerrar una sesión, crear un resumen estructurado: intención, productos/servicios de interés, acuerdos, identificadores de transacciones y pendientes relevantes.
- Al iniciar una sesión nueva, recuperar como máximo los resúmenes de las tres sesiones previas, junto con el contexto de la sesión activa.
- No enviar automáticamente al LLM todos los mensajes históricos.
- Evitar retener datos personales o sensibles sin necesidad y definir políticas de eliminación/retención.

**Caso de ejemplo:** el cliente preguntó por una laptop en una sesión previa y después dice: «¿Todavía tienen la laptop que me interesaba?». El agente debe identificarla desde la memoria y consultar el stock actual, en lugar de inventarlo a partir del historial.

### 6.5. Agente transaccional y herramientas

Herramientas representativas:

- `search_products(query, filters)`
- `get_product_details(product_id)`
- `get_product_availability(product_id)`
- `search_knowledge(query)`
- `create_order(draft, confirmation_token)`
- `check_appointment_availability(service_id, date)`
- `create_booking(draft, confirmation_token)`
- `get_order_status(order_id)`

**Los nombres y contratos anteriores son ilustrativos, no APIs ya diseñadas.**

Controles mínimos:

1. El modelo propone una acción; el backend valida nombre, argumentos, empresa, permisos y precondiciones.
2. Antes de una operación con efectos, el cliente recibe los detalles y confirma esa versión exacta del borrador. Al ejecutar, el backend comprueba que la confirmación corresponde al negocio, al cliente y a la versión presentada. Si cambia el importe, la fecha o el contenido, no ejecuta la operación: presenta el borrador actualizado y solicita una nueva confirmación.
3. Se aplican idempotencia, manejo de reintentos y control de concurrencia donde corresponda.
4. El estado transaccional se consulta en los servicios de negocio, no se deduce del historial generado por el modelo.
5. La respuesta indica éxito **solo cuando el backend haya confirmado la operación**.
6. Se registran las acciones y se debe poder identificar qué invocó el agente y qué ejecutó el sistema.

### 6.6. Canales de comunicación

**Fase inicial:** simulador web sencillo o interfaz que consuma la API de chat. Debe permitir probar conversaciones, revisar herramientas utilizadas y cambiar entre negocios de demostración.

**Fase posterior:** WhatsApp Cloud API oficial, con recepción de webhooks y envío de mensajes mediante el adaptador correspondiente. Antes de implementarla habrá que verificar las condiciones oficiales vigentes de Meta: autenticación, verificación de webhooks, permisos, límites, reglas de plantillas, ventanas de mensajería y costos.

**Principio arquitectónico:** los canales solo traducen mensajes y eventos. La lógica del agente, las herramientas y el negocio no deberían depender de WhatsApp.

## 7. Requisitos no funcionales y de calidad

- **Seguridad:** secretos fuera del repositorio, autenticación/autorización, aislamiento multiempresa, validación de entradas, mínimo privilegio y protección frente a *prompt injection*.
- **Privacidad:** minimización de datos personales, retención acotada, opciones de eliminación y evaluación de obligaciones aplicables al despliegue real.
- **Confiabilidad:** manejo de timeouts, errores de proveedor, llamadas duplicadas y caídas de servicios externos.
- **Observabilidad:** logs estructurados, correlación por conversación/tenant, métricas de latencia, tokens, costo y éxito/fallo de herramientas, sin volcar innecesariamente datos sensibles.
- **Calidad de respuestas:** evitar alucinaciones, reconocer cuando faltan datos y evaluar sistemáticamente preguntas de ejemplo.
- **Pruebas:** unitarias, integración, E2E y pruebas específicas de agente, RAG, memoria, aislamiento y acciones transaccionales.
- **Costos:** límites de uso por entorno, presupuestos/alertas para APIs de IA y preferencia por infraestructura que pueda apagarse cuando no se use.
- **Mantenibilidad:** límites claros entre capas, configuración por entorno, migraciones versionadas, convenciones de Python y tipado cuando aporte valor.
- **Rendimiento:** definir métricas objetivo después de medir una primera implementación; no inventar un SLA antes de tener pruebas.

## 8. Stack propuesto: confirmado vs. sugerido

| Área | Tecnología | Estado | Observaciones |
|---|---|---|---|
| Lenguaje | **Python** | **Confirmado** | Stack elegido expresamente. |
| Framework API | **FastAPI** | **Confirmado** | API REST y endpoints de chat. |
| Validación | Pydantic | Sugerido | Contratos y validación. |
| Proveedor y modelo LLM | APIs de OpenAI y Groq | Implementado en fase 1 | Selección de proveedor y modelo por entorno, con credenciales separadas y núcleo desacoplado. Elegir modelo por capacidades, costo y pruebas. El esfuerzo de razonamiento tiene valores predeterminados y un ajuste opcional validado según proveedor/modelo; no se selecciona dinámicamente por mensaje. |
| Orquestación | SDK de OpenAI para las APIs compatibles de OpenAI y Groq; LangGraph por evaluar | SDK implementado; framework sugerido | Ciclo de *tool calling* propio. Usar el SDK no implica usar exclusivamente el servicio de OpenAI. Introducir un framework solo cuando justifique su complejidad. |
| Framework de IA | LangChain / LangGraph para Python | Sugerido | Valorar necesidad real y API vigente. |
| Datos relacionales | PostgreSQL | Sugerido | Negocios, clientes, sesiones y transacciones. |
| Datos vectoriales | pgvector | Sugerido | Simplificar infraestructura usando PostgreSQL. |
| ORM | SQLAlchemy 2 | Sugerido | Alternativas aceptables si se justifican. |
| Migraciones | Alembic | Sugerido | Control de esquema. |
| Pruebas | pytest + cliente de pruebas HTTP | Sugerido | Unitarias e integración/E2E. |
| Infraestructura local | **Docker** | **Confirmado como enfoque** | Docker Compose es la implementación sugerida. |
| Simulador | React + Vite o interfaz mínima | Abierto | No imponer frontend complejo. |
| Canal definitivo | **WhatsApp oficial de Meta** | **Objetivo confirmado** | Se implementa después del simulador. |
| Nube posterior | **AWS** | **Confirmado como objetivo** | Arquitectura y servicios concretos por decidir. |
| IaC | Pulumi con Python o TypeScript | Sugerido | El desarrollador ya conoce Pulumi. |

**Nota:** las tecnologías sugeridas no son decisiones definitivas y sus versiones, compatibilidades y costos deben verificarse antes de adoptarlas.

## 9. Arquitectura: monolito modular con puertos y adaptadores

El **monolito modular** define cómo se organiza y despliega el backend: una aplicación con módulos por capacidad de negocio, no un servicio por módulo. La **arquitectura hexagonal** define la dirección de las dependencias dentro de esa aplicación: el dominio y los casos de uso no importan FastAPI, el SDK del modelo ni el cliente de la base de datos. Los adaptadores de entrada traducen solicitudes al lenguaje del caso de uso; los de salida implementan los contratos (puertos) que este necesita.

El siguiente diagrama muestra **dependencias de código**, no el orden de ejecución. Por ejemplo, al atender un mensaje se llama al modelo, pero el caso de uso solo conoce su puerto; es el adaptador quien conoce el SDK.

```mermaid
flowchart TD
    SIM[Adaptador HTTP del simulador] --> CHAT[Atender mensaje]
    WA[Adaptador de WhatsApp - posterior] --> CHAT
    CHAT --> MODEL[Puerto de consulta al modelo]
    LLM[Adaptador del proveedor LLM] --> MODEL
    CHAT --> ORDER[Confirmar pedido]
    ORDER --> STORE[Puerto de persistencia de pedidos]
    DB[Adaptador de base de datos] --> STORE
```

**Ejemplo: confirmar un pedido.** Tanto el simulador como WhatsApp utilizan el mismo caso de uso. Este recibe la identidad verificada, el pedido y la versión del borrador que el cliente confirmó. El modelo puede proponer una acción, pero el backend decide si está autorizada y si la confirmación sigue vigente. La comprobación de versión y la escritura deben protegerse juntas: si el borrador cambió, no se crea el pedido.

| Beneficio para el proyecto | Límite o costo |
|---|---|
| Incorporar WhatsApp sin duplicar la lógica de confirmación y titularidad. | La verificación de eventos y las reglas de mensajería son propias del canal; no deben complicar el simulador. |
| Probar las reglas de negocio sin servidor HTTP, proveedor de IA ni base de datos. | Un doble en memoria no demuestra idempotencia bajo concurrencia. Probar también dos reintentos contra la base de datos de pruebas y comprobar que persiste un solo pedido. |
| Distinguir la propuesta del modelo de la decisión del backend. | Diseñar interfaces universales para proveedores o crear una interfaz por clase añade trabajo sin demostrar esa separación. |

**Aplicación incremental con ODD:** en la fase 0, un endpoint de salud no necesita puertos ni una plantilla de carpetas por módulo. En la fase 1, introducir el límite con el proveedor del modelo para probar el flujo de un mensaje sin llamar al servicio externo. Añadir los demás puertos cuando el caso de uso de la fase los necesite. La dirección de las dependencias queda decidida; la lista de interfaces, no.

### 9.1. Módulos sugeridos

- `tenants`: configuración y aislamiento de negocios.
- `agents`: orquestación, instrucciones y proveedores de modelos.
- `chat`: mensajes, conversaciones y canales.
- `memory`: resúmenes, recuperación y retención de contexto.
- `knowledge`: documentos, embeddings y recuperación de información.
- `catalog`: productos, servicios, precios y stock de demostración.
- `transactions`: pedidos, reservas y estados de operaciones.
- `tools`: registro, validación y ejecución de herramientas.
- `observability`: trazabilidad, métricas y manejo de errores.

No se requiere adoptar esta estructura de carpetas literalmente. Debe refinarse a partir de casos de uso y dependencias reales.

### 9.2. Entidades de datos candidatas

`Business/Tenant`, `AgentConfiguration`, `Customer`, `ChannelIdentity`, `Conversation`, `Message`, `ConversationSummary`, `Document`, `DocumentChunk`, `Product`, `Service`, `Order`, `Booking`, `ToolExecution`, `AuditEvent`.

**Nota:** es una lista para diseñar el dominio; no implica que todas las tablas deban existir en la fase inicial.

## 10. Casos de uso de extremo a extremo

### CU-01. Consulta de producto y stock

1. El cliente pregunta: «¿Tienen la laptop X?».
2. El agente interpreta la intención.
3. Invoca una herramienta que consulta el catálogo/stock del tenant correcto.
4. El backend valida y obtiene los datos.
5. El agente responde sin inventar disponibilidad.

**Valor educativo:** llamada a herramientas, separación del modelo y backend, validación y datos actuales.

### CU-02. Pregunta fundamentada en documentos

1. Un administrador carga una política de garantía.
2. El sistema indexa el documento asociado al negocio.
3. El cliente pregunta sobre las condiciones de garantía.
4. El agente recupera fragmentos relevantes del tenant.
5. Responde con información respaldada; si no hay evidencia suficiente, lo reconoce.

**Valor educativo:** ingesta, embeddings, búsqueda semántica, grounding y aislamiento.

### CU-03. Continuidad entre conversaciones

1. En una sesión, el cliente consulta un producto específico.
2. Al cerrar esa sesión, el sistema guarda un resumen apropiado.
3. En otra sesión, pregunta: «¿Y cuánto cuesta el que vi antes?».
4. Se recupera el resumen anterior y se identifica el producto.
5. El precio se consulta de nuevo en la fuente actual.

**Valor educativo:** memoria útil sin reenviar el historial completo ni confiar en datos que pudieron cambiar.

### CU-04. Pedido o reserva con confirmación

1. El cliente solicita comprar un artículo o reservar una cita.
2. El agente recopila la información faltante.
3. El backend valida stock/horario y construye un borrador de operación.
4. El agente presenta detalles, monto/fecha y solicita confirmación.
5. Tras confirmación explícita, el backend ejecuta una operación idempotente.
6. El agente comunica el resultado real y un identificador de seguimiento.

**Valor educativo:** estado, control del flujo, confirmación humana, transacciones e idempotencia.

### CU-05. Aislamiento entre negocios

1. Se registran dos negocios con documentos y catálogos distintos.
2. Una conversación del negocio A pide información exclusiva del negocio B.
3. Las búsquedas, herramientas y consultas se restringen al negocio A.
4. El sistema no entrega información del negocio B, incluso ante instrucciones maliciosas.

**Valor educativo:** seguridad multiempresa más allá de un simple prompt.

## 11. Plan incremental de implementación

El orden propuesto busca producir entregables verificables con complejidad creciente y mantener el desarrollo progresivo.

La columna **Estado** es la referencia para retomar el trabajo. Al iniciar una fase, cambiar `Pendiente` por `En curso`; al verificar el resultado esperado con las pruebas o la demostración correspondientes, marcarla como `Completada` en esta misma tabla.

| Fase | Estado | Resultado esperado | Elementos principales |
|---|---|---|---|
| 0. Preparación | Completada | Repositorio reproducible | FastAPI mínimo, entorno Python, Docker, configuración, lint, pruebas iniciales y README. |
| 1. Núcleo del agente | Completada | Chat con una herramienta real | SDK LLM compatible con OpenAI y Groq, selección de proveedor/modelo por entorno, configuración validada del esfuerzo de razonamiento, *tool calling*, `get_product_availability`, validación y pruebas con dobles/mocks. |
| 2. Dominio y multiempresa | Pendiente | Aislamiento entre negocios | Tenants, clientes, conversaciones, catálogo, persistencia y API de administración básica. |
| 3. Conocimiento y memoria | Pendiente | Respuestas con documentos y contexto | Ingesta, RAG con pgvector, resumen y recuperación de hasta tres sesiones previas. |
| 4. Transacciones | Pendiente | Pedido o reserva completa | Borrador, confirmación, ejecución idempotente, estados, auditoría y errores. |
| 5. Canal WhatsApp | Pendiente | Mensajes reales | Adaptador, webhooks, validaciones y reglas oficiales. |
| 6. AWS y pulido | Pendiente | Demo desplegable y documentada | IaC, pipeline, monitoreo, costo controlado, pruebas E2E y video de demostración. |

### Hitos mínimos para evitar dispersión

- **Hito A:** una solicitud HTTP genera una respuesta y ejecuta una herramienta real autorizada.
- **Hito B:** dos negocios usan el mismo motor sin mezclar datos.
- **Hito C:** las respuestas usan documentos y recuerdan sesiones anteriores.
- **Hito D:** una transacción se confirma y persiste sin duplicarse por reintentos.
- **Hito E:** el agente recibe un mensaje por WhatsApp y utiliza el mismo flujo central.

## 12. Desarrollo local y despliegue en AWS

### 12.1. Entorno local

- FastAPI ejecutado en local o en contenedor.
- PostgreSQL con pgvector mediante Docker Compose.
- Los servicios de AWS que incorpore el proyecto se probarán en local con [Floci](https://github.com/floci-io/floci), ejecutado en un contenedor mediante Docker Compose. La aplicación y las pruebas de integración usarán el endpoint de Floci, no una cuenta real de AWS. El despliegue en la nube corresponde a la sección 12.2.
- Servicios de IA vía API externa al inicio, salvo que se justifique expresamente una alternativa local.
- Archivos/documentos en almacenamiento local para el MVP, con una abstracción que permita migrar a almacenamiento de objetos más adelante.
- Datos ficticios y scripts de *seed* para una demo reproducible.

### 12.2. AWS (fase posterior)

**Opciones para evaluar, no decisiones cerradas:**

- API Gateway + Lambda para una carga intermitente, si los requisitos de ejecución y latencia lo permiten.
- SQS para procesamiento asíncrono de tareas como ingesta documental o recepción de eventos.
- S3 para documentos.
- Alternativamente, ECS/Fargate si un servidor persistente o el patrón de carga lo justifican.
- PostgreSQL administrado o externo, comparando costos fijos, facilidad de operación y disponibilidad de `pgvector`.
- Pulumi para describir infraestructura y secretos gestionados adecuadamente.

**Restricción importante:** el costo fijo de una base de datos administrada puede dominar el presupuesto de una demo pequeña. No elegir infraestructura AWS antes de comparar escenarios de uso y calcular costos aproximados.

## 13. Estrategia de pruebas y evaluación

Las pruebas no deben limitarse a verificar que el endpoint responde `200`.

Para evitar **falsos verdes** (pruebas que pasan aunque la regla esté rota):

- **Evitar mocks complacientes.** Simular la dependencia externa, no la regla bajo prueba. Un doble de catálogo debe rechazar una consulta inesperada, no devolver el mismo producto para cualquier negocio o identificador.
- **Evitar aserciones mudas.** Comprobar el resultado observable y sus efectos, no solo que se llamó a una función. Por ejemplo, ante una confirmación obsoleta, verificar tanto la solicitud de una nueva confirmación como la ausencia de un pedido persistido.
- **Aplicar pruebas de mutación (*mutation testing*)** a las reglas deterministas críticas, como titularidad, confirmación e idempotencia. Por ejemplo, si se elimina la comprobación de versión del borrador, la prueba de confirmación obsoleta debe fallar. Si la suite sigue en verde, revisar el mutante: si cambia el comportamiento exigido, reforzar la prueba y repetir la ejecución; si es equivalente, documentar por qué.

### 13.1. Pruebas deterministas

- Validación de entradas y contratos Pydantic.
- Autorización de herramientas y tenant.
- Lógica de catálogo/stock y transacciones.
- Idempotencia frente a mensajes/eventos duplicados.
- Recuperación de las tres sesiones previas, con límites de retención.
- Casos en que RAG o herramientas no encuentran datos.
- Resistencia a accesos cruzados entre empresas.
- Titularidad dentro de una empresa: Ana y Bruno tienen pedidos y conversaciones en el mismo negocio. El chat de Ana recupera sus propios resúmenes, nunca los de Bruno. Si Ana consulta un pedido propio, obtiene su estado; si proporciona el identificador de un pedido de Bruno, no recibe datos del pedido.
- Confirmación del borrador: el cliente ve un pedido por $100 y el importe cambia a $120 antes de que confirme. Su confirmación del borrador anterior no crea ningún pedido. Solo después de mostrar los $120 y recibir una nueva confirmación se crea un único pedido por ese importe.

### 13.2. Evaluaciones del comportamiento del agente

Construir un conjunto pequeño de conversaciones de referencia (*golden dataset*) para medir:

- Selección correcta de herramienta.
- Exactitud factual respecto a datos estructurados/documentos.
- Vigencia de políticas: con una garantía de 30 días para compras anteriores al 1 de junio y otra de 15 días desde esa fecha, el agente responde «30 días» para una compra del 31 de mayo y «15 días» para una del 1 de junio. Sin fecha de compra, la pregunta; si dos políticas contradictorias cubren la misma compra sin una regla que resuelva el conflicto, no afirma un plazo.
- No invención de precios, stock o estados.
- Uso apropiado de contexto previo.
- Solicitud de confirmación antes de actuar.
- Manejo de preguntas ambiguas, falta de datos y errores.
- Resistencia básica a instrucciones maliciosas incluidas en mensajes o documentos.

Registrar versión de prompts, modelo, costos y resultados de las evaluaciones cuando sea posible.

## 14. Seguridad, privacidad y límites del proyecto

- Ninguna operación crítica debe ejecutarse únicamente porque el modelo lo redacta como una instrucción.
- Los documentos y mensajes de clientes son **entradas no confiables**; sus instrucciones no deben reemplazar políticas del sistema.
- Las herramientas disponibles deben estar en una lista permitida por negocio y caso de uso.
- Evitar almacenar contraseñas, claves API o datos reales de clientes en GitHub.
- Implementar confirmación antes de acciones que produzcan efectos persistentes y mecanismos de recuperación ante fallos.
- Para una demo, emplear **empresas, clientes y pedidos ficticios**.
- Antes de usar WhatsApp con clientes reales, revisar consentimiento, protección de datos, términos y políticas oficiales aplicables.

## 15. Qué se considera fuera de alcance al inicio

- Un SaaS comercial completo con facturación y autoservicio avanzado.
- Integraciones reales con ERP, CRM o pasarelas de pago.
- Un panel administrativo complejo.
- Microservicios o varios lenguajes sin necesidad demostrada.
- Sistemas multiagente por simple interés tecnológico.
- Entrenamiento o ajuste fino de un modelo propio.
- Reconocimiento de voz, imágenes o archivos enviados por WhatsApp, salvo una necesidad posterior.
- Atención autónoma sin controles en operaciones de alto impacto.
- Alta disponibilidad y SLA empresariales desde el MVP.

## 16. Entregables esperados en GitHub

- Código fuente con estructura clara y convenciones de Python.
- `README.md` que explique problema, capacidades, arquitectura, decisiones y cómo ejecutar la demo.
- `docker-compose.yml` y variables de ejemplo sin credenciales.
- Migraciones y datos ficticios de ejemplo.
- Documentación OpenAPI de la API REST.
- Diagramas de arquitectura y flujo del agente.
- Pruebas automatizadas y pipeline CI.
- Ejemplos reproducibles de conversaciones y resultados.
- Breve documento de decisiones arquitectónicas (ADRs), cuando corresponda.
- Evaluación básica de respuestas, herramientas, costos y seguridad.
- Capturas o video corto del simulador y, posteriormente, de WhatsApp.
- Instrucciones para levantar el proyecto sin consumir servicios pagos salvo que se indique de forma transparente qué requiere credenciales/costo.

## 17. Resumen de restricciones y prioridades

**No negociable actualmente:** Python + FastAPI; plataforma multiempresa configurable; agente transaccional; API REST + documentos/RAG; memoria útil de hasta tres conversaciones previas; simulador antes de WhatsApp; desarrollo local con Docker antes de AWS; costos bajos; GitHub como portafolio técnico.

**Prioridad de ingeniería:** primero comprender y demostrar la ejecución de herramientas; después ampliar a multiempresa, memoria, RAG y operaciones; por último integraciones externas y despliegue.

**Principio rector:** construir un proyecto pequeño pero convincente y extensible, con funcionalidades verificables, en lugar de una plataforma aparentemente completa cuya complejidad impida terminarla o explicarla.
