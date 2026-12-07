# Guía de Sustentación Académica — HelpDesk AI

## 1. Presentación del problema y objetivo

**HelpDesk AI** resuelve la necesidad de ofrecer atención rápida y estandarizada a dudas frecuentes de usuarios sin depender de APIs externas de inteligencia artificial de pago, garantizando privacidad de datos, control de costos y trazabilidad completa en una base de datos local (**SQLite**).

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

## 3. Cómo funciona el motor inteligente local (sin APIs de pago)

El servicio [chatbot_service.py](../backend/app/services/chatbot_service.py) combina tres técnicas locales:

1. **Normalización de texto:** convierte a minúsculas, elimina tildes mediante descomposición Unicode (`NFKD`), limpia signos de puntuación y filtra *stopwords* en español.
2. **Coincidencia por palabras clave:** evalúa cuántas palabras clave registradas en cada pregunta aparecen en la consulta del usuario.
3. **TF-IDF + Similitud Coseno (`scikit-learn`):** vectoriza con `TfidfVectorizer(ngram_range=(1, 2))` los títulos, formulaciones alternativas y palabras clave almacenados en SQLite, calculando la similitud coseno frente a la consulta. Si supera el umbral (`0.25`), entrega la respuesta principal activa; si no, responde con un mensaje orientador y sugerencias relacionadas.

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
