# Documentación de Endpoints REST — HelpDesk AI

## 1. Convenciones generales

- **Prefijo base:** todas las rutas de la API utilizan el prefijo `/api`.
- **Formato de intercambio:** `application/json` en peticiones de escritura (`POST`, `PUT`, `PATCH`) y en todas las respuestas.
- **Autenticación:** las rutas protegidas requieren el encabezado HTTP:
  ```text
  Authorization: Bearer <access_token>
  ```
- **Estructura uniforme de respuesta exitosa:**
  ```json
  {
    "success": true,
    "message": "Descripción en español del resultado.",
    "data": {}
  }
  ```
- **Estructura uniforme de error:**
  ```json
  {
    "success": false,
    "message": "Descripción clara del error en español.",
    "details": null
  }
  ```
- **Códigos HTTP principales:** `200` (OK), `201` (Creado), `400` (Validación / solicitud inválida), `401` (No autenticado / token inválido o expirado), `403` (Sin permisos por rol o propietario), `404` (No encontrado), `409` (Conflicto / registro duplicado), `500` (Error interno).

---

## 2. Resumen general de endpoints

| Módulo | Método | Ruta | Acceso | Descripción |
| :--- | :--- | :--- | :--- | :--- |
| **Salud** | `GET` | `/api/health` | Público | Verifica que el servidor Flask esté operativo. |
| **Autenticación** | `POST` | `/api/auth/register` | Público | Registra un usuario estándar (`usuario`) y emite JWT. |
| **Autenticación** | `POST` | `/api/auth/login` | Público | Autentica credenciales y retorna JWT. |
| **Autenticación** | `GET` | `/api/auth/me` | Autenticado | Obtiene el perfil del usuario autenticado. |
| **Usuarios** | `GET` | `/api/users` | Administrador | Lista usuarios con filtros (`role`, `is_active`, `search`). |
| **Usuarios** | `POST` | `/api/users` | Administrador | Crea un usuario asignando rol y estado. |
| **Usuarios** | `GET` | `/api/users/<id>` | Administrador | Consulta el detalle de un usuario por ID. |
| **Usuarios** | `PUT` | `/api/users/<id>` | Administrador | Actualiza datos, contraseña, rol o estado activo. |
| **Usuarios** | `DELETE` | `/api/users/<id>` | Administrador | Desactiva lógicamente a un usuario. |
| **Categorías** | `GET` | `/api/categories` | Autenticado | Lista categorías (`is_active`, `search`). |
| **Categorías** | `GET` | `/api/categories/<id>` | Autenticado | Obtiene el detalle de una categoría. |
| **Categorías** | `POST` | `/api/categories` | Administrador | Crea una nueva categoría. |
| **Categorías** | `PUT` | `/api/categories/<id>` | Administrador | Actualiza nombre, descripción o estado. |
| **Categorías** | `DELETE` | `/api/categories/<id>` | Administrador | Desactiva lógicamente una categoría. |
| **Preguntas** | `GET` | `/api/questions` | Autenticado | Lista FAQs (`category_id`, `is_active`, `search`). |
| **Preguntas** | `GET` | `/api/questions/<id>` | Autenticado | Detalle de FAQ incluyendo alternativas y respuestas. |
| **Preguntas** | `POST` | `/api/questions` | Administrador | Crea una pregunta frecuente en categoría activa. |
| **Preguntas** | `PUT` | `/api/questions/<id>` | Administrador | Actualiza categoría, título, palabras clave o estado. |
| **Preguntas** | `DELETE` | `/api/questions/<id>` | Administrador | Desactiva lógicamente una pregunta frecuente. |
| **Alternativas** | `GET` | `/api/questions/<id>/alternatives` | Autenticado | Lista formulaciones alternativas de una pregunta. |
| **Alternativas** | `POST` | `/api/questions/<id>/alternatives` | Administrador | Agrega una pregunta alternativa a una FAQ. |
| **Alternativas** | `PUT` | `/api/alternatives/<id>` | Administrador | Edita el texto de una pregunta alternativa. |
| **Alternativas** | `DELETE` | `/api/alternatives/<id>` | Administrador | Elimina una pregunta alternativa. |
| **Respuestas** | `GET` | `/api/answers` | Autenticado | Lista respuestas (`question_id`, `is_active`). |
| **Respuestas** | `GET` | `/api/questions/<id>/answers` | Autenticado | Lista respuestas de una pregunta específica. |
| **Respuestas** | `POST` | `/api/answers` | Administrador | Crea una respuesta indicando `question_id` en JSON. |
| **Respuestas** | `POST` | `/api/questions/<id>/answers` | Administrador | Crea una respuesta vinculada a la pregunta en ruta. |
| **Respuestas** | `GET` | `/api/answers/<id>` | Autenticado | Obtiene una respuesta por ID. |
| **Respuestas** | `PUT` | `/api/answers/<id>` | Administrador | Actualiza contenido, `is_primary` o estado activo. |
| **Respuestas** | `DELETE` | `/api/answers/<id>` | Administrador | Desactiva lógicamente una respuesta. |
| **Chatbot** | `POST` | `/api/chatbot/ask` | Autenticado | Procesa consulta local, guarda mensajes y responde. |
| **Chatbot** | `GET` | `/api/chatbot/search` | Autenticado | Búsqueda inteligente directa (`q`, `limit`) sin guardar chat. |
| **Conversaciones** | `GET` | `/api/conversations` | Autenticado | Lista conversaciones propias (o todas si es administrador). |
| **Conversaciones** | `POST` | `/api/conversations` | Autenticado | Crea una nueva conversación abierta. |
| **Conversaciones** | `GET` | `/api/conversations/<id>` | Propietario / Admin | Obtiene una conversación con su historial de mensajes. |
| **Conversaciones** | `GET` | `/api/conversations/<id>/messages` | Propietario / Admin | Lista los mensajes de una conversación. |
| **Conversaciones** | `PATCH` / `PUT` | `/api/conversations/<id>/close` | Propietario / Admin | Cierra una conversación abierta (`status = "cerrada"`). |
| **Dashboard** | `GET` | `/api/dashboard/stats` | Administrador | Retorna métricas reales consolidadas desde SQLite. |

---

## 3. Detalle por módulo

### 3.1 Salud del servicio
- **`GET /api/health`**
  - **Respuesta `200`:** `{"status": "ok", "service": "HelpDesk AI", "version": "0.1.0"}`.

### 3.2 Autenticación (`/api/auth`)
- **`POST /api/auth/register`**
  - **Body JSON:** `{"full_name": "...", "email": "...", "password": "..."}` (la contraseña exige mínimo 8 caracteres con letras y números; el rol asignado siempre es `"usuario"`).
  - **Respuesta `201`:** `{"access_token": "<jwt>", "user": {...}}`.
- **`POST /api/auth/login`**
  - **Body JSON:** `{"email": "...", "password": "..."}`.
  - **Respuesta `200`:** `{"access_token": "<jwt>", "user": {...}}` (`401` credenciales inválidas, `403` usuario inactivo).
- **`GET /api/auth/me`**
  - **Respuesta `200`:** `{"user": {...}}`.

### 3.3 Usuarios (`/api/users`) — Solo `administrador`
- **`GET /api/users`**
  - **Query params opcionales:** `role` (`administrador` | `usuario`), `is_active` (`true` | `false`), `search` (texto en nombre o correo).
- **`POST /api/users`**
  - **Body JSON:** `{"full_name": "...", "email": "...", "password": "...", "role": "usuario", "is_active": true}`.
- **`GET /api/users/<id>`**, **`PUT /api/users/<id>`**, **`DELETE /api/users/<id>`**
  - `PUT` acepta actualización parcial de `full_name`, `email`, `password`, `role`, `is_active` (impide auto-degradarse o auto-desactivarse).
  - `DELETE` realiza desactivación lógica (`is_active = false`).

### 3.4 Categorías (`/api/categories`)
- **`GET /api/categories`:** filtros opcionales `is_active` y `search`.
- **`POST /api/categories`** *(solo `administrador`)*: `{"name": "Soporte Técnico", "description": "...", "is_active": true}`.
- **`PUT /api/categories/<id>`** y **`DELETE /api/categories/<id>`** *(solo `administrador`)*.

### 3.5 Preguntas frecuentes, Alternativas y Respuestas
- **`POST /api/questions`** *(solo `administrador`)*:
  - **Body JSON:** `{"category_id": 1, "title": "¿Cómo restablecer mi contraseña?", "keywords": "clave, acceso, recuperar", "is_active": true}` (`keywords` acepta cadena separada por comas o arreglo de cadenas).
- **`GET /api/questions`:** filtros opcionales `category_id`, `is_active`, `search`.
- **`GET /api/questions/<id>`:** incluye `alternatives` y `answers`.
- **`POST /api/questions/<id>/alternatives`** *(solo `administrador`)*: `{"text": "Olvidé mi clave de ingreso"}`.
- **`PUT /api/alternatives/<id>`** y **`DELETE /api/alternatives/<id>`** *(solo `administrador`)*.
- **`POST /api/answers`** o **`POST /api/questions/<id>/answers`** *(solo `administrador`)*:
  - **Body JSON:** `{"question_id": 1, "content": "...", "is_primary": true, "is_active": true}` (solo una respuesta activa por pregunta mantiene `is_primary = true`).

### 3.6 Chatbot local (`/api/chatbot`)
- **`POST /api/chatbot/ask`**
  - **Body JSON:** `{"message": "No recuerdo mi clave", "conversation_id": 1}` (`conversation_id` es opcional; si se omite se crea una nueva conversación automáticamente).
  - **Respuesta `200`:**
    ```json
    {
      "success": true,
      "message": "Consulta procesada correctamente.",
      "data": {
        "conversation": {"id": 1, "title": "No recuerdo mi clave", "status": "abierta"},
        "user_message": {"id": 1, "sender_type": "usuario", "content": "No recuerdo mi clave"},
        "bot_message": {"id": 2, "sender_type": "bot", "content": "...", "matched_question_id": 1, "confidence_score": 1.0},
        "matched": true,
        "confidence_score": 1.0,
        "matched_question": {"id": 1, "title": "...", "category_name": "..."},
        "suggestions": []
      }
    }
    ```
- **`GET /api/chatbot/search?q=<consulta>&limit=5`**
  - Busca directamente en la base de conocimiento usando palabras clave + TF-IDF y similitud coseno local sin crear conversación ni mensajes.

### 3.7 Conversaciones y Mensajes (`/api/conversations`)
- **`GET /api/conversations`:** filtros opcionales `status` (`abierta` | `cerrada`) y `user_id` (solo administrador).
- **`POST /api/conversations`:** `{"title": "Consulta sobre cuenta"}` (`title` opcional).
- **`GET /api/conversations/<id>`:** detalle de la conversación y arreglo `messages` ordenado cronológicamente.
- **`GET /api/conversations/<id>/messages`:** listado de mensajes de la conversación.
- **`PATCH /api/conversations/<id>/close`** (también `PUT`): marca la conversación como `"cerrada"` y registra `ended_at`.

### 3.8 Dashboard (`/api/dashboard`) — Solo `administrador`
- **`GET /api/dashboard/stats`**
  - **Respuesta `200`:** retorna conteos reales en SQLite agrupados en `users`, `knowledge_base`, `conversations`, `messages` (incluyendo `match_rate` y `average_confidence`), `top_questions` (top 5) y `questions_by_category`.
