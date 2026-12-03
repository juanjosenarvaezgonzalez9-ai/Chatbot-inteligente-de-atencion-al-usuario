# Arquitectura de HelpDesk AI

## 1. Visión general

**HelpDesk AI** es una aplicación web cliente-servidor orientada a la atención automatizada de usuarios mediante una **base de conocimiento local**. Está diseñada para ser desarrollada en cuatro semanas, manteniendo separación de responsabilidades, pruebas automatizadas desde el inicio y cero dependencias de APIs externas de pago.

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

## 4. Estrategia del Chatbot Local (sin APIs de pago)

El motor inteligente del chatbot funcionará en tres niveles locales:

1. **Normalización de texto:** limpieza de signos, minúsculas y tokenización básica.
2. **Coincidencia por palabras clave:** detección rápida de términos relevantes asociados a preguntas frecuentes y categorías.
3. **Similitud semántica local (TF-IDF + Similitud Coseno):** vectorización con `scikit-learn` sobre preguntas principales y preguntas alternativas almacenadas en SQLite, seleccionando la respuesta con mayor puntuación por encima de un umbral configurable o devolviendo sugerencias cuando la confianza sea baja.

## 5. Plan de desarrollo por módulos (4 semanas)

| Semana | Sprint | Enfoque y entregable |
| :--- | :--- | :--- |
| **Semana 1** | Sprint 1 | Estructura modular base, configuración, manejo de errores, documentación inicial (`SRS`, `Product Backlog`, `MER`) y diseño arquitectónico. |
| **Semana 2** | Sprint 2 | Base de datos SQLite completa (7 tablas), autenticación JWT + hashing, autorización por roles, CRUDs completos, motor local TF-IDF/similitud coseno, dashboard API y documentación de endpoints. **Entregable: backend funcional y base de datos.** |
| **Semana 3** | Sprint 3 | Construcción e integración completa del frontend en español (Bootstrap 5) con la API REST, validaciones y pruebas de integración. **Entregable: aplicación integrada.** |
| **Semana 4** | Sprint 4 | Pruebas funcionales y de usabilidad, corrección de errores, preparación para despliegue y documentación final de sustentación. **Entregable: MVP funcionando.** |
