# Guía de Sustentación Académica — HelpDesk AI

## 1. Presentación del problema y objetivo

**HelpDesk AI** resuelve la necesidad de ofrecer atención rápida, natural, segura y trazable a dudas frecuentes de una organización, combinando **Python + Flask + SQLite** con la **API de Google Gemini (`google-genai`)** y un **motor local TF-IDF (`scikit-learn`)** de respaldo automático.

## 2. Puntos clave de arquitectura y seguridad

- **Arquitectura modular por capas (Flask Application Factory):**
  - `models/`: 7 entidades relacionales en SQLite (`users`, `categories`, `questions`, `alternative_questions`, `answers`, `conversations`, `messages`).
  - `services/`: lógica de negocio, validaciones y motor local de NLP.
  - `routes/`: Blueprints REST bajo `/api/*` con respuestas JSON uniformes.
  - `utils/`: decoradores JWT/RBAC, validadores y manejador centralizado de errores.
- **Seguridad implementada:**
  - Contraseñas almacenadas con hashing mediante `werkzeug.security`.
  - Autenticación stateless con **JWT** (`Flask-JWT-Extended`) y verificación de usuario activo en base de datos en cada petición protegida.
  - Autorización por roles (`administrador` vs `usuario`) y aislamiento de conversaciones por propietario.
  - Registro público restringido siempre al rol `usuario`.

## 3. Cómo funciona el motor híbrido (Seguridad + Gemini API + Respaldo Local)

El flujo de atención combina tres servicios coordinados:

1. **Seguridad multicapa ([safety_service.py](../backend/app/services/safety_service.py)):** bloquea de inmediato cualquier consulta relacionada con suicidio/autolesión (mostrando líneas de ayuda 106, 192 opción 4 y 123), violencia/peligro contra la vida y pornografía antes de llamar a la IA, reforzado con `safety_settings` (`BLOCK_LOW_AND_ABOVE`) en Gemini.
2. **Motor local en español ([chatbot_service.py](../backend/app/services/chatbot_service.py)):** normaliza el texto (`NFKD`), evalúa palabras clave y calcula similitud coseno con `TfidfVectorizer` dual (`word` 1–2 y `char_wb` 3–5) sobre las preguntas principales y alternativas en SQLite.
3. **Asistencia conversacional con Google Gemini ([gemini_service.py](../backend/app/services/gemini_service.py)):** utiliza `gemini-3.5-flash-lite` con la fecha/hora actual del sistema, el historial reciente y los 5 artículos más relevantes de SQLite. Si no hay clave configurada o falla la red, responde automáticamente con el motor local.

## 4. Guion sugerido de demostración en vivo (8–10 minutos)

1. **Preparación previa:**
   ```powershell
   .\.venv\Scripts\python.exe backend/create_admin.py
   .\.venv\Scripts\python.exe backend/seed_demo.py
   .\.venv\Scripts\python.exe backend/wsgi.py
   ```
2. **Verificación inicial (`/`):** mostrar la página de inicio y pulsar **"Verificar conexión con el servidor"** (`/api/health`).
3. **Panel administrativo (`/pages/auth.html` -> `/pages/dashboard.html`):**
   - Iniciar sesión como administrador.
   - Mostrar KPIs iniciales en el **Dashboard**.
   - Navegar a **Categorías** y **Base de Conocimiento**, abrir una pregunta y mostrar sus **Preguntas alternativas** y **Respuestas** (o crear una pregunta nueva en vivo).
4. **Experiencia de usuario final (`/pages/chat.html`):**
   - Registrarse como nuevo usuario estándar (mostrando que no ve los menús administrativos).
   - Realizar una búsqueda en **Búsqueda Inteligente (Local)** y enviar preguntas formuladas con palabras distintas a las del título (demostrando el uso de **alternativas + TF-IDF**).
   - Enviar una pregunta fuera de tema para mostrar el **mensaje de respaldo** y el registro de puntuación de confianza.
   - Cerrar la conversación y verificar que el sistema bloquea nuevos mensajes en una conversación cerrada.
5. **Cierre analítico (`/pages/dashboard.html`):** volver al administrador, pulsar **"Actualizar datos"** y mostrar cómo aumentaron en tiempo real las conversaciones, los mensajes, la tasa de acierto y el **Top 5 preguntas más consultadas**.
6. **Respaldo de calidad:** ejecutar `pytest -v` en consola mostrando la aprobación total de la suite automatizada.
