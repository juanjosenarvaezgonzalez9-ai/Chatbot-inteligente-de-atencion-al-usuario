# Product Backlog — HelpDesk AI

## 1. Visión del producto y criterios de priorización

**HelpDesk AI** busca brindar atención inmediata y confiable a usuarios finales mediante una base de conocimiento local administrable. La priorización del backlog sigue un enfoque incremental por dependencias técnicas:

- **Alta:** funcionalidades indispensables para habilitar la seguridad, la base de conocimiento y el flujo conversacional del MVP.
- **Media:** mejoras de analítica, trazabilidad complementaria y refinamiento para la entrega final académica.

## 2. Épicas del proyecto

| ID | Épica | Descripción | Sprint objetivo |
| :--- | :--- | :--- | :--- |
| **EP-01** | Fundación y seguridad | Estructura modular, configuración, manejo de errores, autenticación JWT y gestión de usuarios/roles. | Sprint 1 |
| **EP-02** | Base de conocimiento | Administración CRUD de categorías, preguntas frecuentes, preguntas alternativas y respuestas. | Sprint 2 |
| **EP-03** | Motor inteligente local | Búsqueda por palabras clave, vectorización TF-IDF, similitud coseno y recuperación de respuestas sin APIs de pago. | Sprint 3 |
| **EP-04** | Trazabilidad conversacional | Registro y consulta de conversaciones y mensajes entre el usuario y el chatbot. | Sprint 3 |
| **EP-05** | Analítica y entrega final | Dashboard administrativo con métricas reales, pruebas integrales y documentación final. | Sprint 4 |

## 3. Historias de usuario

| ID | Épica | Rol | Historia de usuario | Prioridad | Sprint | Criterios de aceptación |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HU-01** | EP-01 | Administrador / Desarrollador | Como equipo de desarrollo, queremos contar con la estructura base modular, entorno configurado y endpoint de salud para validar la comunicación inicial. | Alta | Sprint 1 | Existe `create_app()`, `/api/health` responde `200`, errores HTTP devuelven JSON en español y pasan las pruebas base. |
| **HU-02** | EP-01 | Usuario | Como usuario, quiero registrarme e iniciar sesión con correo y contraseña para acceder de forma segura al sistema. | Alta | Sprint 1 | Contraseña almacenada con hash, validación de correo único, login retorna JWT válido y pruebas con `pytest` aprobadas. |
| **HU-03** | EP-01 | Administrador | Como administrador, quiero que las rutas estén protegidas por rol para restringir las operaciones administrativas. | Alta | Sprint 1 | Usuarios con rol `usuario` reciben `403` en endpoints exclusivos de `administrador`; tokens inválidos devuelven `401`. |
| **HU-04** | EP-01 | Administrador | Como administrador, quiero gestionar el CRUD de usuarios para controlar cuentas activas y roles del sistema. | Alta | Sprint 1 | Endpoints para listar, crear, editar rol/estado y consultar usuarios persistidos en SQLite con validaciones reales. |
| **HU-05** | EP-02 | Administrador | Como administrador, quiero crear, editar, listar y desactivar categorías para organizar las preguntas frecuentes. | Alta | Sprint 2 | Nombre de categoría único, validaciones de longitud/vacíos y bloqueo o manejo seguro ante preguntas asociadas. |
| **HU-06** | EP-02 | Administrador | Como administrador, quiero gestionar el CRUD de preguntas frecuentes con sus palabras clave para estructurar la base de conocimiento. | Alta | Sprint 2 | Cada pregunta pertenece a una categoría existente, valida título obligatorio y se persiste en SQLite. |
| **HU-07** | EP-02 | Administrador | Como administrador, quiero agregar y eliminar preguntas alternativas asociadas a una pregunta principal para reconocer distintas formas de preguntar lo mismo. | Alta | Sprint 2 | Las variantes quedan vinculadas por clave foránea a `questions` y se reflejan en el cálculo de similitud. |
| **HU-08** | EP-02 | Administrador | Como administrador, quiero gestionar las respuestas de cada pregunta frecuente para mantener información actualizada y verificada. | Alta | Sprint 2 | Cada respuesta se vincula a una pregunta válida, permite marcar respuesta principal y soporta edición/estado activo. |
| **HU-09** | EP-03 | Usuario | Como usuario, quiero enviar una consulta en lenguaje natural al chatbot para recibir la respuesta más precisa disponible sin APIs externas. | Alta | Sprint 3 | El servicio combina palabras clave y TF-IDF + similitud coseno local sobre preguntas activas y retorna respuesta con nivel de confianza. |
| **HU-10** | EP-03 | Usuario | Como usuario, quiero recibir una respuesta orientadora cuando el chatbot no encuentre coincidencia suficiente para no quedar bloqueado. | Media | Sprint 3 | Si la similitud es menor al umbral configurado, el bot informa que no halló respuesta exacta y sugiere preguntas cercanas si aplican. |
| **HU-11** | EP-04 | Usuario | Como usuario, quiero que cada sesión con el chat se guarde como una conversación para consultar mi historial posteriormente. | Alta | Sprint 3 | Al iniciar o enviar mensajes se crea/actualiza la conversación en SQLite asociada al usuario autenticado. |
| **HU-12** | EP-04 | Usuario | Como usuario, quiero visualizar todos los mensajes enviados y recibidos en cada conversación para hacer seguimiento a mis dudas. | Alta | Sprint 3 | Cada mensaje guarda remitente (`usuario` o `bot`), contenido, marca de tiempo y pregunta coincidente si aplica. |
| **HU-13** | EP-05 | Administrador | Como administrador, quiero visualizar un dashboard con estadísticas clave para evaluar el uso y desempeño de la base de conocimiento. | Alta | Sprint 4 | El endpoint y vista muestran conteos reales desde SQLite (usuarios, categorías, preguntas, conversaciones, mensajes, tasa de acierto). |
| **HU-14** | EP-05 | Usuario / Administrador | Como usuario final, quiero operar todos los módulos desde una interfaz web en español clara y responsiva con Bootstrap 5. | Alta | Sprint 4 | Vistas de login, chat, historial y panel administrativo conectadas a la API real sin botones muertos. |
| **HU-15** | EP-05 | Equipo | Como equipo, queremos consolidar pruebas automatizadas de extremo a extremo en API y actualizar la documentación para la defensa académica. | Media | Sprint 4 | Suite completa de `pytest` sin fallos y `README.md` / `docs/` sincronizados con la implementación final. |

## 4. Planificación por Sprints (4 semanas)

| Semana | Sprint | Actividades y entregable |
| :--- | :--- | :--- |
| **Semana 1** | Sprint 1 | Estructura base (`HU-01`), configuración inicial, especificación SRS, Product Backlog y modelo MER. |
| **Semana 2** | Sprint 2 | Base de datos SQLite completa, API REST, autenticación/autorización (`HU-02`, `HU-03`), CRUDs (`HU-04` a `HU-08`), motor local del chatbot y conversaciones (`HU-09` a `HU-12`), API de dashboard (`HU-13`) y documentación de endpoints. **Entregable: backend funcional y base de datos.** |
| **Semana 3** | Sprint 3 | Construcción de interfaces en español con Bootstrap 5, integración frontend-API, validaciones y pruebas de integración (`HU-14`). **Entregable: aplicación integrada.** |
| **Semana 4** | Sprint 4 | Pruebas funcionales y de usabilidad, corrección de errores, despliegue y documentación de sustentación (`HU-15`). **Entregable: MVP funcionando.** |

## 5. Definición de Terminado (DoD)

1. Código implementado siguiendo la arquitectura modular (`models`, `services`, `routes`, `utils`).
2. Persistencia verificada en **SQLite** con validaciones reales y manejo de errores en español.
3. Interfaz web en español conectada al endpoint real, sin botones o formularios simulados.
4. Pruebas automatizadas escritas y aprobadas con `pytest -v`.
5. Documentación actualizada cuando el cambio impacte configuración, endpoints o estructura.
