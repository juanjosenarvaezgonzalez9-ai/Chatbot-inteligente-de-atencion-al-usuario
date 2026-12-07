# Informe de Pruebas Funcionales, Integración y Usabilidad — HelpDesk AI

## 1. Alcance y estrategia de verificación

La calidad de **HelpDesk AI** se valida mediante pruebas automatizadas en **pytest** (usando base de datos SQLite en memoria aislada por cada caso) combinadas con auditorías de sintaxis JavaScript, integridad de enlaces HTML y revisión de usabilidad en español.

## 2. Cobertura de pruebas automatizadas

| Archivo de pruebas | Módulo / Alcance | Casos cubiertos |
| :--- | :--- | :--- |
| `tests/test_health.py` | Salud y errores base | Configuración `testing`, `GET /api/health`, respuesta JSON `404` y carga de `/`. |
| `tests/test_auth.py` | Autenticación y JWT | Registro con hashing seguro, bloqueo de auto-asignación de rol `administrador`, validaciones, login, usuario inactivo (`403`) y `/api/auth/me`. |
| `tests/test_users.py` | Usuarios y roles | Protección `401`/`403`, filtros, CRUD completo en SQLite, bloqueo de auto-desactivación/auto-degradación y carga de `users.html` / `auth.html`. |
| `tests/test_categories.py` | Categorías | Lectura autenticada, mutaciones solo `administrador`, unicidad insensible a mayúsculas (`409`), filtros y carga de `categories.html`. |
| `tests/test_knowledge_base.py` | Base de Conocimiento | CRUD de preguntas, alternativas y respuestas, unicidad de respuesta `is_primary`, palabras clave y carga de `knowledge.html`. |
| `tests/test_chatbot.py` | Chatbot, Gemini, Seguridad y Conversaciones | Motor TF-IDF + similitud coseno + palabras clave, fallback en español, búsqueda directa, cierre de conversación, aislamiento por usuario (`403`), integración con Gemini (`response_source="gemini"`) y bloqueo de seguridad (`safety_guard`) para autolesión, peligro y pornografía. |
| `tests/test_dashboard.py` | Dashboard | Acceso exclusivo `administrador`, métricas reales (`match_rate`, `average_confidence`, `top_questions`, `questions_by_category`). |
| `tests/test_integration.py` | Integración E2E | Carga HTTP `200` de las 7 vistas HTML + 10 recursos CSS/JS y flujo completo desde carga de conocimiento hasta métricas en dashboard. |
| `tests/test_functional_usability.py` | Funcional, regresión y usabilidad | Idempotencia de `seed_demo.py`, consultas en lenguaje natural, regresión de edición en categoría inactiva, auditoría HTML (`lang="es"`, viewport, cero `href="#"`) y perfil `production` / `405`. |

## 3. Lista de verificación de usabilidad (UI en español + Bootstrap 5)

1. **Idioma consistente:** todas las vistas HTML, etiquetas, botones, alertas de validación y respuestas de error de la API están redactadas en español.
2. **Diseño responsivo:** todas las páginas incorporan `<meta name="viewport" content="width=device-width, initial-scale=1.0">` y grilla responsiva de Bootstrap 5.
3. **Navegación lateral, temas y configuración:** `navbar.js` y `api.js` proveen menú lateral deslizable (mostrando módulos administrativos únicamente para rol `administrador`), historial de conversaciones integrado en el lateral, panel **`⚙ Configuración`** con temas **Fondo blanco / Fondo negro difuminados**, ajuste de tamaño de texto y pantalla de bienvenida/carga.
4. **Cero controles simulados o muertos:** todos los botones y formularios ejecutan peticiones reales contra la API Flask y persisten cambios en SQLite; ninguna página contiene `href="#"`.
5. **Seguridad en interfaz (XSS):** todo contenido ingresado por usuarios o devuelto por la API se renderiza mediante `textContent` y nodos DOM seguros, evitando `innerHTML`.

## 4. Correcciones aplicadas durante el Sprint 4

- **Edición de preguntas en categoría desactivada:** se ajustó `update_question()` en [question_service.py](../backend/app/services/question_service.py) para permitir editar título o palabras clave de una pregunta existente aunque su categoría actual haya sido desactivada posteriormente, manteniendo el bloqueo `400` si se intenta mover a otra categoría inactiva. En paralelo, [knowledge.js](../frontend/assets/js/knowledge.js) conserva visible la categoría actual inactiva dentro del modal de edición.
- **Flexibilidad morfológica en español del motor local:** durante las pruebas funcionales de Sprint 4 se detectó que consultas con plurales o conjugaciones distintas al texto base (por ejemplo, *"navegadores recomiendan"* frente a *"navegador"* / *"recomendados"*) obtenían baja puntuación con TF-IDF solo por palabras exactas. Se incorporó en [chatbot_service.py](../backend/app/services/chatbot_service.py) una combinación de TF-IDF por palabras (`ngram_range=(1, 2)`) y n-gramas de caracteres (`analyzer="char_wb"`, `ngram_range=(3, 5)`), manteniendo rechazo limpio de consultas fuera de dominio.
- **Carga de demostración idempotente:** se incorporó [seed_demo.py](../backend/seed_demo.py) para poblar categorías, preguntas, alternativas y respuestas de ejemplo sin duplicar registros.
