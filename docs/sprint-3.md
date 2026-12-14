# Documento de Entregable — Sprint 3 (Semana 3)
## HelpDesk AI — Aplicación Integrada (Frontend + API REST + Pruebas de Integración)

| Campo | Detalle |
| :--- | :--- |
| **Proyecto** | HelpDesk AI — Asistente Inteligente de Atención al Usuario |
| **Sprint** | Sprint 3 (Semana 3) |
| **Entregable principal** | **Aplicación integrada** (Frontend en español con Bootstrap 5 + integración completa con API REST + validaciones + pruebas de integración) |
| **Repositorio oficial** | https://github.com/juanjosenarvaezgonzalez9-ai/Chatbot-inteligente-de-atencion-al-usuario |
| **Estado del entregable** | Completado y verificado (`39/39` pruebas automatizadas aprobadas con `pytest`) |

---

## 1. Objetivo del Sprint 3

Construir e integrar por completo la interfaz web en español (**HTML5, CSS3, JavaScript ES6+ y Bootstrap 5**) con la **API REST en Flask y SQLite**, garantizando validaciones reales en cliente y servidor, control de acceso por roles (RBAC), flujo conversacional completo con trazabilidad en base de datos y **pruebas de integración automatizadas de extremo a extremo**.

---

## 2. Qué exige el Sprint 3 (Alcance Oficial)

De acuerdo con el `Product Backlog` (`docs/product-backlog.md`), la `Arquitectura` (`docs/arquitectura.md`) y el `SRS` (`docs/srs.md`), el Sprint 3 exige los siguientes componentes:

1. **Construcción completa de las 7 vistas frontend en español (Bootstrap 5):**
   - Diseño limpio, responsivo y coherente en todas las pantallas (escritorio y móvil).
   - Navegación unificada mediante barra superior y menú lateral deslizable (`navbar.js`).
   - Temas **claro y oscuro** difuminados y panel de configuración de usuario.
2. **Integración real Frontend ↔ API REST (`/api/*`):**
   - Cliente HTTP centralizado (`frontend/assets/js/api.js`) con envío automático de token **JWT** (`Authorization: Bearer <token>`), manejo de expiración de sesión y mensajes de error en español.
   - Sin botones muertos ni datos quemados: todas las acciones persisten y leen datos reales desde **SQLite**.
3. **Flujo conversacional y motor inteligente integrado (`EP-03` y `EP-04`):**
   - Envío de consultas en lenguaje natural al chatbot y visualización de respuestas con nivel de confianza y fuente.
   - Motor híbrido: **Google Gemini** apoyado en la base de conocimiento local + respaldo automático **TF-IDF + similitud coseno** (`scikit-learn`) + filtro de seguridad (`safety_service.py`).
   - Respuesta orientadora y sugerencias cuando la similitud es inferior al umbral configurado.
   - Historial de conversaciones y mensajes persistidos en SQLite con remitente (`usuario` / `bot`), contenido y marca de tiempo.
4. **Validaciones en cliente y servidor + Control de acceso por roles (RBAC):**
   - Validación de campos obligatorios, formatos de correo, contraseñas mínimas y nombres únicos.
   - Redirección automática según rol (`usuario` → Chat; `administrador` → Dashboard y módulos administrativos).
   - Protección contra acceso no autorizado (`401` sin token / token inválido, `403` sin rol de administrador).
5. **Pruebas de integración automatizadas:**
   - Verificación automática de carga HTTP `200` de las 7 vistas HTML y todos los recursos estáticos (CSS y JS).
   - Flujo integrado de extremo a extremo: *Base de conocimiento → Registro/Login de usuario → Consulta al Chatbot → Historial → Dashboard estadístico*.

---

## 3. Historias de Usuario y Criterios de Aceptación del Sprint 3

| ID | Épica | Rol | Historia de Usuario | Prioridad | Criterios de Aceptación | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **HU-09** | EP-03 | Usuario | Enviar una consulta en lenguaje natural al chatbot para recibir la respuesta más precisa disponible. | Alta | Combina palabras clave, TF-IDF + similitud coseno local (y Gemini si hay clave) sobre preguntas activas, retornando respuesta y nivel de confianza. | Cumplido |
| **HU-10** | EP-03 | Usuario | Recibir una respuesta orientadora cuando no exista coincidencia suficiente para no quedar bloqueado. | Media | Si la similitud es menor al umbral configurado, el bot informa que no halló respuesta exacta y sugiere preguntas cercanas si aplican. | Cumplido |
| **HU-11** | EP-04 | Usuario | Guardar cada sesión del chat como una conversación para consultar el historial posteriormente. | Alta | Al iniciar o enviar mensajes se crea/actualiza la conversación en SQLite asociada al usuario autenticado. | Cumplido |
| **HU-12** | EP-04 | Usuario | Visualizar todos los mensajes enviados y recibidos en cada conversación para hacer seguimiento a mis dudas. | Alta | Cada mensaje guarda remitente (`usuario` o `bot`), contenido, marca de tiempo y pregunta coincidente si aplica. | Cumplido |
| **HU-14** | EP-05 | Usuario / Admin | Operar todos los módulos desde una interfaz web en español clara y responsiva con Bootstrap 5. | Alta | Todas las vistas (inicio, acceso, chat, historial, dashboard, base de conocimiento, categorías y usuarios) conectadas a la API real sin botones muertos. | Cumplido |
| **HU-16 a HU-20** | EP-05 / EP-06 | Usuario / Admin | Historial consultable, dashboard estadístico integrado, temas claro/oscuro, menú lateral y panel de configuración. | Media / Alta | Navegación fluida, métricas reales desde SQLite, cambio de tema persistido y accesibilidad visual verificada. | Cumplido |

---

## 4. Matriz de Vistas Frontend e Integración con la API REST

| Vista HTML | Controlador JS | Acceso / Rol | Endpoints REST integrados |
| :--- | :--- | :--- | :--- |
| `frontend/index.html` | `app.js`, `navbar.js`, `api.js` | Público / Autenticado | `GET /api/health`, `GET /api/auth/me` |
| `frontend/pages/auth.html` | `auth.js`, `api.js` | Público | `POST /api/auth/login`, `POST /api/auth/register`, `GET /api/auth/me` |
| `frontend/pages/chat.html` | `chat.js`, `navbar.js`, `api.js` | Usuario / Administrador | `POST /api/chatbot/ask`, `GET /api/conversations`, `GET /api/conversations/<id>`, `DELETE /api/conversations/<id>` |
| `frontend/pages/dashboard.html` | `dashboard.js`, `navbar.js`, `api.js` | Administrador | `GET /api/dashboard/summary` |
| `frontend/pages/knowledge.html` | `knowledge.js`, `navbar.js`, `api.js` | Administrador | `GET/POST/PUT/DELETE /api/questions`, `/api/questions/<id>/alternatives`, `/api/questions/<id>/answers`, `GET /api/categories` |
| `frontend/pages/categories.html` | `categories.js`, `navbar.js`, `api.js` | Administrador | `GET/POST/PUT/DELETE /api/categories` |
| `frontend/pages/users.html` | `users.js`, `navbar.js`, `api.js` | Administrador | `GET/POST/PUT/DELETE /api/users` |

---

## 5. Validaciones Implementadas

### En Frontend (JavaScript / HTML5)
- Validación de campos obligatorios antes de enviar formularios (`login`, `register`, categorías, preguntas, alternativas, respuestas, usuarios y mensajes de chat).
- Bloqueo temporal de botones de envío (`disabled`) durante peticiones en curso para evitar envíos duplicados.
- Alertas visuales contextuales en español (`alert-success`, `alert-danger`, `alert-warning`).
- Protección de vistas privadas: si no existe token válido o el rol no corresponde, se redirige automáticamente.

### En Backend (Flask / SQLAlchemy / `validators.py`)
- Validación estricta de tipos, longitudes mínimas/máximas, formato de correo y unicidad en base de datos.
- Respuestas JSON uniformes (`success`, `message`, `data`) con códigos HTTP semánticos (`200`, `201`, `400`, `401`, `403`, `404`, `409`).
- Filtro de seguridad en consultas del chatbot (`safety_service.py`) para bloquear contenido de riesgo o inapropiado.

---

## 6. Pruebas de Integración y Verificación

Archivo principal de integración: **`tests/test_integration.py`**

Pruebas clave cubiertas:
1. **`test_all_frontend_pages_and_assets_load`**: valida que las 7 vistas HTML (`/`, `/pages/auth.html`, `/pages/users.html`, `/pages/categories.html`, `/pages/knowledge.html`, `/pages/chat.html`, `/pages/dashboard.html`) y los 10 archivos estáticos (`styles.css`, `api.js`, `navbar.js`, `app.js`, `auth.js`, `users.js`, `categories.js`, `knowledge.js`, `chat.js`, `dashboard.js`) respondan **HTTP 200**.
2. **`test_full_application_end_to_end_flow`**: valida el recorrido completo de extremo a extremo desde la creación de categoría/pregunta/alternativa/respuesta por un administrador, registro e inicio de sesión de usuario, consulta al chatbot con coincidencia real, consulta de historial de conversación y verificación de métricas actualizadas en el dashboard.

### Comando de ejecución y resultado verificado

```powershell
pytest -v
```

- **Resultado actual:** `39 passed` (100% de la suite aprobada sin errores).

---

## 7. Definición de Terminado (DoD) — Checklist Sprint 3

- [x] Código implementado siguiendo la arquitectura modular (`models`, `services`, `routes`, `utils`) y frontend desacoplado (`pages`, `assets/js`, `assets/css`).
- [x] Las 7 vistas web en español con Bootstrap 5 cargan correctamente (`HTTP 200`) y son responsivas.
- [x] Integración completa Frontend ↔ API REST sin botones ni datos simulados.
- [x] Persistencia real en SQLite con validaciones en cliente/servidor y mensajes de error en español.
- [x] Control de acceso por roles (`usuario` / `administrador`) verificado.
- [x] Pruebas de integración y suite completa aprobadas (`39 passed` en `pytest`).
- [x] Código sincronizado y respaldado en GitHub (`main`).

---

## 8. Cómo ejecutar y verificar el entregable del Sprint 3

```powershell
# 1. Activar entorno virtual
.\.venv\Scripts\Activate.ps1

# 2. (Opcional) Crear admin y cargar base de conocimiento demo
python backend/create_admin.py
python backend/seed_demo.py

# 3. Ejecutar suite de pruebas (unitarias + integración + usabilidad)
pytest -v

# 4. Iniciar la aplicación integrada
python backend/run.py
```

Abrir en el navegador: **`http://127.0.0.1:5000`**
