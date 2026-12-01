# Especificación de Requisitos de Software (SRS) — HelpDesk AI

## 1. Propósito y alcance

**HelpDesk AI** es un sistema web cliente-servidor de atención automatizada al usuario basado en una **base de conocimiento local**. Su propósito es ofrecer respuestas rápidas, consistentes y trazables a preguntas frecuentes sin depender de APIs externas de inteligencia artificial de pago.

El alcance corresponde a un **Producto Mínimo Viable (MVP)** académico planificado para cuatro semanas, con persistencia en **SQLite**, API REST modular en **Python + Flask**, motor de recuperación local (**palabras clave + TF-IDF y similitud coseno con Scikit-learn**) e interfaz web en español con **HTML5, CSS3, JavaScript y Bootstrap 5**.

## 2. Actores y roles

El sistema contempla dos roles principales con permisos diferenciados:

- **Administrador:** gestiona usuarios, categorías, preguntas frecuentes, preguntas alternativas y respuestas de la base de conocimiento, además de consultar el dashboard con estadísticas globales de uso y efectividad.
- **Usuario:** se autentica en la plataforma, realiza consultas al chatbot, revisa su historial de conversaciones y visualiza los mensajes registrados en cada sesión.

## 3. Requisitos funcionales

| ID | Módulo | Requisito funcional |
| :--- | :--- | :--- |
| **RF-01** | Autenticación | El sistema debe permitir el registro e inicio de sesión mediante correo electrónico y contraseña, emitiendo tokens **JWT**. |
| **RF-02** | Autenticación | El sistema debe almacenar las contraseñas aplicando **hashing seguro** antes de persistirlas en SQLite (nunca en texto plano). |
| **RF-03** | Seguridad / Roles | El sistema debe validar el rol del usuario autenticado (**Administrador** o **Usuario**) para autorizar o denegar el acceso a rutas protegidas. |
| **RF-04** | Usuarios | El Administrador debe poder listar, crear, consultar, actualizar y desactivar/eliminar usuarios registrados. |
| **RF-05** | Categorías | El Administrador debe poder gestionar el CRUD completo de categorías temáticas (nombre único, descripción y estado activo). |
| **RF-06** | Preguntas frecuentes | El Administrador debe poder crear, listar, editar y desactivar/eliminar preguntas principales asociadas a una categoría y palabras clave. |
| **RF-07** | Preguntas alternativas | El Administrador debe poder registrar, consultar y eliminar múltiples formulaciones o preguntas alternativas vinculadas a una pregunta frecuente para ampliar la cobertura del motor de búsqueda. |
| **RF-08** | Respuestas | El Administrador debe poder crear, actualizar, consultar y activar/desactivar respuestas asociadas a cada pregunta frecuente. |
| **RF-09** | Chatbot | El sistema debe procesar consultas en lenguaje natural del usuario mediante normalización, coincidencia por palabras clave y **TF-IDF + similitud coseno** local sobre preguntas principales y alternativas. |
| **RF-10** | Chatbot | Cuando ninguna coincidencia supere el umbral mínimo de confianza, el chatbot debe responder con un mensaje claro en español y sugerencias relacionadas si existen. |
| **RF-11** | Conversaciones | El sistema debe registrar cada sesión de conversación asociada al usuario autenticado, incluyendo título, estado y marcas de tiempo. |
| **RF-12** | Mensajes | El sistema debe almacenar cada mensaje emitido por el usuario y cada respuesta generada por el chatbot junto con la pregunta coincidente y su puntuación de confianza. |
| **RF-13** | Dashboard | El Administrador debe poder visualizar estadísticas del sistema (total de usuarios, categorías, preguntas, conversaciones, mensajes, preguntas más consultadas y tasa de acierto). |
| **RF-14** | Validaciones y errores | Todos los endpoints deben validar campos obligatorios, tipos, formatos y duplicados, devolviendo mensajes de error claros en español y formato JSON uniforme. |

## 4. Requisitos no funcionales

| ID | Categoría | Requisito no funcional |
| :--- | :--- | :--- |
| **RNF-01** | Seguridad | Las rutas protegidas deben exigir encabezado `Authorization: Bearer <token>` válido y verificar expiración e integridad mediante `Flask-JWT-Extended`. |
| **RNF-02** | Independencia | La aplicación debe operar completamente en entorno local **sin APIs de IA de pago** ni servicios externos obligatorios para responder consultas. |
| **RNF-03** | Persistencia | Toda la información operativa debe almacenarse en **SQLite** mediante `Flask-SQLAlchemy`, evitando operaciones CRUD simuladas o datos en memoria volátil en producción/desarrollo. |
| **RNF-04** | Usabilidad | Toda la interfaz de usuario, mensajes de estado y respuestas de error visibles deben estar redactados en **español** y diseñarse de forma responsiva con **Bootstrap 5**. |
| **RNF-05** | Mantenibilidad | El backend debe mantener separación modular (`config/`, `models/`, `services/`, `routes/`, `utils/`) siguiendo el patrón Application Factory. |
| **RNF-06** | Calidad y pruebas | Cada módulo implementado debe contar con pruebas automatizadas ejecutables con `pytest` usando base de datos aislada en memoria. |
| **RNF-07** | Interoperabilidad | La API REST debe responder con una estructura JSON consistente (`success`, `message`, `data` o `details`) y habilitar CORS controlado mediante `Flask-CORS`. |
| **RNF-08** | Documentación | El repositorio debe mantener actualizados `README.md`, la arquitectura, el backlog y el modelo entidad-relación para facilitar su presentación académica. |

## 5. Restricciones técnicas y de negocio

- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, python-dotenv y Scikit-learn.
- **Base de datos:** SQLite (archivo local en `backend/instance/` para desarrollo y `:memory:` para pruebas).
- **Frontend:** HTML5, CSS3, JavaScript (ES6+) y Bootstrap 5, sin botones sin funcionalidad real.
- **Control de versiones:** Git con trabajo incremental módulo por módulo.
- **Plazo:** desarrollo estructurado en cuatro semanas académicas.

## 6. Criterios generales de aceptación

1. Ningún módulo se considera terminado sin conexión real a SQLite y validaciones de entrada en backend.
2. Ningún elemento interactivo de la interfaz puede permanecer inactivo o simulado sin endpoint real.
3. Todas las pruebas automatizadas existentes y nuevas deben aprobar (`pytest -v`) antes de avanzar al siguiente módulo.
