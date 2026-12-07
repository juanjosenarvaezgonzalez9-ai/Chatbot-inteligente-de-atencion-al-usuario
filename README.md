# HelpDesk AI

Chatbot inteligente de atención al usuario desarrollado con arquitectura modular en **Python + Flask + SQLite** e integración con la **API de IA de Google Gemini (`google-genai`)** más respaldo local (**TF-IDF + similitud coseno con Scikit-learn**), seguridad de contenido multicapa y frontend responsivo en español (**HTML5, CSS3, JavaScript y Bootstrap 5**).

El motor conversacional combina respuestas naturales con **Google Gemini** apoyadas en la base de conocimiento local en SQLite, filtros de seguridad (`safety_service.py`) contra autolesión, contenido peligroso y pornografía, y conmutación automática al motor local TF-IDF cuando no hay clave configurada o sin conexión.

---

## Tecnologías principales

- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, python-dotenv, Waitress/Gunicorn
- **Inteligencia Artificial:** Google Gemini API (`google-genai`, `gemini-3.5-flash-lite`) + respaldo local Scikit-learn (TF-IDF `word` + `char_wb` y similitud coseno)
- **Seguridad:** JWT, hashing `werkzeug.security`, RBAC (`administrador` / `usuario`) y filtro de seguridad IA (`safety_service.py`)
- **Base de datos:** SQLite (7 tablas relacionales)
- **Frontend:** HTML5, CSS3 (temas claro y oscuro difuminados), JavaScript (ES6+), Bootstrap 5, menú lateral con historial y panel `⚙ Configuración`
- **Pruebas:** pytest (`38` pruebas automatizadas)
- **Control de versiones:** Git (`main` y `develop`)

---

## Estructura del proyecto

```text
HELPDESK_AI/
├── backend/
│   ├── app/
│   │   ├── config/         # Configuración por entornos (desarrollo, pruebas, producción)
│   │   ├── models/         # Modelos SQLAlchemy (SQLite)
│   │   ├── routes/         # Blueprints y endpoints REST (/api/*)
│   │   ├── services/       # Lógica de negocio y motor local TF-IDF / similitud coseno
│   │   ├── utils/          # Respuestas JSON estándar y manejo centralizado de errores
│   │   ├── __init__.py     # Application Factory (create_app)
│   │   └── extensions.py   # Instancias de db, jwt y cors
│   ├── instance/           # Almacenamiento local de la base de datos SQLite
│   └── run.py              # Punto de entrada del servidor Flask
├── frontend/
│   ├── assets/
│   │   ├── css/            # Hojas de estilo propias
│   │   └── js/             # Cliente API y lógica de interfaz
│   ├── pages/              # Vistas HTML de los módulos
│   └── index.html          # Página de inicio
├── docs/
│   └── arquitectura.md     # Documentación técnica y hoja de ruta
├── tests/
│   ├── conftest.py         # Fixtures de pytest
│   └── test_health.py      # Pruebas iniciales de estado, errores y frontend
├── .env.example            # Plantilla de variables de entorno
├── .gitignore
├── pytest.ini
├── requirements.txt
└── README.md
```

---

## Requisitos previos

- Python 3.10 o superior
- Git

---

## Instalación paso a paso (Windows PowerShell)

1. **Clonar o ubicarse en la carpeta del proyecto:**
   ```powershell
   cd HELPDESK_AI
   ```

2. **Crear y activar el entorno virtual:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
   *(En CMD: `.venv\Scripts\activate.bat` | En Linux/macOS: `source .venv/bin/activate`)*

3. **Instalar dependencias:**
   ```powershell
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Ajusta las claves en `.env` si lo deseas para tu entorno local.

---

## Ejecución del proyecto

1. **Crear un usuario administrador inicial (opcional, recomendado la primera vez):**
   ```powershell
   python backend/create_admin.py
   ```
   *(También admite argumentos: `python backend/create_admin.py --name "Admin" --email "admin@ejemplo.com"`).*

2. **Cargar base de conocimiento de demostración (opcional, idempotente):**
   ```powershell
   python backend/seed_demo.py
   ```
   *(Inserta 4 categorías, 8 preguntas frecuentes, 16 preguntas alternativas y 8 respuestas sin duplicar si se vuelve a ejecutar).*

3. **Iniciar el servidor Flask (desarrollo) o Waitress (producción local WSGI):**
   ```powershell
   # Modo desarrollo
   python backend/run.py

   # Modo servidor WSGI de producción (Waitress)
   python backend/wsgi.py
   ```

Luego abre tu navegador en:

- **Interfaz principal:** `http://127.0.0.1:5000`
- **Acceso / Registro:** `http://127.0.0.1:5000/pages/auth.html`
- **Chatbot e historial:** `http://127.0.0.1:5000/pages/chat.html`
- **Dashboard estadístico (Administrador):** `http://127.0.0.1:5000/pages/dashboard.html`
- **Base de conocimiento (Administrador):** `http://127.0.0.1:5000/pages/knowledge.html`
- **Gestión de categorías (Administrador):** `http://127.0.0.1:5000/pages/categories.html`
- **Gestión de usuarios (Administrador):** `http://127.0.0.1:5000/pages/users.html`
- **Endpoint de estado:** `http://127.0.0.1:5000/api/health`

### Endpoints implementados (Sprint 2 completo)

Consulta la especificación detallada con cuerpos JSON, parámetros y respuestas en [`docs/endpoints.md`](docs/endpoints.md):

- **Salud:** `GET /api/health`
- **Autenticación:** `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- **Usuarios (`administrador`):** `GET|POST /api/users`, `GET|PUT|DELETE /api/users/<id>`
- **Categorías:** `GET /api/categories`, `GET /api/categories/<id>`, `POST /api/categories`, `PUT|DELETE /api/categories/<id>`
- **Preguntas y Alternativas:** `GET|POST /api/questions`, `GET|PUT|DELETE /api/questions/<id>`, `GET|POST /api/questions/<id>/alternatives`, `PUT|DELETE /api/alternatives/<id>`
- **Respuestas:** `GET|POST /api/answers`, `GET|POST /api/questions/<id>/answers`, `GET|PUT|DELETE /api/answers/<id>`
- **Chatbot local:** `POST /api/chatbot/ask`, `GET /api/chatbot/search`
- **Conversaciones y Mensajes:** `GET|POST /api/conversations`, `GET /api/conversations/<id>`, `GET /api/conversations/<id>/messages`, `PATCH|PUT /api/conversations/<id>/close`
- **Dashboard (`administrador`):** `GET /api/dashboard/stats`

---

## Ejecución de pruebas automatizadas

```powershell
pytest -v
```

---

## Documentación técnica del proyecto

- [`docs/arquitectura.md`](docs/arquitectura.md) — Arquitectura modular, roles, motor local TF-IDF y plan de 4 semanas.
- [`docs/srs.md`](docs/srs.md) — Especificación de Requisitos de Software (funcionales y no funcionales).
- [`docs/product-backlog.md`](docs/product-backlog.md) — Épicas, historias de usuario, sprints y Definition of Done.
- [`docs/mer.dbml`](docs/mer.dbml) — Modelo Entidad-Relación de las 7 tablas en SQLite.
- [`docs/endpoints.md`](docs/endpoints.md) — Documentación detallada de todos los endpoints REST.
- [`docs/pruebas-y-usabilidad.md`](docs/pruebas-y-usabilidad.md) — Estrategia de pruebas, auditoría de usabilidad y correcciones.
- [`docs/despliegue.md`](docs/despliegue.md) — Guía de despliegue con Waitress (Windows/local) y Gunicorn (Linux/PaaS).
- [`docs/sustentacion.md`](docs/sustentacion.md) — Guion y puntos clave para la sustentación académica del MVP.

---

## Hoja de ruta (4 semanas)

1. **Semana 1 (Sprint 1):** Estructura base, configuración inicial y documentación (`SRS`, `Product Backlog`, `MER`, `Arquitectura`).
2. **Semana 2 (Sprint 2):** Base de datos SQLite (7 tablas), API REST completa, autenticación/autorización JWT, CRUDs, chatbot local TF-IDF/similitud coseno, dashboard API y documentación de endpoints.
3. **Semana 3 (Sprint 3):** Desarrollo e integración completa del frontend en español (Bootstrap 5), validaciones y pruebas de integración.
4. **Semana 4 (Sprint 4):** Pruebas funcionales y de usabilidad, corrección de errores, despliegue y sustentación del MVP.
