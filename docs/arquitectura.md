# Arquitectura de HelpDesk AI

## 1. Visión general

**HelpDesk AI** es una aplicación web cliente-servidor orientada a la atención automatizada de usuarios con arquitectura híbrida: integra la **API de Google Gemini (`google-genai`)** apoyada en una **base de conocimiento relacional en SQLite**, **filtros de seguridad multicapa (`safety_service.py`)** y un **motor local TF-IDF (`scikit-learn`)** de respaldo que garantiza operación continua incluso sin conexión externa.

## 2. Arquitectura por capas (Backend)

El backend sigue el patrón **Application Factory** de Flask con estructura modular:

- `config/`: configuración parametrizada por entorno (`development`, `testing`, `production`).
- `models/`: entidades persistidas en **SQLite** mediante Flask-SQLAlchemy.
- `services/`: reglas de negocio, validaciones de dominio y motor de recuperación de respuestas.
- `routes/`: Blueprints REST bajo el prefijo `/api/*`, encargados únicamente de recibir peticiones HTTP, validar entradas y delegar en servicios.
- `utils/`: formato estándar de respuestas JSON (`success_response`, `error_response`) y manejadores centralizados de errores HTTP y de negocio (`APIError`).

## 3. Roles del sistema

- **Administrador:** gestiona usuarios, categorías, preguntas frecuentes, preguntas alternativas, respuestas y consulta el dashboard con estadísticas globales.
- **Usuario:** inicia sesión, interactúa con el chatbot, consulta su historial de conversaciones y visualiza los mensajes registrados.

## 4. Estrategia Híbrida del Chatbot (Seguridad + Gemini API + Respaldo Local)

El motor inteligente del chatbot opera en cuatro capas ordenadas:

1. **Filtro de seguridad previo (`safety_service.py`):** bloquea antes de invocar a la IA cualquier consulta sobre suicidio/autolesión (entregando líneas de ayuda), contenido peligroso contra la vida propia o ajena y pornografía.
2. **Evaluación local en español (`chatbot_service.py`):** normalización Unicode (`NFKD`), eliminación de *stopwords*, coincidencia por palabras clave y vectorización dual TF-IDF (`word` 1–2 + `char_wb` 3–5) con similitud coseno sobre preguntas principales y alternativas almacenadas en SQLite.
3. **Generación conversacional con Google Gemini (`gemini_service.py`):** cuando `GEMINI_ENABLED=true` y `GEMINI_API_KEY` está configurada, invoca `gemini-3.5-flash-lite` con la fecha y hora local actual, historial reciente (10 turnos), Top 5 artículos de la base local y `safety_settings` estrictos (`BLOCK_LOW_AND_ABOVE`).
4. **Respaldo automático local:** si no hay clave configurada o falla la red, entrega la mejor respuesta local por encima del umbral (`0.25`) o el mensaje orientador con hasta 3 sugerencias relacionadas.

## 5. Plan de desarrollo por módulos (4 semanas)

| Semana | Sprint | Enfoque y entregable |
| :--- | :--- | :--- |
| **Semana 1** | Sprint 1 | Estructura modular base, configuración, manejo de errores, documentación inicial (`SRS`, `Product Backlog`, `MER`) y diseño arquitectónico. |
| **Semana 2** | Sprint 2 | Base de datos SQLite completa (7 tablas), autenticación JWT + hashing, autorización por roles, CRUDs completos, motor local TF-IDF/similitud coseno, dashboard API y documentación de endpoints. **Entregable: backend funcional y base de datos.** |
| **Semana 3** | Sprint 3 | Construcción e integración completa del frontend en español (Bootstrap 5) con la API REST, validaciones y pruebas de integración. **Entregable: aplicación integrada.** |
| **Semana 4** | Sprint 4 | Pruebas funcionales y de usabilidad, corrección de errores, preparación para despliegue y documentación final de sustentación. **Entregable: MVP funcionando.** |
