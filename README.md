# HelpDesk AI

Chatbot inteligente de atención al usuario desarrollado con arquitectura modular en **Python + Flask + SQLite** y frontend con **HTML5, CSS3, JavaScript y Bootstrap 5**, **sin utilizar APIs de IA de pago**.

El motor conversacional funcionará mediante una base de conocimiento local, búsqueda por palabras clave y similitud de texto (TF-IDF + similitud coseno con Scikit-learn).

---

## Tecnologías principales

- **Backend:** Python 3, Flask, Flask-SQLAlchemy, Flask-JWT-Extended, Flask-CORS, python-dotenv
- **Procesamiento local de texto:** Scikit-learn (TF-IDF y similitud coseno)
- **Base de datos:** SQLite
- **Frontend:** HTML5, CSS3, JavaScript (ES6+), Bootstrap 5
- **Pruebas:** pytest
- **Control de versiones:** Git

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

Con el entorno virtual activado:

```powershell
python backend/run.py
```

Luego abre tu navegador en:

- **Interfaz web:** `http://127.0.0.1:5000`
- **Endpoint de estado:** `http://127.0.0.1:5000/api/health`

---

## Ejecución de pruebas automatizadas

```powershell
pytest -v
```

---

## Hoja de ruta (4 semanas)

1. **Semana 1:** Estructura base, configuración, manejo de errores + **Módulo de Usuarios, Roles y Autenticación (JWT + hashing)**.
2. **Semana 2:** **Categorías, Preguntas frecuentes, Preguntas alternativas y Respuestas** (CRUD completo conectado a SQLite).
3. **Semana 3:** **Motor local de Chatbot (palabras clave + TF-IDF + similitud coseno), Conversaciones y Mensajes**.
4. **Semana 4:** **Dashboard con estadísticas**, validaciones finales, pruebas integrales y documentación académica.
