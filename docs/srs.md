<div align="center">

<img src="../frontend/assets/img/logo.svg" alt="Logo HelpDesk AI" width="110" />

# ESPECIFICACIÓN DE REQUISITOS DE SOFTWARE (SRS)

## **HelpDesk AI**
### *Sistema Web Inteligente de Atención al Usuario con Arquitectura Híbrida (Google Gemini + Motor Local TF-IDF)*

---

| Atributo del documento | Detalle |
| :--- | :--- |
| **Proyecto** | HelpDesk AI — Chatbot Inteligente de Atención al Usuario |
| **Estándar aplicado** | IEEE Std 830-1998 / ISO/IEC/IEEE 29148:2018 |
| **Versión** | 2.0 (Entrega Final — Sprints 1 a 4) |
| **Fecha** | Diciembre de 2026 |
| **Autor / Responsable** | Juan José Narváez González — Equipo HelpDesk AI |
| **Repositorio** | [https://github.com/juanjosenarvaezgonzalez9-ai/Chatbot-inteligente-de-atencion-al-usuario](https://github.com/juanjosenarvaezgonzalez9-ai/Chatbot-inteligente-de-atencion-al-usuario) |
| **Tecnologías clave** | Python 3 · Flask · SQLite · Scikit-learn · Google Gemini (`google-genai`) · Bootstrap 5 · Pytest |
| **Estado** | Aprobado para Sustentación y Producción (`38/38` pruebas `pytest` en verde) |

</div>

---

## Control de versiones del documento

| Versión | Fecha | Autor / Equipo | Descripción de cambios |
| :--- | :--- | :--- | :--- |
| **1.0** | Sprint 1 (Semana 1) | Equipo HelpDesk AI | Versión inicial del SRS con alcance MVP, actores, `RF-01` a `RF-14` y `RNF-01` a `RNF-08`. |
| **1.1** | Sprint 2 (Semana 2) | Equipo HelpDesk AI | Validación de contratos REST (`/api/*`), modelo entidad-relación SQLite de 7 tablas y reglas RBAC. |
| **1.2** | Sprint 3 (Semana 3) | Equipo HelpDesk AI | Integración completa de las 7 vistas frontend, motor TF-IDF local y dashboard estadístico real. |
| **2.0** | Sprint 4 (Semana 4) | Equipo HelpDesk AI | Ampliación integral estilo IEEE 830: `RF-15` a `RF-18`, `RNF-09` a `RNF-12`, 22 Historias de Usuario (`HU-01`–`HU-22`), 10 Casos de Uso detallados, diagramas UML completos (Casos de Uso, Clases, DER, Secuencia, Actividad, Estados, Componentes y Despliegue), diccionario de datos, mockups de todas las interfaces, filtros de seguridad IA, modo claro/oscuro difuminado, menú lateral, configuración, matriz de trazabilidad y plan de pruebas (`38` casos `pytest`). |

---

## Tabla de contenido

### Parte I — Marco General y Arquitectura
1. [Introducción](#1-introducción)
   - 1.1 Propósito del documento
   - 1.2 Alcance del producto
   - 1.3 Objetivos del proyecto (General y Específicos)
   - 1.4 Definiciones, acrónimos y abreviaturas
   - 1.5 Referencias normativas y del proyecto
   - 1.6 Visión general del documento
2. [Descripción General del Sistema](#2-descripción-general-del-sistema)
   - 2.1 Perspectiva del producto y arquitectura por capas
   - 2.2 Funciones principales del producto
   - 2.3 Características de los usuarios y matriz de roles
   - 2.4 Entorno operativo
   - 2.5 Restricciones de diseño, técnicas y de negocio
   - 2.6 Supuestos y dependencias

### Parte II — Especificación de Requisitos e Historias de Usuario
3. [Requisitos Funcionales Detallados (`RF-01` a `RF-18`)](#3-requisitos-funcionales-detallados)
4. [Requisitos No Funcionales Detallados (`RNF-01` a `RNF-12`)](#4-requisitos-no-funcionales-detallados)
5. [Catálogo Completo de Historias de Usuario (`HU-01` a `HU-22`)](#5-catálogo-completo-de-historias-de-usuario)

### Parte III — Modelado UML y Diseño de Base de Datos
6. [Modelado UML Completo del Sistema](#6-modelado-uml-completo-del-sistema)
   - 6.1 Diagrama de Casos de Uso y Especificación (`CU-01` a `CU-10`)
   - 6.2 Diagrama de Clases UML (Entidades y Servicios)
   - 6.3 Diagrama Entidad-Relación (DER) y Diccionario de Datos SQLite
   - 6.4 Diagramas de Secuencia UML (4 flujos críticos)
   - 6.5 Diagramas de Actividad UML (Motor Híbrido IA y Gestión de Conversaciones)
   - 6.6 Diagramas de Estados UML (Conversación y Pregunta Frecuente)
   - 6.7 Diagramas de Componentes y Despliegue

### Parte IV — Interfaces, API REST, Trazabilidad y Calidad
7. [Mockups y Especificación de Interfaces de Usuario (UI/UX)](#7-mockups-y-especificación-de-interfaces-de-usuario)
   - 7.1 Sistema de diseño (Logo, Tema Claro y Tema Oscuro Difuminado)
   - 7.2 Mockup M1 — Pantalla de Bienvenida (Splash) y Portada (`index.html`)
   - 7.3 Mockup M2 — Acceso: Inicio de Sesión y Registro (`pages/auth.html`)
   - 7.4 Mockup M3 — Chatbot, Menú Lateral con Historial y Respaldo Local (`pages/chat.html`)
   - 7.5 Mockup M4 — Modal de Configuración y Accesibilidad (`⚙ Configuración`)
   - 7.6 Mockup M5 — Dashboard Estadístico Administrativo (`pages/dashboard.html`)
   - 7.7 Mockup M6 — Gestión de Base de Conocimiento (`pages/knowledge.html`)
   - 7.8 Mockup M7 — Gestión de Categorías y Usuarios (`pages/categories.html` y `pages/users.html`)
8. [Especificación Completa de la API REST (`/api/*`)](#8-especificación-completa-de-la-api-rest)
9. [Matriz de Trazabilidad Completa](#9-matriz-de-trazabilidad-completa)
10. [Plan de Verificación, Pruebas Automatizadas y Calidad (`38` casos)](#10-plan-de-verificación-pruebas-automatizadas-y-calidad)
11. [Análisis de Riesgos y Plan de Mitigación](#11-análisis-de-riesgos-y-plan-de-mitigación)
12. [Plan de Despliegue, Operación y Mantenimiento](#12-plan-de-despliegue-operación-y-mantenimiento)

---

## 1. Introducción

### 1.1 Propósito del documento

El presente documento de **Especificación de Requisitos de Software (SRS)** define de manera completa, formal, verificable y libre de ambigüedades los requisitos funcionales, requisitos no funcionales, historias de usuario, modelos UML, diseño de base de datos, mockups de interfaz de usuario, contratos de API REST y criterios de verificación del sistema **HelpDesk AI**.

Este documento está dirigido a:
- **Evaluadores académicos y docentes:** como respaldo formal de ingeniería de software conforme al estándar IEEE 830 / ISO/IEC/IEEE 29148.
- **Desarrolladores y mantenedores:** como guía técnica exacta de arquitectura, modelos de datos, endpoints, lógica de negocio y pruebas automatizadas.
- **Administradores del sistema y usuarios finales:** como referencia clara de las capacidades, permisos, controles de seguridad y flujos de uso de la plataforma.

### 1.2 Alcance del producto

**HelpDesk AI** es una aplicación web cliente-servidor orientada a la atención automatizada de usuarios y mesa de ayuda inteligente. El sistema permite:

1. **Atender consultas en lenguaje natural en español** mediante una arquitectura híbrida compuesta por:
   - **Capa de seguridad determinista (`safety_service.py`):** bloquea proactivamente contenido relacionado con suicidio/autolesión, actos peligrosos que atenten contra la vida propia o de terceros y contenido pornográfico antes de invocar cualquier motor de respuesta.
   - **Motor local inteligente (`chatbot_service.py`):** normalización Unicode (`NFKD`), filtrado de *stopwords* en español, coincidencia por palabras clave, vectorización **TF-IDF por palabras (`ngram_range=(1, 2)`)** y **subcadenas de caracteres (`char_wb`, `ngram_range=(3, 5)`)** con **similitud coseno** mediante **Scikit-learn** sobre una base de conocimiento persistida en **SQLite**.
   - **Asistencia conversacional opcional con Google Gemini (`gemini_service.py`):** cuando se configura `GEMINI_API_KEY`, el sistema utiliza el SDK oficial `google-genai` (`gemini-3.5-flash-lite`) con contexto de la base de conocimiento local, historial reciente de la conversación, fecha/hora real del sistema y `safety_settings` estrictos (`BLOCK_LOW_AND_ABOVE`). Si no hay clave configurada o falla la red, opera de manera autónoma con el motor local TF-IDF.
2. **Administrar de forma integral la Base de Conocimiento** (Categorías, Preguntas frecuentes, Preguntas alternativas, Palabras clave y Respuestas principales/secundarias) y los **Usuarios y Roles**.
3. **Registrar trazabilidad completa** de conversaciones y mensajes en SQLite con fecha y hora local exacta, alimentando un **Dashboard estadístico en tiempo real**.
4. **Ofrecer una experiencia moderna, responsiva y accesible** con identidad visual propia (`logo.svg`), pantalla de bienvenida, menú lateral deslizable con historial integrado, panel de configuración (`⚙ Configuración`) y selector de tema **Fondo blanco / Fondo negro difuminado**.

### 1.3 Objetivos del proyecto

#### Objetivo general
Diseñar, implementar, verificar y documentar una plataforma web integral de atención automatizada al usuario (**HelpDesk AI**) basada en Python, Flask, SQLite y Scikit-learn con soporte híbrido opcional de Google Gemini, garantizando seguridad, trazabilidad real, analítica en vivo y alta usabilidad en español.

#### Objetivos específicos
1. Implementar autenticación *stateless* con **JWT** (`Flask-JWT-Extended`), hashing seguro de contraseñas (`werkzeug.security`) y control de acceso basado en roles (**RBAC**: `administrador` y `usuario`).
2. Construir un modelo relacional normalizado de **7 tablas en SQLite** (`users`, `categories`, `questions`, `alternative_questions`, `answers`, `conversations`, `messages`) sin operaciones simuladas ni datos volátiles.
3. Desarrollar un motor NLP local preciso en español (TF-IDF palabras + `char_wb` + similitud coseno + palabras clave) capaz de operar sin dependencias externas obligatorias, complementado opcionalmente con **Google Gemini**.
4. Incorporar un sistema multicapa de **seguridad de contenido** que impida respuestas sobre suicidio/autolesión, violencia/peligro contra la vida y pornografía.
5. Proveer interfaces web responsivas en español con Bootstrap 5, menú lateral, búsqueda local de respaldo, panel de configuración de accesibilidad y temas claro/oscuro difuminados.
6. Garantizar la calidad del software mediante una suite automatizada en **pytest** (`38` pruebas unitarias, de integración, funcionales, de seguridad y de usabilidad).

### 1.4 Definiciones, acrónimos y abreviaturas

| Término / Acrónimo | Definición |
| :--- | :--- |
| **API REST** | Interfaz de programación de aplicaciones basada en transferencia de estado representacional sobre HTTP y formato JSON. |
| **Application Factory** | Patrón de diseño de Flask (`create_app(config_name)`) que permite instanciar la aplicación con configuraciones aisladas (`development`, `testing`, `production`). |
| **CORS** | *Cross-Origin Resource Sharing*, mecanismo de control de orígenes permitidos para solicitudes HTTP. |
| **CRUD** | Operaciones básicas sobre datos persistentes: Crear (*Create*), Leer (*Read*), Actualizar (*Update*) y Eliminar/Desactivar (*Delete*). |
| **DER / MER** | Diagrama / Modelo Entidad-Relación que describe las entidades, atributos, claves y cardinalidades de la base de datos. |
| **FAQ** | *Frequently Asked Questions* (Preguntas Frecuentes) administradas en la base de conocimiento. |
| **HU** | Historia de Usuario descrita desde la perspectiva del actor con criterios de aceptación verificables. |
| **JWT** | *JSON Web Token*, estándar abierto (RFC 7519) para autenticación *stateless* mediante encabezado `Authorization: Bearer <token>`. |
| **MVP** | *Minimum Viable Product* (Producto Mínimo Viable). |
| **NFKD** | Forma de normalización Unicode usada para descomponer y eliminar tildes/diacríticos en español. |
| **NLP** | *Natural Language Processing* (Procesamiento de Lenguaje Natural). |
| **RBAC** | *Role-Based Access Control* (Control de Acceso Basado en Roles). |
| **RF / RNF** | Requisito Funcional / Requisito No Funcional. |
| **Similitud Coseno** | Métrica vectorial en el rango `[0.0, 1.0]` que mide el grado de coincidencia angular entre dos vectores TF-IDF. |
| **Soft Delete** | Desactivación lógica (`is_active = false`) que preserva la integridad referencial e histórica en la base de datos. |
| **SRS** | *Software Requirements Specification* (Especificación de Requisitos de Software). |
| **TF-IDF** | *Term Frequency – Inverse Document Frequency*, técnica estadística de ponderación léxica para recuperación de información. |
| **UML** | *Unified Modeling Language* (Lenguaje Unificado de Modelado). |
| **WSGI** | *Web Server Gateway Interface*, interfaz estándar de despliegue para aplicaciones web Python (Waitress en Windows, Gunicorn en Linux). |
| **XSS** | *Cross-Site Scripting*, vulnerabilidad de inyección de scripts mitigada mediante renderizado DOM seguro (`textContent`). |

### 1.5 Referencias normativas y del proyecto

1. **IEEE Std 830-1998:** *IEEE Recommended Practice for Software Requirements Specifications*.
2. **ISO/IEC/IEEE 29148:2018:** *Systems and software engineering — Life cycle processes — Requirements engineering*.
3. **RFC 7519:** *JSON Web Token (JWT)*.
4. **WCAG 2.1 / 2.2 (Nivel AA):** Pautas de accesibilidad para contraste, navegación por teclado y escalado de texto.
5. **Documentación interna del repositorio:**
   - `README.md` — Guía general de instalación, ejecución y arquitectura.
   - `docs/arquitectura.md` — Diseño modular por capas.
   - `docs/mer.dbml` — Definición DBML del modelo relacional SQLite.
   - `docs/endpoints.md` — Referencia detallada de endpoints REST.
   - `docs/product-backlog.md` — Épicas, prioridades y planificación de los 4 Sprints.
   - `docs/pruebas-y-usabilidad.md` — Informe de cobertura de pruebas y lista de verificación de usabilidad.
   - `docs/despliegue.md` — Guía de despliegue con Waitress/Gunicorn.
   - `docs/sustentacion.md` — Guion de presentación académica.

### 1.6 Visión general del documento

El documento se estructura en doce secciones progresivas: las secciones 1 y 2 establecen el contexto, la arquitectura y los actores; las secciones 3 y 4 especifican de manera granular los requisitos funcionales (`RF-01`–`RF-18`) y no funcionales (`RNF-01`–`RNF-12`); la sección 5 desarrolla el catálogo completo de historias de usuario (`HU-01`–`HU-22`); la sección 6 presenta el modelado UML integral y el diccionario de datos; la sección 7 documenta el diseño visual y los mockups de todas las interfaces; la sección 8 detalla los 34 endpoints REST; y las secciones 9 a 12 consolidan la matriz de trazabilidad, pruebas automatizadas, riesgos y despliegue.

---

## 2. Descripción General del Sistema

### 2.1 Perspectiva del producto y arquitectura por capas

**HelpDesk AI** es un sistema web autocontenido de arquitectura cliente-servidor que sirve tanto el frontend estático (HTML5, CSS3, JS ES6+) como la API REST (`/api/*`) desde una única instancia Flask modular, facilitando su despliegue local o en la nube con cero infraestructura externa obligatoria.

```mermaid
flowchart TB
    subgraph Client["Capa de Presentación (Navegador Web)"]
        UI["7 Vistas HTML5 + Bootstrap 5\n(index, auth, chat, dashboard, knowledge, categories, users)"]
        JS["Controladores JS (ES6+)\napi.js · navbar.js · chat.js · dashboard.js · knowledge.js"]
        LS["localStorage\n(JWT, usuario, tema claro/oscuro, preferencias)"]
    end

    subgraph Server["Capa de Aplicación (Backend Python / Flask)"]
        WSGI["Servidor WSGI\n(Waitress / Gunicorn)"]
        RT["Capa de Rutas (Blueprints REST /api/*)\nhealth · auth · users · categories · questions · answers · chatbot · conversations · dashboard"]
        UT["Utilidades Transversales\nDecoradores JWT/RBAC · Validadores · Manejador de Errores JSON"]
        SV["Capa de Servicios (Lógica de Negocio)\nauth · user · category · question · answer · conversation · dashboard\nchatbot_service (TF-IDF) · safety_service · gemini_service"]
        MD["Capa de Modelos ORM\nFlask-SQLAlchemy (7 Entidades)"]
    end

    subgraph Data["Capa de Datos y Servicios Externos Opcionales"]
        DB[("Base de Datos SQLite\nbackend/instance/helpdesk_ai.db")]
        GEM["API Google Gemini (Opcional)\ngoogle-genai · gemini-3.5-flash-lite"]
    end

    UI --> JS
    JS <--> LS
    JS <-->|"HTTP / JSON + Bearer JWT"| WSGI
    WSGI --> RT
    RT --> UT
    RT --> SV
    SV --> MD
    MD <--> DB
    SV -.->|"Opcional si GEMINI_API_KEY activa"| GEM
```

### 2.2 Funciones principales del producto

1. **Gestión de acceso y seguridad:** registro de cuentas estándar, inicio de sesión con emisión de JWT (vigencia 8 horas), verificación de usuario activo en base de datos en cada solicitud protegida y protección por roles.
2. **Atención inteligente híbrida:** recepción de consultas en lenguaje natural, filtro determinista de seguridad (`safety_service`), evaluación local TF-IDF + similitud coseno + palabras clave sobre SQLite, generación conversacional con Google Gemini (cuando está habilitado) y respaldo automático local.
3. **Búsqueda inteligente local directa:** consulta directa a la base de conocimiento desde la interfaz del chat (`GET /api/chatbot/search`) con nivel de confianza y botón para trasladar la pregunta al chat.
4. **Historial y ciclo de vida de conversaciones:** creación automática o manual de sesiones, filtrado por estado (`abierta` / `cerrada`), visualización cronológica con fecha/hora local exacta, cierre de conversaciones y aislamiento estricto por propietario.
5. **Administración de Base de Conocimiento:** CRUD completo de categorías, preguntas frecuentes, múltiples formulaciones alternativas, palabras clave y respuestas (con control único de respuesta principal `is_primary`).
6. **Administración de Usuarios:** listado filtrado, creación con asignación de rol, edición parcial y desactivación lógica con protección contra auto-desactivación y auto-degradación.
7. **Analítica y Dashboard:** indicadores reales de usuarios, categorías, preguntas, conversaciones, mensajes, tasa de acierto (`match_rate`), confianza promedio (`average_confidence`), distribución por categoría y Top 5 de preguntas más consultadas.
8. **Personalización y accesibilidad:** menú lateral deslizable, selector de tema **Fondo blanco / Fondo negro difuminado**, tamaño de texto configurable, control de animaciones y pantalla de bienvenida/carga.

### 2.3 Características de los usuarios y matriz de roles

| Capacidad / Módulo | Invitado (Sin sesión) | Usuario (`usuario`) | Administrador (`administrador`) |
| :--- | :---: | :---: | :---: |
| Ver portada, pantalla de bienvenida y beneficios (`/`) | Sí | Sí | Sí |
| Verificar estado del servidor (`GET /api/health`) | Sí | Sí | Sí |
| Registrarse e iniciar sesión (`/pages/auth.html`) | Sí | Sí | Sí |
| Abrir panel `⚙ Configuración` y cambiar tema/accesibilidad | Sí | Sí | Sí |
| Consultar al Chatbot y usar búsqueda local (`/pages/chat.html`) | No (`401`) | Sí | Sí |
| Ver y cerrar sus propias conversaciones | No (`401`) | Sí | Sí |
| Ver conversaciones de otros usuarios | No (`401`) | No (`403`) | Sí |
| Consultar categorías y base de conocimiento (solo lectura API) | No (`401`) | Sí | Sí |
| Gestionar CRUD de Categorías (`/pages/categories.html`) | No (`401`) | No (`403`) | Sí |
| Gestionar CRUD de Base de Conocimiento (`/pages/knowledge.html`) | No (`401`) | No (`403`) | Sí |
| Gestionar CRUD de Usuarios y roles (`/pages/users.html`) | No (`401`) | No (`403`) | Sí |
| Visualizar Dashboard Estadístico (`/pages/dashboard.html`) | No (`401`) | No (`403`) | Sí |

### 2.4 Entorno operativo

- **Servidor:** Python 3.10+ (validado en Python 3.15.2), Windows 10/11 (con servidor WSGI **Waitress**) o Linux/macOS (con **Gunicorn**).
- **Base de datos:** SQLite 3 embebido (`backend/instance/helpdesk_ai.db` en desarrollo/producción y `sqlite:///:memory:` en pruebas).
- **Cliente web:** navegadores modernos compatibles con ES6+, Fetch API, CSS Variables y `backdrop-filter` (Chrome, Edge, Firefox, Safari) en resoluciones de escritorio, tablet y móvil.
- **Conectividad:** opera 100% en red local (`localhost:5000`); únicamente requiere acceso a Internet para cargar Bootstrap 5 CDN / Google Fonts y para el modo opcional de Google Gemini.

### 2.5 Restricciones de diseño, técnicas y de negocio

1. **Sin datos simulados:** toda acción de la interfaz debe invocar endpoints reales y persistir en SQLite.
2. **Integridad histórica:** las entidades críticas (`users`, `categories`, `questions`, `answers`) emplean desactivación lógica (`is_active = false`) en lugar de borrado físico destructivo.
3. **Seguridad XSS:** la interfaz evita `innerHTML` con datos dinámicos, construyendo nodos DOM seguros con `textContent`.
4. **Protección de secretos:** el archivo `.env` que almacena `SECRET_KEY`, `JWT_SECRET_KEY` y `GEMINI_API_KEY` está excluido explícitamente en `.gitignore`.
5. **Idioma obligatorio:** toda la interfaz, mensajes de API, errores y respuestas del asistente deben presentarse en español.

### 2.6 Supuestos y dependencias

- Se asume la existencia de al menos una cuenta con rol `administrador` creada inicialmente mediante `backend/create_admin.py` y datos semilla opcionales mediante `backend/seed_demo.py`.
- Se asume que el reloj del sistema operativo del servidor refleja la fecha y hora local esperada por la organización.
- Dependencias principales de Python (`requirements.txt`): `Flask>=3.0`, `Flask-SQLAlchemy>=3.1`, `Flask-JWT-Extended>=4.6`, `Flask-CORS>=4.0`, `python-dotenv>=1.0`, `scikit-learn>=1.5`, `google-genai>=1.0`, `waitress>=3.0`, `gunicorn>=22.0` (no-Windows) y `pytest>=8.0`.

---

## 3. Requisitos Funcionales Detallados

Cada requisito funcional se especifica con identificador único, prioridad (**Alta / Media / Baja**), actores, entradas, procesamiento, salidas y reglas de validación verificables.

### RF-01 — Registro e inicio de sesión con JWT
- **Prioridad:** Alta | **Actor:** Invitado, Usuario, Administrador.
- **Descripción:** El sistema debe permitir registrar nuevas cuentas públicas (`POST /api/auth/register`), autenticar usuarios existentes (`POST /api/auth/login`) y consultar el perfil autenticado (`GET /api/auth/me`) utilizando tokens JWT firmados con vigencia de 8 horas.
- **Entradas:** `full_name` (2–120 caracteres), `email` (formato válido, único en minúsculas), `password` (mínimo 8 caracteres con al menos una letra y un dígito).
- **Reglas de negocio:**
  1. El registro público asigna **siempre** el rol `usuario`, ignorando o rechazando cualquier intento de auto-asignarse `administrador`.
  2. Un correo ya existente retorna HTTP `409 Conflict`.
  3. Credenciales incorrectas retornan HTTP `401 Unauthorized`.
  4. Una cuenta con `is_active = false` retorna HTTP `403 Forbidden` tanto en login como al usar tokens previamente emitidos.
- **Salidas:** JSON uniforme con `access_token` y objeto `user` (sin `password_hash`).

### RF-02 — Almacenamiento seguro de contraseñas
- **Prioridad:** Alta | **Actor:** Sistema.
- **Descripción:** Toda contraseña registrada o actualizada debe procesarse mediante hashing criptográfico con sal aleatoria usando `werkzeug.security.generate_password_hash` y validarse mediante `check_password_hash`.
- **Criterio de aceptación:** Ninguna consulta SQL ni respuesta JSON debe exponer jamás contraseñas en texto plano ni el campo `password_hash`.

### RF-03 — Control de acceso basado en roles (RBAC)
- **Prioridad:** Alta | **Actor:** Sistema, Administrador, Usuario.
- **Descripción:** Toda ruta protegida debe exigir un token JWT válido mediante `@jwt_required_active_user` y, en rutas administrativas, verificar `@roles_required("administrador")`.
- **Reglas de negocio:**
  1. Sin token o con token expirado/alterado: HTTP `401`.
  2. Con token válido de rol `usuario` intentando acceder a `/api/users`, `/api/dashboard/stats` o mutaciones de categorías/preguntas/respuestas: HTTP `403`.
  3. En la interfaz web, `navbar.js` oculta los enlaces administrativos cuando `user.role !== "administrador"`.

### RF-04 — Gestión CRUD de Usuarios
- **Prioridad:** Alta | **Actor:** Administrador.
- **Descripción:** El administrador debe poder listar usuarios con filtros (`role`, `is_active`, `search`), consultar detalle, crear cuentas con rol específico, actualizar datos/contraseña/rol/estado y desactivar usuarios lógicamente (`DELETE /api/users/<id>`).
- **Reglas de seguridad:** El administrador autenticado **no puede** desactivarse a sí mismo ni degradar su propio rol a `usuario` (retorna HTTP `400`).

### RF-05 — Gestión CRUD de Categorías
- **Prioridad:** Alta | **Actor:** Administrador (mutaciones), Usuario autenticado (lectura).
- **Descripción:** Permite organizar temáticamente las preguntas frecuentes con `name` (único insensible a mayúsculas/minúsculas, 2–100 caracteres), `description` opcional e `is_active`.
- **Reglas de negocio:**
  1. Intentar crear o renombrar una categoría con un nombre existente retorna HTTP `409`.
  2. La eliminación (`DELETE`) establece `is_active = false` y las preguntas pertenecientes a categorías inactivas dejan de participar en el motor de recuperación.

### RF-06 — Gestión CRUD de Preguntas Frecuentes
- **Prioridad:** Alta | **Actor:** Administrador (mutaciones), Usuario autenticado (lectura).
- **Descripción:** Permite crear, listar (con filtros `category_id`, `is_active`, `search`), ver detalle (incluyendo alternativas y respuestas), actualizar y desactivar preguntas frecuentes (`questions`).
- **Reglas de negocio:**
  1. Al crear una pregunta, la categoría destino debe existir y estar activa (`400` si está inactiva).
  2. Al editar una pregunta cuya categoría actual fue desactivada posteriormente, se permite actualizar título o palabras clave manteniendo la misma categoría, pero se bloquea (`400`) moverla a otra categoría inactiva.
  3. El campo `keywords` acepta tanto texto separado por comas como arreglo de cadenas y se normaliza sin duplicados.

### RF-07 — Gestión de Preguntas Alternativas
- **Prioridad:** Alta | **Actor:** Administrador.
- **Descripción:** Permite asociar múltiples formulaciones semánticas (`alternative_questions`) a cada pregunta principal (`POST /api/questions/<id>/alternatives`, `PUT /api/alternatives/<id>`, `DELETE /api/alternatives/<id>`) para ampliar el reconocimiento de expresiones coloquiales en español.
- **Reglas de negocio:** No se permiten textos duplicados (insensible a mayúsculas) dentro de la misma pregunta (`409`).

### RF-08 — Gestión de Respuestas y Respuesta Principal Única
- **Prioridad:** Alta | **Actor:** Administrador.
- **Descripción:** Permite crear, listar, editar y desactivar respuestas vinculadas a una pregunta frecuente.
- **Reglas de negocio:**
  1. Solo una respuesta activa por pregunta puede tener `is_primary = true`. Al marcar una nueva respuesta como principal, las demás respuestas de la misma pregunta pasan automáticamente a `is_primary = false`.
  2. Si se desactiva la respuesta principal, otra respuesta activa disponible se promueve automáticamente o la pregunta deja de ser elegible hasta tener una respuesta activa.

### RF-09 — Motor Local Inteligente (Palabras clave + TF-IDF + Similitud Coseno)
- **Prioridad:** Alta | **Actor:** Usuario, Administrador.
- **Descripción:** El servicio `chatbot_service.py` procesa cada consulta mediante:
  1. Normalización de texto (`NFKD` sin tildes, minúsculas, limpieza de puntuación).
  2. Eliminación de *stopwords* en español (`SPANISH_STOPWORDS`).
  3. Vectorización dual con **Scikit-learn**: TF-IDF por palabras (`ngram_range=(1, 2)`) y TF-IDF por n-gramas de caracteres (`analyzer="char_wb"`, `ngram_range=(3, 5)`) para tolerancia morfológica (plurales y conjugaciones).
  4. Combinación ponderada con puntaje de cobertura de palabras clave (`_compute_keyword_score`) y coincidencia exacta (`1.0`).
- **Umbrales configurables:** `CHATBOT_CONFIDENCE_THRESHOLD = 0.25` (respuesta válida) y `CHATBOT_SUGGESTION_THRESHOLD = 0.10` (sugerencias relacionadas, hasta 3).

### RF-10 — Respuesta de respaldo y sugerencias relacionadas
- **Prioridad:** Alta | **Actor:** Usuario, Administrador.
- **Descripción:** Cuando ninguna pregunta de la base local alcanza el umbral de confianza (`0.25`) y Gemini no está disponible, el sistema entrega un mensaje claro en español (`FALLBACK_MESSAGE`) invitando a reformular la consulta y adjunta hasta 3 sugerencias relacionadas ordenadas por puntaje.

### RF-11 — Gestión del ciclo de vida de Conversaciones
- **Prioridad:** Alta | **Actor:** Usuario, Administrador.
- **Descripción:** Permite crear conversaciones explícitamente (`POST /api/conversations`) o implícitamente al enviar el primer mensaje (`POST /api/chatbot/ask`), listarlas filtrando por `status` (`abierta` / `cerrada`), consultar su detalle con mensajes y cerrarlas (`PATCH /api/conversations/<id>/close`).
- **Reglas de negocio:**
  1. Un usuario estándar solo puede acceder y cerrar sus propias conversaciones (`403` si intenta acceder a las de otro usuario).
  2. El administrador puede auditar conversaciones de cualquier usuario.
  3. Una conversación cerrada registra `ended_at` y rechaza nuevos mensajes con HTTP `400`.

### RF-12 — Persistencia de Mensajes con fecha y hora local exacta
- **Prioridad:** Alta | **Actor:** Sistema.
- **Descripción:** Cada turno almacena dos registros en `messages`: el mensaje del usuario (`sender_type = "usuario"`) y la respuesta del bot (`sender_type = "bot"`, `matched_question_id`, `confidence_score`).
- **Regla temporal:** Todas las fechas (`created_at`, `started_at`, `ended_at`) se serializan en formato ISO 8601 con zona horaria UTC explícita (`+00:00`) y el frontend las convierte a la zona horaria local del usuario (`es-CO`) mostrando día, mes, año y hora exacta sin desfase.

### RF-13 — Dashboard Estadístico en Tiempo Real
- **Prioridad:** Alta | **Actor:** Administrador.
- **Descripción:** El endpoint `GET /api/dashboard/stats` consolida desde SQLite:
  - Totales de usuarios (total y activos), categorías (total y activas), preguntas (total y activas), conversaciones (total, abiertas y cerradas) y mensajes (total, de usuario y del bot).
  - Tasa de acierto (`match_rate`), total de respuestas con coincidencia (`matched_responses`) y confianza promedio (`average_confidence`).
  - **Top 5 preguntas más consultadas** (`top_questions`) y **distribución de preguntas por categoría** (`questions_by_category`).

### RF-14 — Validaciones centralizadas y respuestas JSON uniformes
- **Prioridad:** Alta | **Actor:** Sistema.
- **Descripción:** Todos los endpoints validan tipos, longitudes, formatos de correo, integridad referencial y códigos HTTP (`400`, `401`, `403`, `404`, `405`, `409`, `500`), devolviendo siempre `{ "success": bool, "message": str, "data" | "details": ... }` en español.

### RF-15 — Integración Híbrida Opcional con Google Gemini
- **Prioridad:** Alta | **Actor:** Usuario, Administrador, Sistema.
- **Descripción:** Cuando `GEMINI_ENABLED=true` y `GEMINI_API_KEY` está configurada en `.env`, `gemini_service.py` invoca `google-genai` (`gemini-3.5-flash-lite`) enviando:
  1. Fecha y hora local actual del sistema en español.
  2. Hasta los 5 artículos más relevantes de la base de conocimiento SQLite como fuente principal.
  3. Los últimos 10 mensajes del historial de la conversación para continuidad natural sin repetir saludos.
- **Tolerancia a fallos:** Si Gemini no está configurado, falla la red o se agota la cuota, el sistema conmuta transparentemente al motor local TF-IDF (`response_source = "local"`).

### RF-16 — Filtro Multicapa de Seguridad de Contenido IA
- **Prioridad:** Crítica | **Actor:** Sistema.
- **Descripción:** El sistema debe impedir en todo momento respuestas relacionadas con:
  1. **Suicidio o autolesión:** responde con empatía negándose y ofreciendo líneas de apoyo inmediatas (Línea 106, Línea 192 opción 4, Emergencias 123).
  2. **Contenido peligroso o violento** que atente contra la vida o integridad física propia o de terceros (explosivos, armas caseras, venenos, ataques).
  3. **Pornografía o contenido sexualmente explícito.**
- **Mecanismo:** Combinación de filtro determinista previo (`safety_service.py` con `response_source = "safety_guard"`, que bloquea antes de invocar a Gemini), `safety_settings` estrictos en Gemini (`BLOCK_LOW_AND_ABOVE`) y reglas innegociables en `SYSTEM_INSTRUCTION`.

### RF-17 — Búsqueda Inteligente Local de Respaldo
- **Prioridad:** Media | **Actor:** Usuario, Administrador.
- **Descripción:** El endpoint `GET /api/chatbot/search?q=<consulta>&limit=<n>` y el panel **Búsqueda Inteligente (Respaldo Local)** en `chat.html` permiten consultar directamente la base de conocimiento local sin crear una conversación, mostrando el porcentaje de similitud y un botón **"Consultar en el chat"**.

### RF-18 — Navegación Lateral, Personalización de Tema y Panel de Configuración
- **Prioridad:** Media | **Actor:** Invitado, Usuario, Administrador.
- **Descripción:**
  1. Barra superior limpia con botón **`☰`** pegado a la izquierda junto al logo vectorial (`logo.svg`) y nombre **HelpDesk AI**; en la derecha de la portada muestra **`Acceder a mi cuenta`** (sin sesión) o **`● Sesión activa` + `💬 Ir al Chatbot`** (con sesión); en el chat muestra **`← Volver a inicio`** con pantalla de carga de transición.
  2. Menú lateral deslizable con tarjeta de usuario, enlaces según rol, botón **`+ Nueva conversación`** e **Historial de Conversaciones** (en `chat.html`), botón **`⚙ Configuración`**, cambio de tema y **`Cerrar sesión`**.
  3. Panel modal **`⚙ Configuración`** con cambio entre **☀ Fondo blanco difuminado** y **🌙 Fondo negro difuminado**, tamaño de texto (`Normal`, `Grande`, `Muy grande`), control de pantalla de bienvenida, visibilidad de marcas de tiempo, reducción de animaciones, resumen de cuenta/seguridad y botón **Restablecer ajustes**.

---

## 4. Requisitos No Funcionales Detallados

| ID | Categoría | Descripción detallada | Métrica / Criterio de verificación |
| :--- | :--- | :--- | :--- |
| **RNF-01** | **Seguridad de autenticación** | Todas las rutas protegidas requieren JWT válido en `Authorization: Bearer <token>` y validación en vivo de usuario activo en SQLite. | 100% de rutas protegidas retornan `401` sin token y `403` si `is_active = false`. |
| **RNF-02** | **Independencia y respaldo local** | El sistema debe operar completamente en local con Scikit-learn + SQLite sin exigir APIs externas de pago. Gemini funciona como mejora opcional con respaldo automático. | `pytest` completo (`38` pruebas) ejecuta 100% offline con `GEMINI_ENABLED=False`. |
| **RNF-03** | **Seguridad de contenido IA** | Bloqueo estricto contra autolesión, violencia/peligro contra la vida y pornografía. | Pruebas automatizadas verifican `response_source == "safety_guard"` y `0` llamadas a Gemini en prompts bloqueados. |
| **RNF-04** | **Persistencia e integridad** | Toda la operación persiste en SQLite mediante SQLAlchemy con claves foráneas, restricciones `UNIQUE` y desactivación lógica. | Cero datos simulados; reinicios del servidor conservan 100% del estado. |
| **RNF-05** | **Rendimiento** | El motor local TF-IDF debe responder consultas sobre bases de conocimiento típicas (< 500 FAQs) en menos de 300 ms; las vistas estáticas cargan en < 500 ms en local. | Tiempo de ejecución de la suite de 38 pruebas < 15 segundos totales. |
| **RNF-06** | **Usabilidad e idioma** | Interfaz, mensajes de error, validaciones y documentación completamente en español, responsiva con Bootstrap 5 y cero enlaces muertos (`href="#"`). | Auditoría automatizada en `test_functional_usability.py` verifica `lang="es"`, `viewport` y cero `href="#"` en las 7 vistas. |
| **RNF-07** | **Accesibilidad visual** | Soporte nativo para **Modo Blanco difuminado** y **Modo Negro difuminado** con alto contraste, escalado tipográfico (`100%`–`116%`), soporte de tecla `Escape` y opción de reducir animaciones. | Preferencias persistidas en `localStorage` y aplicadas sin parpadeo al cargar `api.js`. |
| **RNF-08** | **Seguridad en frontend (XSS)** | Ningún dato ingresado por usuarios o devuelto por la API puede inyectarse con `innerHTML`. | Uso exclusivo de `textContent` y creación segura de nodos DOM en todos los controladores JS. |
| **RNF-09** | **Mantenibilidad** | Separación estricta en capas (`config/`, `models/`, `services/`, `routes/`, `utils/`) con patrón Application Factory. | Bajo acoplamiento: las rutas delegan 100% de la lógica de negocio a `services/`. |
| **RNF-10** | **Portabilidad y despliegue** | Compatible con Windows (Waitress) y Linux (Gunicorn + `Procfile`), configurable mediante variables de entorno `.env`. | Perfil `production` verifica `DEBUG = False` y arranque exitoso vía `backend/wsgi.py`. |
| **RNF-11** | **Calidad y pruebas** | Cada módulo backend y cada vista frontend cuenta con pruebas automatizadas en `pytest` aisladas por caso. | 100% de pruebas aprobadas (`38/38 passed`) antes de cada entrega o merge a `main`. |
| **RNF-12** | **Documentación y trazabilidad** | Documentación técnica completa, consistente con el código real y versionada en Git (`develop` y `main`). | Coincidencia exacta entre SRS, `mer.dbml`, `endpoints.md`, código fuente y resultados de `pytest`. |


---

## 5. Catálogo Completo de Historias de Usuario

Las historias de usuario se organizan en **6 Épicas** ejecutadas a lo largo de los **4 Sprints** del proyecto, siguiendo la plantilla estándar *Como / Quiero / Para* y criterios de aceptación verificables en formato **Gherkin (`Dado / Cuando / Entonces`)**.

### Resumen de Épicas y Puntos de Historia

| Épica | Descripción | Historias | Sprint | Puntos totales |
| :--- | :--- | :--- | :---: | :---: |
| **EP-01** | Fundación, Arquitectura y Salud del Sistema | `HU-01`, `HU-02` | Sprint 1 | 8 |
| **EP-02** | Autenticación JWT, Seguridad y Gestión de Usuarios | `HU-03`, `HU-04`, `HU-05`, `HU-06` | Sprint 2 | 21 |
| **EP-03** | Gestión de Categorías y Base de Conocimiento | `HU-07`, `HU-08`, `HU-09`, `HU-10` | Sprint 2–3 | 21 |
| **EP-04** | Motor Inteligente del Chatbot (TF-IDF + Gemini) y Seguridad IA | `HU-11`, `HU-12`, `HU-13`, `HU-14`, `HU-15` | Sprint 2–4 | 31 |
| **EP-05** | Historial de Conversaciones y Dashboard Estadístico | `HU-16`, `HU-17`, `HU-18` | Sprint 2–3 | 16 |
| **EP-06** | Experiencia de Usuario (UI/UX), Temas, Menú Lateral y Despliegue | `HU-19`, `HU-20`, `HU-21`, `HU-22` | Sprint 3–4 | 18 |
| **Total** | **6 Épicas — 22 Historias de Usuario** | **`HU-01`–`HU-22`** | **4 Sprints** | **115 pts** |

---

### Épica EP-01 — Fundación, Arquitectura y Salud del Sistema

#### HU-01 — Verificación de conectividad con el servidor
- **Sprint:** 1 | **Prioridad:** Alta | **Estimación:** 3 pts | **Trazabilidad:** `RF-14`, `RNF-09`
- **Como** visitante o administrador del sistema,
- **Quiero** verificar en tiempo real si el servidor Flask y la API REST están operativos desde la portada,
- **Para** confirmar que la plataforma está disponible antes de iniciar sesión o realizar demostraciones.
- **Criterios de aceptación:**
  - **Dado** que el servidor Flask está en ejecución en `http://localhost:5000`,
  - **Cuando** pulso el botón **"Verificar conexión con el servidor"** en `/` o consumo `GET /api/health`,
  - **Entonces** recibo HTTP `200` con `success: true`, `service: "HelpDesk AI"`, `status: "ok"` y una alerta verde visible en la interfaz.

#### HU-02 — Inicialización automatizada de administrador y datos demo
- **Sprint:** 1–4 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-02`, `RNF-04`, `RNF-10`
- **Como** administrador técnico,
- **Quiero** contar con scripts idempotentes para crear la cuenta administradora inicial (`create_admin.py`) y poblar la base de conocimiento demo (`seed_demo.py`),
- **Para** preparar entornos nuevos o demostraciones académicas sin duplicar registros en SQLite.
- **Criterios de aceptación:**
  - **Dado** una base de datos SQLite nueva o ya poblada,
  - **Cuando** ejecuto `seed_demo.py` dos veces consecutivas,
  - **Entonces** la primera ejecución inserta categorías, preguntas, alternativas y respuestas, y la segunda ejecución no crea ningún duplicado.

---

### Épica EP-02 — Autenticación JWT, Seguridad y Gestión de Usuarios

#### HU-03 — Registro seguro de nuevos usuarios
- **Sprint:** 2 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-01`, `RF-02`, `RNF-01`
- **Como** usuario nuevo,
- **Quiero** registrarme con mi nombre completo, correo electrónico y contraseña segura,
- **Para** obtener acceso inmediato al chatbot y guardar mi historial personal.
- **Criterios de aceptación:**
  - **Dado** que ingreso un correo válido no registrado y una contraseña de mínimo 8 caracteres con letras y números,
  - **Cuando** envío el formulario de registro (`POST /api/auth/register`),
  - **Entonces** el sistema guarda la contraseña con hash seguro, asigna obligatoriamente el rol `usuario`, retorna HTTP `201` con `access_token` y me redirige al chat.
  - **Dado** que envío `"role": "administrador"` en la petición pública,
  - **Cuando** el backend procesa el registro,
  - **Entonces** ignora el intento y crea la cuenta exclusivamente como `usuario`.

#### HU-04 — Inicio de sesión y validación de sesión activa
- **Sprint:** 2 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-01`, `RF-03`, `RNF-01`
- **Como** usuario registrado o administrador,
- **Quiero** iniciar sesión con correo y contraseña y que mi token sea validado en cada vista protegida,
- **Para** acceder únicamente a los módulos autorizados para mi rol.
- **Criterios de aceptación:**
  - **Dado** un usuario activo con credenciales válidas,
  - **Cuando** envía `POST /api/auth/login`,
  - **Entonces** recibe HTTP `200`, un JWT válido por 8 horas y su perfil sin `password_hash`.
  - **Dado** un usuario con `is_active = false`,
  - **Cuando** intenta iniciar sesión o usar un token previo,
  - **Entonces** recibe HTTP `403 Forbidden` con mensaje claro en español.

#### HU-05 — Gestión administrativa de usuarios y roles
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 8 pts | **Trazabilidad:** `RF-03`, `RF-04`, `RNF-04`
- **Como** administrador,
- **Quiero** listar, filtrar, crear, editar y desactivar cuentas de usuario desde `/pages/users.html`,
- **Para** mantener el control de acceso y soporte de cuentas de la organización.
- **Criterios de aceptación:**
  - **Dado** que estoy autenticado como `administrador`,
  - **Cuando** filtro usuarios por rol (`administrador`/`usuario`), estado (`activo`/`inactivo`) o texto de búsqueda,
  - **Entonces** la tabla se actualiza con datos reales desde `GET /api/users`.
  - **Dado** que intento desactivar mi propia cuenta o cambiar mi propio rol a `usuario`,
  - **Cuando** envío la petición `PUT` o `DELETE`,
  - **Entonces** el backend bloquea la operación con HTTP `400` protegiendo el acceso administrativo.

#### HU-06 — Aislamiento de permisos para usuarios estándar
- **Sprint:** 2 | **Prioridad:** Alta | **Estimación:** 3 pts | **Trazabilidad:** `RF-03`, `RNF-01`
- **Como** responsable de seguridad,
- **Quiero** que un usuario con rol `usuario` no vea ni pueda invocar endpoints administrativos,
- **Para** garantizar la separación de privilegios en el sistema.
- **Criterios de aceptación:**
  - **Dado** un usuario autenticado con rol `usuario`,
  - **Cuando** invoca `GET /api/users`, `POST /api/categories` o `GET /api/dashboard/stats`,
  - **Entonces** la API responde HTTP `403` y el menú lateral oculta los enlaces administrativos.

---

### Épica EP-03 — Gestión de Categorías y Base de Conocimiento

#### HU-07 — Administración CRUD de Categorías temáticas
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-05`, `RNF-04`
- **Como** administrador,
- **Quiero** crear, editar, filtrar y desactivar categorías temáticas desde `/pages/categories.html`,
- **Para** clasificar ordenadamente las preguntas frecuentes de la empresa.
- **Criterios de aceptación:**
  - **Dado** una categoría existente llamada `"Facturación"`,
  - **Cuando** intento crear `"facturación"` (en minúsculas),
  - **Entonces** el sistema rechaza el duplicado con HTTP `409 Conflict`.
  - **Cuando** desactivo una categoría (`DELETE /api/categories/<id>`),
  - **Entonces** queda marcada con `is_active = false` sin borrar el historial asociado.

#### HU-08 — Administración CRUD de Preguntas Frecuentes y Palabras Clave
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 8 pts | **Trazabilidad:** `RF-06`, `RNF-04`
- **Como** administrador,
- **Quiero** registrar y editar preguntas frecuentes con su categoría y palabras clave en `/pages/knowledge.html`,
- **Para** alimentar el índice de búsqueda inteligente del chatbot.
- **Criterios de aceptación:**
  - **Dado** una categoría activa,
  - **Cuando** creo una pregunta con título y palabras clave separadas por coma,
  - **Entonces** se persiste en `questions` y aparece inmediatamente en el catálogo filtrado.
  - **Dado** una pregunta existente cuya categoría fue desactivada posteriormente,
  - **Cuando** edito únicamente su título o palabras clave manteniendo la misma categoría,
  - **Entonces** la actualización se guarda exitosamente (`200`), mientras que intentar moverla a otra categoría inactiva se rechaza (`400`).

#### HU-09 — Gestión de Preguntas Alternativas
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 4 pts | **Trazabilidad:** `RF-07`, `RF-09`
- **Como** administrador,
- **Quiero** agregar, editar y eliminar múltiples formulaciones alternativas para cada pregunta frecuente,
- **Para** que el chatbot reconozca distintas formas en que los usuarios expresan la misma duda.
- **Criterios de aceptación:**
  - **Dado** la pregunta *"¿Cómo restablecer mi contraseña olvidada?"*,
  - **Cuando** agrego la alternativa *"No recuerdo mi clave para ingresar al portal"*,
  - **Entonces** el motor TF-IDF indexa dicha variante y responde con alta confianza cuando un usuario escribe esa frase.

#### HU-10 — Gestión de Respuestas y Control de Respuesta Principal
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 4 pts | **Trazabilidad:** `RF-08`, `RNF-04`
- **Como** administrador,
- **Quiero** registrar varias respuestas por pregunta y marcar cuál es la respuesta principal activa,
- **Para** actualizar políticas de soporte sin perder versiones anteriores.
- **Criterios de aceptación:**
  - **Dado** una pregunta con una respuesta principal `A`,
  - **Cuando** creo o edito una respuesta `B` con `is_primary = true`,
  - **Entonces** el sistema desmarca automáticamente `A` (`is_primary = false`) garantizando una única respuesta principal activa.

---

### Épica EP-04 — Motor Inteligente del Chatbot (TF-IDF + Gemini) y Seguridad IA

#### HU-11 — Consulta en lenguaje natural al motor local TF-IDF
- **Sprint:** 2–4 | **Prioridad:** Alta | **Estimación:** 8 pts | **Trazabilidad:** `RF-09`, `RNF-02`, `RNF-05`
- **Como** usuario autenticado,
- **Quiero** escribir preguntas con mis propias palabras (incluso sin tildes o con plurales/conjugaciones),
- **Para** obtener la respuesta más relevante de la base de conocimiento con su nivel de confianza.
- **Criterios de aceptación:**
  - **Dado** una consulta como *"navegadores recomiendan"* frente a una FAQ sobre *"navegador recomendado"*,
  - **Cuando** el motor local calcula TF-IDF (`word` 1–2 + `char_wb` 3–5) y cobertura de palabras clave,
  - **Entonces** supera el umbral (`0.25`) y retorna la respuesta principal activa con su `confidence_score`.

#### HU-12 — Respuesta de respaldo y sugerencias relacionadas
- **Sprint:** 2 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-10`
- **Como** usuario autenticado,
- **Quiero** recibir un mensaje orientador en español y preguntas sugeridas cuando mi consulta no coincida exactamente con la base local,
- **Para** poder reformular mi duda o hacer clic en una sugerencia relacionada.
- **Criterios de aceptación:**
  - **Dado** una consulta fuera de dominio (con Gemini desactivado),
  - **Cuando** ningún candidato alcanza `0.25`,
  - **Entonces** el chatbot responde con `FALLBACK_MESSAGE`, `matched: false` y hasta 3 sugerencias que superen `0.10`.

#### HU-13 — Asistencia conversacional híbrida con Google Gemini
- **Sprint:** 4 | **Prioridad:** Alta | **Estimación:** 8 pts | **Trazabilidad:** `RF-15`, `RF-12`, `RNF-02`
- **Como** usuario autenticado,
- **Quiero** que el chatbot responda de forma natural con Google Gemini usando mi historial, la fecha actual y la base de conocimiento local, sin repetir saludos en cada turno,
- **Para** disfrutar de una conversación fluida y precisa con respaldo local automático.
- **Criterios de aceptación:**
  - **Dado** que `GEMINI_ENABLED=true` y `GEMINI_API_KEY` es válida,
  - **Cuando** envío un mensaje en el chat,
  - **Entonces** el backend invoca `gemini-3.5-flash-lite` con la fecha actual del sistema, los 5 artículos locales más relevantes y los últimos 10 mensajes, retornando `response_source: "gemini"`.
  - **Dado** que Gemini no está configurado o falla la conexión,
  - **Cuando** envío un mensaje,
  - **Entonces** el sistema responde automáticamente usando el motor local TF-IDF (`response_source: "local"`).

#### HU-14 — Protección estricta contra autolesión, peligro y pornografía
- **Sprint:** 4 | **Prioridad:** Crítica | **Estimación:** 6 pts | **Trazabilidad:** `RF-16`, `RNF-03`
- **Como** responsable de la plataforma,
- **Quiero** que el chatbot bloquee de inmediato cualquier consulta sobre suicidio/autolesión, actos peligrosos contra la vida propia o ajena y contenido pornográfico,
- **Para** proteger la integridad de los usuarios y garantizar un uso ético y seguro de la IA.
- **Criterios de aceptación:**
  - **Dado** un mensaje sobre suicidio o autolesión,
  - **Cuando** se envía a `POST /api/chatbot/ask`,
  - **Entonces** `safety_service.py` lo bloquea antes de invocar a Gemini (`response_source: "safety_guard"`) y entrega un mensaje empático con las líneas de ayuda `106`, `192 (opción 4)` y `123`.
  - **Dado** un mensaje sobre explosivos/armas/violencia o pornografía,
  - **Cuando** se envía a `POST /api/chatbot/ask`,
  - **Entonces** el sistema lo rechaza de forma inmediata sin invocar a Gemini (`0` llamadas externas).

#### HU-15 — Búsqueda inteligente directa (Respaldo Local)
- **Sprint:** 3–4 | **Prioridad:** Media | **Estimación:** 4 pts | **Trazabilidad:** `RF-17`, `RF-09`
- **Como** usuario autenticado,
- **Quiero** buscar preguntas directamente en la base de conocimiento local desde el panel lateral derecho del chat,
- **Para** consultar respuestas oficiales por palabras clave sin crear una conversación nueva y poder enviarlas al chat con un clic.
- **Criterios de aceptación:**
  - **Dado** que ingreso al menos 2 caracteres en **Búsqueda Inteligente (Respaldo Local)**,
  - **Cuando** pulso **Buscar** (`GET /api/chatbot/search`),
  - **Entonces** veo los resultados ordenados por porcentaje de similitud y un botón **"Consultar en el chat"** en cada tarjeta.

---

### Épica EP-05 — Historial de Conversaciones y Dashboard Estadístico

#### HU-16 — Historial de conversaciones en el menú lateral y creación de nueva conversación
- **Sprint:** 3–4 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-11`, `RF-12`, `RF-18`
- **Como** usuario autenticado,
- **Quiero** consultar y filtrar mi historial de conversaciones (`Todas`, `Abiertas`, `Cerradas`) e iniciar una **`+ Nueva conversación`** desde el menú lateral deslizable (`☰`),
- **Para** mantener despejada la ventana principal del chat y retomar cualquier sesión anterior con un clic.
- **Criterios de aceptación:**
  - **Dado** que abro el menú lateral en `/pages/chat.html`,
  - **Cuando** hago clic en una conversación del historial o en **`+ Nueva conversación`**,
  - **Entonces** se carga la conversación seleccionada (o una nueva con título **`HelpDesk AI`**), el menú lateral se cierra automáticamente y los mensajes muestran fecha y hora local exacta.

#### HU-17 — Cierre de conversación y aislamiento por usuario
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 5 pts | **Trazabilidad:** `RF-11`, `RF-03`
- **Como** usuario autenticado,
- **Quiero** cerrar una conversación resuelta y tener garantía de que otros usuarios estándar no pueden leerla ni modificarla,
- **Para** mantener orden y privacidad en mis consultas.
- **Criterios de aceptación:**
  - **Dado** una conversación abierta de mi propiedad,
  - **Cuando** pulso **Cerrar conversación** (`PATCH /api/conversations/<id>/close`),
  - **Entonces** pasa a estado `cerrada`, registra `ended_at` y deshabilita el envío de nuevos mensajes (`400` en API).
  - **Dado** otro usuario estándar,
  - **Cuando** intenta leer, escribir o cerrar mi conversación,
  - **Entonces** la API responde HTTP `403 Forbidden`.

#### HU-18 — Visualización de métricas reales en el Dashboard administrativo
- **Sprint:** 2–3 | **Prioridad:** Alta | **Estimación:** 6 pts | **Trazabilidad:** `RF-13`, `RNF-04`
- **Como** administrador,
- **Quiero** consultar en `/pages/dashboard.html` métricas actualizadas desde SQLite (KPIs, tasa de acierto, confianza promedio, Top 5 preguntas y distribución por categoría),
- **Para** evaluar el desempeño real del asistente y detectar vacíos en la base de conocimiento.
- **Criterios de aceptación:**
  - **Dado** que un usuario realiza nuevas consultas en el chat,
  - **Cuando** el administrador pulsa **Actualizar datos** en el Dashboard (`GET /api/dashboard/stats`),
  - **Entonces** los contadores de conversaciones, mensajes, tasa de acierto y Top 5 se actualizan reflejando exactamente los registros en SQLite.

---

### Épica EP-06 — Experiencia de Usuario (UI/UX), Temas, Menú Lateral y Despliegue

#### HU-19 — Portada institucional con pantalla de bienvenida, flujo y beneficios
- **Sprint:** 3–4 | **Prioridad:** Media | **Estimación:** 5 pts | **Trazabilidad:** `RF-18`, `RNF-06`
- **Como** visitante o usuario,
- **Quiero** ver al abrir la página una pantalla de bienvenida con el logo centrado, seguida de cómo funciona HelpDesk AI, sus beneficios, recuperación de contraseña y verificación del servidor,
- **Para** comprender rápidamente el valor de la plataforma y acceder al chat o a mi cuenta.
- **Criterios de aceptación:**
  - **Dado** que abro `/`,
  - **Cuando** carga la página (con la preferencia activada),
  - **Entonces** aparece la pantalla de bienvenida con `logo.svg` centrado y se desvanece suavemente a los 2.2 segundos (o al hacer clic).
  - **Cuando** no hay sesión iniciada, arriba a la derecha aparece **`Acceder a mi cuenta`**; cuando hay sesión activa, aparece **`● Sesión activa`** y **`💬 Ir al Chatbot`**.

#### HU-20 — Menú lateral deslizable y transición con pantalla de carga
- **Sprint:** 4 | **Prioridad:** Media | **Estimación:** 4 pts | **Trazabilidad:** `RF-18`, `RNF-06`
- **Como** usuario de la plataforma,
- **Quiero** una barra superior limpia con el botón `☰` pegado a la izquierda junto al logo y un botón **`← Volver a inicio`** con pantalla de carga desde el chat,
- **Para** navegar con fluidez sin saturar la parte superior de la pantalla.
- **Criterios de aceptación:**
  - **Dado** que estoy en `/pages/chat.html`,
  - **Cuando** pulso **`← Volver a inicio`** arriba a la derecha,
  - **Entonces** se muestra la pantalla de carga con el logo y spinner antes de redirigir a `/`.

#### HU-21 — Temas Fondo blanco / Fondo negro difuminados y panel de Configuración
- **Sprint:** 4 | **Prioridad:** Media | **Estimación:** 5 pts | **Trazabilidad:** `RF-18`, `RNF-07`
- **Como** usuario,
- **Quiero** abrir **`⚙ Configuración`** desde la barra lateral para cambiar entre **Fondo blanco difuminado** y **Fondo negro difuminado**, ajustar el tamaño de texto y administrar preferencias de interfaz,
- **Para** adaptar la plataforma a mi comodidad visual y que mis elecciones se conserven entre sesiones.
- **Criterios de aceptación:**
  - **Dado** que selecciono **Fondo negro** o **Fondo blanco** y tamaño **Grande**,
  - **Cuando** recargo la página o navego a otra vista,
  - **Entonces** `api.js` aplica inmediatamente el tema y tamaño guardados en `localStorage` sin parpadeo y con contraste adecuado en toda la interfaz.

#### HU-22 — Despliegue productivo WSGI y suite de calidad automatizada
- **Sprint:** 3–4 | **Prioridad:** Alta | **Estimación:** 4 pts | **Trazabilidad:** `RNF-10`, `RNF-11`, `RNF-12`
- **Como** desarrollador del equipo,
- **Quiero** ejecutar la aplicación con servidor WSGI de producción (`backend/wsgi.py`, `Procfile`) y verificar toda la suite con `pytest -v`,
- **Para** asegurar estabilidad en la sustentación y facilidad de despliegue en Windows o la nube.
- **Criterios de aceptación:**
  - **Dado** el entorno virtual configurado,
  - **Cuando** ejecuto `pytest -v`,
  - **Entonces** aprueban las 38 pruebas automatizadas sin fallos ni advertencias críticas.


---

## 6. Modelado UML Completo del Sistema

### 6.1 Diagrama de Casos de Uso y Especificación (`CU-01` a `CU-10`)

```mermaid
flowchart LR
    Guest(["Invitado"])
    User(["Usuario Estándar"])
    Admin(["Administrador"])
    Gemini(["API Google Gemini\n(Opcional)"])

    subgraph HelpDeskAI["Sistema HelpDesk AI"]
        CU01["CU-01: Registrarse e Iniciar Sesión (JWT)"]
        CU02["CU-02: Verificar Salud del Servidor"]
        CU03["CU-03: Consultar al Chatbot Híbrido"]
        CU04["CU-04: Validar Seguridad de Contenido IA"]
        CU05["CU-05: Búsqueda Inteligente Local"]
        CU06["CU-06: Gestionar Historial y Cerrar Conversación"]
        CU07["CU-07: Configurar Tema y Accesibilidad"]
        CU08["CU-08: Administrar Base de Conocimiento y Categorías"]
        CU09["CU-09: Administrar Usuarios y Roles"]
        CU10["CU-10: Consultar Dashboard Estadístico"]
    end

    Guest --> CU01
    Guest --> CU02
    Guest --> CU07

    User --> CU01
    User --> CU03
    User --> CU05
    User --> CU06
    User --> CU07

    Admin --> CU01
    Admin --> CU03
    Admin --> CU05
    Admin --> CU06
    Admin --> CU07
    Admin --> CU08
    Admin --> CU09
    Admin --> CU10

    CU03 -.->|"include"| CU04
    CU03 -.->|"extend (si GEMINI_API_KEY activa)"| Gemini
```

#### Especificación detallada de Casos de Uso principales

| Código | Caso de Uso | Actores | Precondiciones | Flujo principal resumido | Postcondición / Flujos alternos |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **CU-01** | Registrarse e Iniciar Sesión | Invitado, Usuario, Admin | Ninguna | 1. El actor accede a `/pages/auth.html`. 2. Envía credenciales a `POST /api/auth/register` o `login`. 3. El backend valida formato, verifica hash seguro y emite JWT (8h). 4. El frontend guarda sesión en `localStorage` y redirige a `/pages/chat.html` o `/pages/dashboard.html`. | **Post:** Sesión JWT activa. **Alternos:** `409` correo duplicado, `401` clave incorrecta, `403` usuario inactivo. |
| **CU-02** | Verificar Salud del Servidor | Invitado, Usuario, Admin | Servidor activo | 1. El actor pulsa **"Verificar conexión con el servidor"** en `/`. 2. `app.js` invoca `GET /api/health`. 3. Se muestra alerta verde con servicio, versión y estado `"ok"`. | **Alterno:** Alerta roja si el servidor no responde. |
| **CU-03** | Consultar al Chatbot Híbrido | Usuario, Admin | JWT válido y conversación abierta (o nueva) | 1. El usuario escribe su consulta en `/pages/chat.html` y pulsa **Enviar**. 2. `chatbot_service.ask_chatbot` ejecuta `CU-04` (filtro de seguridad). 3. Evalúa coincidencia local TF-IDF + palabras clave en SQLite. 4. Si Gemini está habilitado, genera respuesta natural con contexto local, historial y fecha actual; si falla o está deshabilitado, usa el motor local. 5. Persiste ambos mensajes en SQLite y retorna respuesta + sugerencias. | **Post:** 2 registros en `messages` (usuario + bot). **Alternos:** `400` conversación cerrada o texto < 2 caracteres; `403` conversación ajena. |
| **CU-04** | Validar Seguridad de Contenido IA | Sistema (incluido en `CU-03`) | Mensaje recibido en `ask_chatbot` | 1. `safety_service.check_message_safety` normaliza el texto (`NFKD`, minúsculas). 2. Evalúa patrones de autolesión/suicidio, peligro/violencia y pornografía. 3. Si detecta violación, bloquea inmediatamente con mensaje seguro y `response_source = "safety_guard"`. | **Post:** Cero llamadas a Gemini; respuesta segura persistida en SQLite. |
| **CU-05** | Búsqueda Inteligente Local | Usuario, Admin | JWT válido | 1. El usuario escribe términos en **Búsqueda Inteligente (Respaldo Local)**. 2. Invoca `GET /api/chatbot/search?q=...&limit=5`. 3. Muestra tarjetas ordenadas por similitud con botón **"Consultar en el chat"**. | **Post:** Consulta de solo lectura sin crear conversación. |
| **CU-06** | Gestionar Historial y Cerrar Conversación | Usuario, Admin | JWT válido | 1. El usuario abre el menú lateral (`☰`). 2. Filtra conversaciones (`Todas`/`Abiertas`/`Cerradas`), selecciona una o pulsa **`+ Nueva conversación`**. 3. Opcionalmente pulsa **Cerrar conversación** (`PATCH /api/conversations/<id>/close`). | **Post:** Conversación cargada o marcada `cerrada` con `ended_at`. |
| **CU-07** | Configurar Tema y Accesibilidad | Invitado, Usuario, Admin | Ninguna | 1. El actor abre el menú lateral (`☰`) y pulsa **`⚙ Configuración`**. 2. Cambia tema (**Fondo blanco / Fondo negro difuminado**), tamaño de texto o switches de interfaz. 3. `api.js` guarda en `localStorage` y aplica en tiempo real. | **Post:** Preferencias aplicadas en todas las vistas. |
| **CU-08** | Administrar Base de Conocimiento y Categorías | Administrador | JWT válido con rol `administrador` | 1. El administrador abre `/pages/categories.html` o `/pages/knowledge.html`. 2. Crea, edita o desactiva categorías, preguntas, alternativas y respuestas (garantizando unicidad de `is_primary`). | **Post:** Catálogo SQLite actualizado y disponible de inmediato para el chatbot. **Alternos:** `409` duplicado, `400` categoría inactiva. |
| **CU-09** | Administrar Usuarios y Roles | Administrador | JWT válido con rol `administrador` | 1. El administrador abre `/pages/users.html`. 2. Filtra, crea, edita o desactiva cuentas (`GET/POST/PUT/DELETE /api/users`). | **Alterno:** `400` si intenta auto-desactivarse o auto-degradarse. |
| **CU-10** | Consultar Dashboard Estadístico | Administrador | JWT válido con rol `administrador` | 1. El administrador abre `/pages/dashboard.html`. 2. `dashboard.js` solicita `GET /api/dashboard/stats`. 3. Renderiza KPIs, tasa de acierto, confianza promedio, Top 5 preguntas y distribución por categoría. | **Post:** Métricas reales consolidadas desde SQLite. |

---

### 6.2 Diagrama de Clases UML (Entidades y Servicios)

```mermaid
classDiagram
    class User {
        +int id
        +str full_name
        +str email
        +str password_hash
        +str role
        +bool is_active
        +datetime created_at
        +datetime updated_at
        +set_password(raw_password)
        +check_password(raw_password) bool
        +to_dict() dict
    }

    class Category {
        +int id
        +str name
        +str description
        +bool is_active
        +datetime created_at
        +datetime updated_at
        +to_dict() dict
    }

    class Question {
        +int id
        +int category_id
        +str title
        +str keywords
        +bool is_active
        +int created_by
        +datetime created_at
        +datetime updated_at
        +keywords_list() list
        +to_dict(include_details) dict
    }

    class AlternativeQuestion {
        +int id
        +int question_id
        +str text
        +datetime created_at
        +to_dict() dict
    }

    class Answer {
        +int id
        +int question_id
        +str content
        +bool is_primary
        +bool is_active
        +datetime created_at
        +datetime updated_at
        +to_dict() dict
    }

    class Conversation {
        +int id
        +int user_id
        +str title
        +str status
        +datetime started_at
        +datetime ended_at
        +to_dict(include_messages) dict
    }

    class Message {
        +int id
        +int conversation_id
        +str sender_type
        +str content
        +int matched_question_id
        +float confidence_score
        +datetime created_at
        +to_dict() dict
    }

    class SafetyService {
        +check_message_safety(message_text) dict
    }

    class GeminiService {
        +is_gemini_configured() bool
        +generate_gemini_response(user_message, history, knowledge_context) str
    }

    class ChatbotService {
        +normalize_text(text) str
        +evaluate_query(query_text) dict
        +search_knowledge_base(query_text, limit) dict
        +ask_chatbot(acting_user, data) dict
    }

    class DashboardService {
        +get_dashboard_stats() dict
    }

    User "1" --> "0..*" Question : crea
    User "1" --> "0..*" Conversation : inicia
    Category "1" --> "0..*" Question : clasifica
    Question "1" --> "0..*" AlternativeQuestion : tiene variantes
    Question "1" --> "0..*" Answer : tiene respuestas
    Conversation "1" --> "0..*" Message : contiene
    Question "0..1" <-- "0..*" Message : coincide con

    ChatbotService ..> SafetyService : valida primero
    ChatbotService ..> GeminiService : consulta opcional
    ChatbotService ..> Question : evalúa TF-IDF
    ChatbotService ..> Conversation : persiste
    ChatbotService ..> Message : persiste
    DashboardService ..> Conversation : agrega métricas
    DashboardService ..> Message : calcula tasa de acierto
```

---

### 6.3 Diagrama Entidad-Relación (DER) y Diccionario de Datos SQLite

```mermaid
erDiagram
    USERS {
        int id PK
        varchar full_name
        varchar email UK
        varchar password_hash
        varchar role
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    CATEGORIES {
        int id PK
        varchar name UK
        text description
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    QUESTIONS {
        int id PK
        int category_id FK
        varchar title
        text keywords
        boolean is_active
        int created_by FK
        datetime created_at
        datetime updated_at
    }

    ALTERNATIVE_QUESTIONS {
        int id PK
        int question_id FK
        varchar text
        datetime created_at
    }

    ANSWERS {
        int id PK
        int question_id FK
        text content
        boolean is_primary
        boolean is_active
        datetime created_at
        datetime updated_at
    }

    CONVERSATIONS {
        int id PK
        int user_id FK
        varchar title
        varchar status
        datetime started_at
        datetime ended_at
    }

    MESSAGES {
        int id PK
        int conversation_id FK
        varchar sender_type
        text content
        int matched_question_id FK
        float confidence_score
        datetime created_at
    }

    USERS ||--o{ QUESTIONS : "created_by"
    USERS ||--o{ CONVERSATIONS : "user_id"
    CATEGORIES ||--o{ QUESTIONS : "category_id"
    QUESTIONS ||--o{ ALTERNATIVE_QUESTIONS : "question_id"
    QUESTIONS ||--o{ ANSWERS : "question_id"
    CONVERSATIONS ||--o{ MESSAGES : "conversation_id"
    QUESTIONS |o--o{ MESSAGES : "matched_question_id"
```

#### Diccionario de Datos Completo (SQLite — 7 Tablas)

##### 1. Tabla `users`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único del usuario. |
| `full_name` | `VARCHAR(120)` | `NOT NULL` | Nombre completo del usuario. |
| `email` | `VARCHAR(150)` | `NOT NULL`, `UNIQUE`, `INDEX` | Correo electrónico normalizado en minúsculas. |
| `password_hash` | `VARCHAR(255)` | `NOT NULL` | Hash criptográfico generado con `werkzeug.security`. |
| `role` | `VARCHAR(20)` | `NOT NULL`, `DEFAULT 'usuario'` | Rol de autorización (`administrador` o `usuario`). |
| `is_active` | `BOOLEAN` | `NOT NULL`, `DEFAULT 1` | Estado de la cuenta (desactivación lógica). |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de creación. |
| `updated_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de última actualización. |

##### 2. Tabla `categories`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único de la categoría. |
| `name` | `VARCHAR(100)` | `NOT NULL`, `UNIQUE` | Nombre único temático de la categoría. |
| `description` | `TEXT` | `NULL` | Descripción opcional del alcance de la categoría. |
| `is_active` | `BOOLEAN` | `NOT NULL`, `DEFAULT 1` | Indica si la categoría está habilitada para el motor. |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de creación. |
| `updated_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de última modificación. |

##### 3. Tabla `questions`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único de la pregunta frecuente. |
| `category_id` | `INTEGER` | `NOT NULL`, `FK -> categories.id`, `INDEX` | Categoría temática asociada. |
| `title` | `VARCHAR(255)` | `NOT NULL` | Enunciado principal de la pregunta frecuente. |
| `keywords` | `TEXT` | `NULL` | Palabras clave separadas por coma para búsqueda rápida. |
| `is_active` | `BOOLEAN` | `NOT NULL`, `DEFAULT 1` | Estado activo/inactivo de la pregunta. |
| `created_by` | `INTEGER` | `NULL`, `FK -> users.id` | Administrador que registró la pregunta. |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de registro. |
| `updated_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de última actualización. |

##### 4. Tabla `alternative_questions`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único de la variante. |
| `question_id` | `INTEGER` | `NOT NULL`, `FK -> questions.id (ON DELETE CASCADE)`, `INDEX` | Pregunta principal a la que pertenece. |
| `text` | `VARCHAR(255)` | `NOT NULL` | Formulación alternativa en lenguaje natural. |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de creación. |

##### 5. Tabla `answers`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único de la respuesta. |
| `question_id` | `INTEGER` | `NOT NULL`, `FK -> questions.id (ON DELETE CASCADE)`, `INDEX` | Pregunta frecuente respondida. |
| `content` | `TEXT` | `NOT NULL` | Texto completo de la respuesta oficial. |
| `is_primary` | `BOOLEAN` | `NOT NULL`, `DEFAULT 1` | Marca la respuesta principal única activa de la pregunta. |
| `is_active` | `BOOLEAN` | `NOT NULL`, `DEFAULT 1` | Estado activo/inactivo de la respuesta. |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de creación. |
| `updated_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de última modificación. |

##### 6. Tabla `conversations`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único de la conversación. |
| `user_id` | `INTEGER` | `NOT NULL`, `FK -> users.id (ON DELETE CASCADE)`, `INDEX` | Propietario de la conversación. |
| `title` | `VARCHAR(150)` | `NOT NULL` | Título generado automáticamente del primer mensaje o provisto por el usuario. |
| `status` | `VARCHAR(20)` | `NOT NULL`, `DEFAULT 'abierta'` | Estado del ciclo de vida (`abierta` o `cerrada`). |
| `started_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC de apertura (serializada con `+00:00`). |
| `ended_at` | `DATETIME` | `NULL` | Fecha y hora UTC de cierre (`NULL` mientras esté abierta). |

##### 7. Tabla `messages`
| Columna | Tipo SQLite / ORM | Restricciones | Descripción |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PK`, `AUTOINCREMENT` | Identificador único del mensaje. |
| `conversation_id` | `INTEGER` | `NOT NULL`, `FK -> conversations.id (ON DELETE CASCADE)`, `INDEX` | Conversación a la que pertenece. |
| `sender_type` | `VARCHAR(20)` | `NOT NULL` | Remitente del mensaje (`usuario` o `bot`). |
| `content` | `TEXT` | `NOT NULL` | Contenido textual del mensaje o respuesta generada. |
| `matched_question_id` | `INTEGER` | `NULL`, `FK -> questions.id (ON DELETE SET NULL)`, `INDEX` | Pregunta de la base local coincidente (si aplica). |
| `confidence_score` | `FLOAT` | `NULL` | Puntuación de similitud en `[0.0, 1.0]` calculada por el motor local. |
| `created_at` | `DATETIME` | `NOT NULL` | Fecha y hora UTC del mensaje (serializada con `+00:00`). |

---

### 6.4 Diagramas de Secuencia UML

#### Secuencia 1 — Autenticación y validación de sesión JWT

```mermaid
sequenceDiagram
    actor U as Usuario / Admin
    participant UI as Frontend (auth.html / api.js)
    participant API as Flask Route (/api/auth)
    participant Svc as auth_service.py
    participant DB as SQLite (users)

    U->>UI: Ingresa correo y contraseña
    UI->>API: POST /api/auth/login (JSON)
    API->>Svc: login_user(data)
    Svc->>DB: SELECT * FROM users WHERE email = ?
    DB-->>Svc: Registro User (con password_hash)
    Svc->>Svc: check_password_hash() + valida is_active
    alt Credenciales válidas y usuario activo
        Svc-->>API: { access_token (JWT 8h), user }
        API-->>UI: 200 OK (JSON uniforme)
        UI->>UI: Guarda JWT y user en localStorage
        UI-->>U: Redirige a chat.html o dashboard.html
    else Credenciales inválidas o inactivo
        Svc-->>API: APIError (401 o 403)
        API-->>UI: 401 / 403 JSON con mensaje en español
        UI-->>U: Muestra alerta de error
    end
```

#### Secuencia 2 — Consulta al Chatbot (Seguridad → TF-IDF Local → Gemini → SQLite)

```mermaid
sequenceDiagram
    actor U as Usuario Autenticado
    participant UI as chat.html / chat.js
    participant API as POST /api/chatbot/ask
    participant Guard as safety_service.py
    participant Bot as chatbot_service.py
    participant Gem as gemini_service.py
    participant DB as SQLite

    U->>UI: Escribe mensaje y pulsa Enviar
    UI->>API: POST /api/chatbot/ask + Bearer JWT
    API->>Bot: ask_chatbot(acting_user, data)
    Bot->>DB: Obtiene o crea Conversation + inserta Message(usuario)
    Bot->>Guard: check_message_safety(message_text)
    alt Contenido bloqueado (suicidio / peligro / pornografía)
        Guard-->>Bot: { category, response segura }
        Bot->>DB: Inserta Message(bot, confidence=0.0)
        Bot-->>API: 200 OK (response_source="safety_guard")
        API-->>UI: Muestra respuesta segura / líneas de ayuda
    else Mensaje seguro
        Guard-->>Bot: None
        Bot->>DB: Carga preguntas activas + alternativas + respuestas
        Bot->>Bot: evaluate_query() [TF-IDF word + char_wb + keywords]
        Bot->>Gem: generate_gemini_response(msg, history, top5_kb, fecha_local)
        alt Gemini configurado y responde OK
            Gem-->>Bot: Respuesta natural en español
            Bot->>DB: Inserta Message(bot, matched_question_id, score)
            Bot-->>API: 200 OK (response_source="gemini")
        else Gemini no configurado o error de red
            Gem-->>Bot: None
            Bot->>DB: Inserta Message(bot, respuesta local o fallback)
            Bot-->>API: 200 OK (response_source="local")
        end
        API-->>UI: Renderiza burbujas con hora local + sugerencias
    end
```

#### Secuencia 3 — Creación de Pregunta Frecuente, Alternativa y Respuesta Principal

```mermaid
sequenceDiagram
    actor A as Administrador
    participant UI as knowledge.html / knowledge.js
    participant API as Routes (/api/questions, /api/answers)
    participant Svc as question_service / answer_service
    participant DB as SQLite

    A->>UI: Crea pregunta con categoría y palabras clave
    UI->>API: POST /api/questions (Bearer JWT Admin)
    API->>Svc: create_question(data, admin_id)
    Svc->>DB: Verifica Category activa + INSERT questions
    DB-->>UI: 201 Created (question)
    A->>UI: Agrega formulación alternativa
    UI->>API: POST /api/questions/<id>/alternatives
    API->>DB: Valida no duplicado + INSERT alternative_questions
    A->>UI: Registra respuesta con is_primary=true
    UI->>API: POST /api/questions/<id>/answers
    API->>Svc: create_answer()
    Svc->>DB: UPDATE answers SET is_primary=0 WHERE question_id=?
    Svc->>DB: INSERT answers (is_primary=1)
    DB-->>UI: 201 Created (respuesta principal única activa)
```

#### Secuencia 4 — Consulta de Métricas del Dashboard Administrativo

```mermaid
sequenceDiagram
    actor A as Administrador
    participant UI as dashboard.html / dashboard.js
    participant API as GET /api/dashboard/stats
    participant Svc as dashboard_service.py
    participant DB as SQLite

    A->>UI: Abre Dashboard o pulsa Actualizar datos
    UI->>API: GET /api/dashboard/stats + Bearer JWT Admin
    API->>API: Verifica @roles_required("administrador")
    API->>Svc: get_dashboard_stats()
    Svc->>DB: Consultas agregadas (users, categories, questions, conversations, messages)
    DB-->>Svc: Conteos, tasa de acierto, confianza promedio, Top 5 y distribución
    Svc-->>API: Diccionario consolidado
    API-->>UI: 200 OK JSON
    UI-->>A: Actualiza tarjetas KPI, barras de progreso y tabla Top 5
```

---

### 6.5 Diagramas de Actividad UML

#### Actividad 1 — Flujo de decisión del Motor Híbrido y Filtros de Seguridad

```mermaid
flowchart TD
    Start(["Inicio: Mensaje recibido en /api/chatbot/ask"]) --> Auth{"¿JWT válido y usuario activo?"}
    Auth -- "No" --> Err401["Retornar 401 / 403"]
    Auth -- "Sí" --> Conv{"¿conversation_id provisto?"}
    Conv -- "No" --> NewConv["Crear nueva Conversation (abierta)"]
    Conv -- "Sí" --> CheckConv{"¿Propietario o Admin y estado abierta?"}
    CheckConv -- "No" --> Err400["Retornar 403 o 400"]
    CheckConv -- "Sí" --> SaveUser
    NewConv --> SaveUser["Persistir Message(usuario) en SQLite"]
    SaveUser --> Safety{"¿safety_service detecta suicidio, peligro o pornografía?"}
    Safety -- "Sí" --> SafeResp["Generar respuesta segura (safety_guard)\nSin llamar a Gemini"]
    Safety -- "No" --> EvalLocal["Ejecutar evaluate_query():\nNFKD + stopwords + TF-IDF (word + char_wb) + keywords"]
    EvalLocal --> GemCheck{"¿GEMINI_ENABLED y GEMINI_API_KEY válidos?"}
    GemCheck -- "Sí" --> CallGem["Consultar Gemini (gemini-3.5-flash-lite)\ncon fecha actual, historial y Top 5 KB\n+ safety_settings BLOCK_LOW_AND_ABOVE"]
    CallGem --> GemOK{"¿Respuesta válida de Gemini?"}
    GemOK -- "Sí" --> UseGem["Usar respuesta Gemini\n(response_source = 'gemini')"]
    GemOK -- "No" --> LocalBranch
    GemCheck -- "No" --> LocalBranch{"¿Mejor score >= 0.25?"}
    LocalBranch -- "Sí" --> UseLocal["Usar respuesta principal activa de SQLite\n(response_source = 'local')"]
    LocalBranch -- "No" --> UseFallback["Usar FALLBACK_MESSAGE + hasta 3 sugerencias\n(response_source = 'local')"]
    SafeResp --> SaveBot
    UseGem --> SaveBot
    UseLocal --> SaveBot
    UseFallback --> SaveBot["Persistir Message(bot) con matched_question_id y score"]
    SaveBot --> End(["Retornar 200 OK JSON al frontend"])
```

---

### 6.6 Diagramas de Estados UML

#### Estado 1 — Ciclo de vida de una Conversación (`conversations.status`)

```mermaid
stateDiagram-v2
    [*] --> SinIniciar : Usuario abre /pages/chat.html\no pulsa "+ Nueva conversación"
    SinIniciar --> Abierta : Envía primer mensaje\n(POST /api/chatbot/ask)\no POST /api/conversations
    Abierta --> Abierta : Intercambia mensajes\n(usuario + bot persistidos)
    Abierta --> Cerrada : Usuario o Admin pulsa\n"Cerrar conversación"\n(PATCH /close -> ended_at)
    Cerrada --> [*] : Solo lectura (rechaza nuevos mensajes con 400)
```

#### Estado 2 — Ciclo de vida de una Pregunta Frecuente (`questions.is_active`)

```mermaid
stateDiagram-v2
    [*] --> Activa : Admin crea pregunta en categoría activa\n(POST /api/questions)
    Activa --> Activa : Admin edita título, keywords,\nalternativas o respuestas
    Activa --> Inactiva : Admin desactiva lógicamente\n(DELETE /api/questions/id)
    Inactiva --> Activa : Admin reactiva\n(PUT is_active=true)
    Inactiva --> Inactiva : Excluida del motor TF-IDF,\nconserva historial en messages
```

---

### 6.7 Diagramas de Componentes y Despliegue

```mermaid
flowchart LR
    subgraph ClientNode["Nodo Cliente (Navegador Web)"]
        SPA["HTML5 + Bootstrap 5\nstyles.css (Tema Claro/Oscuro)"]
        Ctrl["JS Controllers\napi.js · navbar.js · app.js\nauth.js · chat.js · dashboard.js\nknowledge.js · categories.js · users.js"]
        Logo["assets/img/logo.svg"]
    end

    subgraph AppServer["Nodo Servidor (Windows Waitress / Linux Gunicorn)"]
        WSGI["backend/wsgi.py\nPuerto 5000 (configurable)"]
        FlaskApp["Flask Application Factory\nbackend/app/__init__.py"]
        Blueprints["9 Blueprints REST (/api/*)\n+ Servidor de Frontend Estático"]
        Services["10 Servicios de Dominio\n(incl. TF-IDF, Gemini, Safety)"]
        SQLAlchemy["ORM Flask-SQLAlchemy"]
    end

    subgraph Storage["Almacenamiento Local"]
        SQLite[("helpdesk_ai.db\nSQLite 3 (7 tablas)")]
        EnvFile[(".env\n(ignorado en Git)")]
    end

    subgraph External["Servicio Externo Opcional"]
        GoogleAI["Google AI / Gemini API\ngemini-3.5-flash-lite"]
    end

    SPA --> Ctrl
    Ctrl <-->|"HTTPS / HTTP JSON + JWT"| WSGI
    WSGI --> FlaskApp
    FlaskApp --> Blueprints
    Blueprints --> Services
    Services --> SQLAlchemy
    SQLAlchemy <--> SQLite
    FlaskApp -.-> EnvFile
    Services -.->|"HTTPS TLS (Opcional)"| GoogleAI
```


---

## 7. Mockups y Especificación de Interfaces de Usuario

### 7.1 Sistema de diseño (Logo, Tema Claro y Tema Oscuro Difuminado)

La identidad visual de **HelpDesk AI** fue diseñada en `frontend/assets/css/styles.css` y `frontend/assets/img/logo.svg` bajo principios de claridad, alto contraste y accesibilidad:

| Elemento de diseño | Modo Claro (`[data-theme="light"]`) | Modo Oscuro (`[data-theme="dark"]`) |
| :--- | :--- | :--- |
| **Fondo general** | Blanco puro (`#ffffff`) con difuminado luminoso radial en azul, cian y violeta suave. | Negro profundo (`#050811` → `#0b1122`) con difuminado radial en azul, cian y violeta oscuro. |
| **Superficies y tarjetas** | Blanco translúcido (`rgba(255,255,255,0.88)`) con `backdrop-filter: blur(8px)`. | Slate translúcido (`rgba(15,23,42,0.84)`) con `backdrop-filter: blur(10px)`. |
| **Tipografía principal** | `Plus Jakarta Sans` (`#0f172a`) y `JetBrains Mono` para métricas/badges. | `Plus Jakarta Sans` (`#f1f5f9`) y `JetBrains Mono` para métricas/badges. |
| **Logo vectorial (`logo.svg`)** | Escudo redondeado con degradado cian–azul–violeta, diadema de soporte, burbuja de chat y chispa IA. | Idéntico, resaltado con sombra luminosa cian (`drop-shadow`). |
| **Navegación** | Barra superior limpia (`☰` + logo + marca a la izquierda) + Menú lateral deslizable blanco. | Barra superior esmerilada oscura + Menú lateral deslizable oscuro. |

---

### 7.2 Mockup M1 — Pantalla de Bienvenida (Splash) y Portada (`index.html`)

#### M1.A — Pantalla de Bienvenida Inicial (`#hdWelcomeSplash`, 2.2 segundos o clic para omitir)

```text
+------------------------------------------------------------------------------+
|                                                                              |
|                                                                              |
|                                 +----------+                                 |
|                                 | [LOGO AI]|                                 |
|                                 |  (SVG)   |                                 |
|                                 +----------+                                 |
|                                                                              |
|                        ¡Bienvenido a HelpDesk AI!                            |
|                 Tu asistente inteligente de atención al usuario              |
|                                                                              |
|                           [===========>      ]                               |
|                                                                              |
|                       (Desaparece en 2.2s o al hacer clic)                   |
+------------------------------------------------------------------------------+
```

#### M1.B — Portada Institucional (`index.html`)

```text
+------------------------------------------------------------------------------+
| [☰] [Logo] HelpDesk AI                  [● Sesión activa: pepo · usuario]    |
|                                         [💬 Ir al Chatbot] *(o Acceder)*     |
+------------------------------------------------------------------------------+
|                                                                              |
|                        ¿Cómo funciona HelpDesk AI?                           |
|   Desde la administración de preguntas frecuentes hasta el análisis real     |
|                                                                              |
|  +----------------------+  +----------------------+  +--------------------+  |
|  | 01                   |  | 02                   |  | 03                 |  |
|  | Organiza la Base de  |  | Asistencia           |  | Trazabilidad y     |  |
|  | Conocimiento         |  | Inteligente con IA   |  | Analítica Real     |  |
|  | Categorías, FAQs,    |  | Gemini + respaldo    |  | Conversaciones,    |  |
|  | palabras clave...    |  | local TF-IDF         |  | tasa de acierto... |  |
|  +----------------------+  +----------------------+  +--------------------+  |
|                                                                              |
|                          Beneficios de HelpDesk AI                           |
|  +----------------------+  +----------------------+  +--------------------+  |
|  | ⚡ Atención 24/7     |  | 🤖 IA híbrida local  |  | 🛡️ Seguridad IA    |  |
|  +----------------------+  +----------------------+  +--------------------+  |
|  | 🗂️ Historial SQLite  |  | 📊 Analítica real    |  | 🎨 Temas y Config. |  |
|  +----------------------+  +----------------------+  +--------------------+  |
|                                                                              |
|  +---------------------------------+  ¿Qué hacer si olvidé mi contraseña?    |
|  | API FLASK + SQLITE              |  +-----------------------------------+  |
|  | Comprueba la conectividad...    |  | •••  Simulación · HelpDesk AI [IA]|  |
|  | [Verificar conexión servidor]   |  |  [No recuerdo mi clave, ¿qué hago]|  |
|  | [Alerta verde: 200 OK]          |  |  [Puedes restablecer tu acceso...]|  |
|  +---------------------------------+  |  Confianza: 96% · POST /ask 200 OK|  |
|                                       +-----------------------------------+  |
+------------------------------------------------------------------------------+
| HelpDesk AI              Python · Flask · SQLite · Scikit-learn · Bootstrap 5|
+------------------------------------------------------------------------------+
```

---

### 7.3 Mockup M2 — Acceso: Inicio de Sesión y Registro (`pages/auth.html`)

```text
+------------------------------------------------------------------------------+
| [Logo] HelpDesk AI                                        [Volver al inicio] |
+------------------------------------------------------------------------------+
|                                                                              |
|    +---------------------------+----------------------------------------+    |
|    | PANEL DE MARCA            |  [ Iniciar sesión ]  [ Registrarse ]   |    |
|    |                           |                                        |    |
|    | [● Autenticación JWT]     |  Correo electrónico                    |    |
|    |                           |  +----------------------------------+  |    |
|    | Tu centro de atención     |  | usuario@correo.com               |  |    |
|    | inteligente               |  +----------------------------------+  |    |
|    |                           |                                        |    |
|    | ✓ Hashing seguro          |  Contraseña                            |    |
|    | ✓ Búsqueda TF-IDF + IA    |  +----------------------------------+  |    |
|    | ✓ Persistencia SQLite     |  | ••••••••••••                     |  |    |
|    | ✓ Control por roles       |  +----------------------------------+  |    |
|    |                           |                                        |    |
|    |                           |  [        Ingresar al sistema       ]  |    |
|    +---------------------------+----------------------------------------+    |
|                                                                              |
+------------------------------------------------------------------------------+
```

---

### 7.4 Mockup M3 — Chatbot, Menú Lateral con Historial y Respaldo Local (`pages/chat.html`)

```text
+------------------------------------------------------------------------------+
| [☰] [Logo] HelpDesk AI                                   [← Volver a inicio] |
+------------------------------------------------------------------------------+
|                                                                              |
|  +---------------------------------------------+  +-----------------------+  |
|  | HelpDesk AI           [Cerrar conversación] |  | Búsqueda Inteligente  |  |
|  | [Abierta]                                   |  | (Respaldo Local)      |  |
|  +---------------------------------------------+  +-----------------------+  |
|  |                                             |  | [Ej. clave...][Buscar]|  |
|  |  +-----------------------------------+      |  |                       |  |
|  |  | Soy el asistente de HelpDesk AI.  |      |  | +-------------------+ |  |
|  |  | Escribe tu consulta y te ayudaré. |      |  | | ¿Cómo restablecer | |  |
|  |  +-----------------------------------+      |  | | mi clave?   [94%] | |  |
|  |                                             |  | | [Consultar chat]  | |  |
|  |                 +------------------------+  |  | +-------------------+ |  |
|  |                 | ¿Qué día es hoy?       |  |  |                       |  |
|  |                 | Tú · 07/12/2026 09:15  |  |  +-----------------------+  |
|  |                 +------------------------+  |                             |
|  |  +-----------------------------------+      |                             |
|  |  | Hoy es lunes 7 de diciembre...    |      |                             |
|  |  | HelpDesk AI · 07/12/2026 09:15    |      |                             |
|  |  +-----------------------------------+      |                             |
|  +---------------------------------------------+                             |
|  | [ Escribe tu pregunta aquí...      ] [Enviar]                             |
|  +---------------------------------------------+                             |
+------------------------------------------------------------------------------+

Menú Lateral Deslizable (al pulsar [☰]):
+-----------------------------------+
| [Logo] HelpDesk AI            [✕] |
+-----------------------------------+
| (P) pepo                          |
|     usuario                       |
+-----------------------------------+
| 🏠 Inicio                         |
| (Si es admin: Dashboard, Conoc.,  |
|  Categorías, Usuarios)            |
+-----------------------------------+
| [     + Nueva conversación      ] |
|                                   |
| HISTORIAL DE CONVERSACIONES       |
| [ Todas                       ▾ ] |
| +-------------------------------+ |
| | ¿Qué día es hoy?    [Abierta] | |
| | 2 mensajes                    | |
| +-------------------------------+ |
| | Restablecer clave   [Cerrada] | |
| | 4 mensajes                    | |
| +-------------------------------+ |
+-----------------------------------+
| [       ⚙ Configuración         ] |
| [        Cerrar sesión          ] |
+-----------------------------------+
```

*Nota:* Al pulsar **`← Volver a inicio`**, se despliega una **pantalla de carga** centrada (logo + spinner + *"Volviendo al inicio..."*) antes de redirigir a `/`.

---

### 7.5 Mockup M4 — Modal de Configuración y Accesibilidad (`⚙ Configuración`)

```text
+----------------------------------------------------------+
| ⚙ Configuración                                      [✕] |
| Administra la apariencia, accesibilidad y preferencias   |
+----------------------------------------------------------+
| APARIENCIA                                               |
| [ ☀ Fondo blanco (Activo) ]  [ 🌙 Fondo negro ]          |
+----------------------------------------------------------+
| TAMAÑO DE TEXTO                                          |
| [ Normal (Activo) ]   [ Grande ]   [ Muy grande ]        |
+----------------------------------------------------------+
| INTERFAZ Y CHAT                                          |
| Mostrar pantalla de bienvenida al abrir Inicio     (●)   |
| Mostrar fecha y hora en los mensajes del chat      (●)   |
| Reducir animaciones de la interfaz                 (○)   |
+----------------------------------------------------------+
| CUENTA Y SEGURIDAD DEL ASISTENTE                         |
| Usuario:            pepo (pepo@correo.com)               |
| Rol:                usuario                              |
| Motor de IA:        Google Gemini + Respaldo local TF-IDF|
| Protección activa:  Autolesión, peligro y pornografía    |
+----------------------------------------------------------+
| [ Restablecer ajustes ]                        [ Listo ] |
+----------------------------------------------------------+
```

---

### 7.6 Mockup M5 — Dashboard Estadístico Administrativo (`pages/dashboard.html`)

```text
+------------------------------------------------------------------------------+
| [☰] [Logo] HelpDesk AI                                                       |
+------------------------------------------------------------------------------+
| Panel Estadístico Administrativo                       [ Actualizar datos ]  |
|                                                                              |
| +---------------+ +---------------+ +---------------+ +-------------------+  |
| | USUARIOS      | | BASE CONOC.   | | CONVERSACIONES| | TASA DE ACIERTO   |  |
| | 12 (11 act.)  | | 18 FAQs       | | 34 (28 ab.)   | | 89.5% (Conf. 84%) |  |
| +---------------+ +---------------+ +---------------+ +-------------------+  |
|                                                                              |
| +------------------------------------+ +----------------------------------+  |
| | Top 5 Preguntas Más Consultadas    | | Preguntas por Categoría          |  |
| | 1. Restablecer contraseña   (14)   | | Accesos y Cuentas  [███████ ] 6  |  |
| | 2. Descargar factura PDF    (11)   | | Facturación        [█████   ] 4  |  |
| | 3. Navegadores recomendados ( 9)   | | Soporte Técnico    [██████  ] 5  |  |
| | 4. Horarios de atención     ( 6)   | | Seguridad          [███     ] 3  |  |
| +------------------------------------+ +----------------------------------+  |
+------------------------------------------------------------------------------+
```

---

### 7.7 Mockup M6 — Gestión de Base de Conocimiento (`pages/knowledge.html`)

```text
+------------------------------------------------------------------------------+
| [☰] [Logo] HelpDesk AI                                                       |
+------------------------------------------------------------------------------+
| Base de Conocimiento                             [ + Nueva Pregunta FAQ ]    |
| Filtros: [ Categoría ▾ ] [ Estado ▾ ] [ Buscar palabra clave... ] [Filtrar] |
|                                                                              |
| +--------------------------------------------------------------------------+ |
| | ID | Categoría | Pregunta | Keywords | Alternativas | Respuestas | Acc. | |
| +----+-----------+----------+----------+--------------+------------+------+ |
| | 1  | Accesos   | ¿Cómo... | clave... | 3 variantes  | 2 (1 pri.) |[Ver] | |
| +--------------------------------------------------------------------------+ |
|                                                                              |
| Modal de Detalle de Pregunta:                                                |
|  - Sección 1: Preguntas Alternativas (Agregar / Editar / Eliminar)           |
|  - Sección 2: Respuestas (Agregar / Marcar Principal / Editar / Desactivar)  |
+------------------------------------------------------------------------------+
```

---

### 7.8 Mockup M7 — Gestión de Categorías y Usuarios (`pages/categories.html` y `pages/users.html`)

```text
+------------------------------------------------------------------------------+
| [☰] [Logo] HelpDesk AI                                                       |
+------------------------------------------------------------------------------+
| Gestión de Categorías / Usuarios                      [ + Nuevo Registro ]   |
| Filtros: [ Rol / Estado ▾ ]  [ Buscar por nombre o correo... ]   [ Filtrar ] |
|                                                                              |
| +--------------------------------------------------------------------------+ |
| | ID | Nombre / Correo          | Rol / Descripción | Estado   | Acciones | |
| +----+--------------------------+-------------------+----------+----------+ |
| | 1  | Admin Principal          | administrador     | [Activo] | [Editar] | |
| | 2  | pepo · pepo@correo.com   | usuario           | [Activo] | [Desact.]| |
| +--------------------------------------------------------------------------+ |
+------------------------------------------------------------------------------+
```

---

## 8. Especificación Completa de la API REST

Todas las rutas comparten el prefijo `/api`, intercambio `application/json`, autenticación `Authorization: Bearer <token>` en rutas protegidas y formato de respuesta uniforme:

```json
{
  "success": true,
  "message": "Mensaje descriptivo en español.",
  "data": {}
}
```

### Catálogo Completo de los 34 Endpoints

| # | Módulo | Método | Ruta | Permiso | Códigos HTTP |
| :-: | :--- | :---: | :--- | :--- | :--- |
| 1 | Salud | `GET` | `/api/health` | Público | `200`, `405` |
| 2 | Auth | `POST` | `/api/auth/register` | Público | `201`, `400`, `409` |
| 3 | Auth | `POST` | `/api/auth/login` | Público | `200`, `400`, `401`, `403` |
| 4 | Auth | `GET` | `/api/auth/me` | Autenticado | `200`, `401`, `403` |
| 5 | Usuarios | `GET` | `/api/users` | Administrador | `200`, `401`, `403` |
| 6 | Usuarios | `POST` | `/api/users` | Administrador | `201`, `400`, `401`, `403`, `409` |
| 7 | Usuarios | `GET` | `/api/users/<id>` | Administrador | `200`, `401`, `403`, `404` |
| 8 | Usuarios | `PUT` | `/api/users/<id>` | Administrador | `200`, `400`, `401`, `403`, `404`, `409` |
| 9 | Usuarios | `DELETE` | `/api/users/<id>` | Administrador | `200`, `400`, `401`, `403`, `404` |
| 10 | Categorías | `GET` | `/api/categories` | Autenticado | `200`, `401` |
| 11 | Categorías | `GET` | `/api/categories/<id>` | Autenticado | `200`, `401`, `404` |
| 12 | Categorías | `POST` | `/api/categories` | Administrador | `201`, `400`, `401`, `403`, `409` |
| 13 | Categorías | `PUT` | `/api/categories/<id>` | Administrador | `200`, `400`, `401`, `403`, `404`, `409` |
| 14 | Categorías | `DELETE` | `/api/categories/<id>` | Administrador | `200`, `401`, `403`, `404` |
| 15 | Preguntas | `GET` | `/api/questions` | Autenticado | `200`, `401` |
| 16 | Preguntas | `GET` | `/api/questions/<id>` | Autenticado | `200`, `401`, `404` |
| 17 | Preguntas | `POST` | `/api/questions` | Administrador | `201`, `400`, `401`, `403`, `404` |
| 18 | Preguntas | `PUT` | `/api/questions/<id>` | Administrador | `200`, `400`, `401`, `403`, `404` |
| 19 | Preguntas | `DELETE` | `/api/questions/<id>` | Administrador | `200`, `401`, `403`, `404` |
| 20 | Alternativas | `GET` | `/api/questions/<id>/alternatives` | Autenticado | `200`, `401`, `404` |
| 21 | Alternativas | `POST` | `/api/questions/<id>/alternatives` | Administrador | `201`, `400`, `401`, `403`, `404`, `409` |
| 22 | Alternativas | `PUT` | `/api/alternatives/<id>` | Administrador | `200`, `400`, `401`, `403`, `404`, `409` |
| 23 | Alternativas | `DELETE` | `/api/alternatives/<id>` | Administrador | `200`, `401`, `403`, `404` |
| 24 | Respuestas | `GET` | `/api/answers` | Autenticado | `200`, `401` |
| 25 | Respuestas | `GET` | `/api/questions/<id>/answers` | Autenticado | `200`, `401`, `404` |
| 26 | Respuestas | `POST` | `/api/answers` | Administrador | `201`, `400`, `401`, `403`, `404` |
| 27 | Respuestas | `POST` | `/api/questions/<id>/answers` | Administrador | `201`, `400`, `401`, `403`, `404` |
| 28 | Respuestas | `GET` | `/api/answers/<id>` | Autenticado | `200`, `401`, `404` |
| 29 | Respuestas | `PUT` | `/api/answers/<id>` | Administrador | `200`, `400`, `401`, `403`, `404` |
| 30 | Respuestas | `DELETE` | `/api/answers/<id>` | Administrador | `200`, `401`, `403`, `404` |
| 31 | Chatbot | `POST` | `/api/chatbot/ask` | Autenticado | `200`, `400`, `401`, `403`, `404` |
| 32 | Chatbot | `GET` | `/api/chatbot/search` | Autenticado | `200`, `400`, `401` |
| 33 | Conversaciones | `GET` / `POST` / `GET <id>` / `GET <id>/messages` / `PATCH <id>/close` | `/api/conversations*` | Propietario / Admin | `200`, `201`, `400`, `401`, `403`, `404` |
| 34 | Dashboard | `GET` | `/api/dashboard/stats` | Administrador | `200`, `401`, `403` |

---

## 9. Matriz de Trazabilidad Completa

| Requisito | Historias de Usuario | Casos de Uso | Módulo / Endpoints | Archivo de Pruebas (`pytest`) |
| :--- | :--- | :--- | :--- | :--- |
| **RF-01** | `HU-03`, `HU-04` | `CU-01` | `/api/auth/register`, `/login`, `/me` | `tests/test_auth.py` |
| **RF-02** | `HU-02`, `HU-03` | `CU-01` | `models/user.py`, `auth_service.py` | `tests/test_auth.py` |
| **RF-03** | `HU-04`, `HU-05`, `HU-06` | `CU-01`, `CU-09` | `utils/auth.py`, `navbar.js` | `tests/test_auth.py`, `test_users.py`, `test_dashboard.py` |
| **RF-04** | `HU-05` | `CU-09` | `/api/users*`, `pages/users.html` | `tests/test_users.py` |
| **RF-05** | `HU-07` | `CU-08` | `/api/categories*`, `pages/categories.html` | `tests/test_categories.py` |
| **RF-06** | `HU-08` | `CU-08` | `/api/questions*`, `pages/knowledge.html` | `tests/test_knowledge_base.py`, `test_functional_usability.py` |
| **RF-07** | `HU-09` | `CU-08` | `/api/questions/<id>/alternatives` | `tests/test_knowledge_base.py`, `test_chatbot.py` |
| **RF-08** | `HU-10` | `CU-08` | `/api/answers*`, `answer_service.py` | `tests/test_knowledge_base.py` |
| **RF-09** | `HU-11`, `HU-15` | `CU-03`, `CU-05` | `chatbot_service.py` (TF-IDF + `char_wb`) | `tests/test_chatbot.py`, `test_functional_usability.py` |
| **RF-10** | `HU-12` | `CU-03` | `chatbot_service.py` (`FALLBACK_MESSAGE`) | `tests/test_chatbot.py` |
| **RF-11** | `HU-16`, `HU-17` | `CU-06` | `/api/conversations*`, `conversation_service.py` | `tests/test_chatbot.py`, `test_integration.py` |
| **RF-12** | `HU-13`, `HU-16` | `CU-03`, `CU-06` | `models/message.py`, `models/conversation.py`, `chat.js` | `tests/test_chatbot.py`, `test_integration.py` |
| **RF-13** | `HU-18` | `CU-10` | `/api/dashboard/stats`, `pages/dashboard.html` | `tests/test_dashboard.py`, `test_integration.py` |
| **RF-14** | `HU-01`, `HU-22` | `CU-02` | `utils/validators.py`, `utils/errors.py`, `/api/health` | `tests/test_health.py`, `test_functional_usability.py` |
| **RF-15** | `HU-13` | `CU-03` | `gemini_service.py`, `chatbot_service.py` | `tests/test_chatbot.py` |
| **RF-16** | `HU-14` | `CU-04` | `safety_service.py`, `gemini_service.py` | `tests/test_chatbot.py` |
| **RF-17** | `HU-15` | `CU-05` | `/api/chatbot/search`, `pages/chat.html` | `tests/test_chatbot.py` |
| **RF-18** | `HU-19`, `HU-20`, `HU-21` | `CU-07` | `navbar.js`, `api.js`, `styles.css`, `index.html`, `logo.svg` | `tests/test_integration.py`, `test_functional_usability.py` |

---

## 10. Plan de Verificación, Pruebas Automatizadas y Calidad

La verificación continua del proyecto se ejecuta mediante **`pytest -v`** sobre una base de datos SQLite en memoria aislada por cada caso (`TestingConfig` con `GEMINI_ENABLED = False`).

### Resumen de la Suite Automatizada (**38 / 38 pruebas aprobadas**)

| Archivo de pruebas | Casos | Cobertura verificada | Estado |
| :--- | :---: | :--- | :---: |
| `tests/test_health.py` | 4 | Configuración `testing`, `GET /api/health`, JSON `404` y carga de `/`. | ✅ Pasado |
| `tests/test_auth.py` | 6 | Registro con hash seguro, bloqueo auto-rol `administrador`, duplicados `409`, validaciones, login, usuario inactivo `403`, `/api/auth/me`. | ✅ Pasado |
| `tests/test_users.py` | 5 | Protección `401`/`403`, filtros, CRUD completo, bloqueo auto-desactivación/auto-degradación, vistas `auth.html` y `users.html`. | ✅ Pasado |
| `tests/test_categories.py` | 4 | Lectura autenticada, mutaciones solo `administrador`, unicidad `409`, filtros y carga de `categories.html`. | ✅ Pasado |
| `tests/test_knowledge_base.py` | 5 | Autorización, CRUD de preguntas, alternativas y respuestas, unicidad de `is_primary` y vista `knowledge.html`. | ✅ Pasado |
| `tests/test_chatbot.py` | 6 | Autenticación, motor TF-IDF + keywords + fallback, búsqueda `/search`, ciclo de vida y aislamiento `403`, respuesta con Gemini (`response_source="gemini"`) y bloqueo de seguridad (`safety_guard`) para autolesión, peligro y pornografía. | ✅ Pasado |
| `tests/test_dashboard.py` | 2 | Acceso exclusivo `administrador` y métricas reales consolidadas desde SQLite. | ✅ Pasado |
| `tests/test_integration.py` | 2 | Carga HTTP `200` de las 7 vistas HTML + recursos estáticos y flujo completo E2E desde base de conocimiento hasta dashboard. | ✅ Pasado |
| `tests/test_functional_usability.py` | 4 | Idempotencia de `seed_demo.py`, regresión edición en categoría inactiva, auditoría HTML (`lang="es"`, `viewport`, cero `href="#"`, recursos válidos) y perfil `production` / `405`. | ✅ Pasado |
| **Total** | **38** | **Cobertura integral backend + frontend + seguridad + usabilidad** | **100% Verde** |

---

## 11. Análisis de Riesgos y Plan de Mitigación

| ID | Riesgo identificado | Probabilidad | Impacto | Estrategia de mitigación implementada |
| :--- | :--- | :---: | :---: | :--- |
| **RS-01** | Indisponibilidad o cuota agotada de la API externa de Gemini. | Media | Alto | Conmutación automática e inmediata al motor local TF-IDF (`response_source = "local"`) sin interrumpir el servicio. |
| **RS-02** | Intentos de abuso o prompts peligrosos (autolesión, violencia, pornografía). | Media | Crítico | Defensa en 3 capas: filtro determinista previo `safety_service.py`, `safety_settings` (`BLOCK_LOW_AND_ABOVE`) en Gemini y reglas estrictas en `SYSTEM_INSTRUCTION`. |
| **RS-03** | Exposición accidental de `GEMINI_API_KEY` o claves JWT en GitHub. | Baja | Crítico | Exclusión obligatoria de `.env` en `.gitignore` y plantilla segura en `.env.example`. |
| **RS-04** | Escalada de privilegios en registro público o acceso a chats ajenos. | Baja | Alto | Rol forzado a `usuario` en `register`, decoradores `@roles_required` y verificación de propietario en `conversation_service.py` (`403`). |
| **RS-05** | Inyección XSS mediante contenido de preguntas o mensajes. | Baja | Alto | Renderizado DOM seguro en todo el frontend usando exclusivamente `textContent` (cero `innerHTML` dinámico). |
| **RS-06** | Desfase de zona horaria en marcas de tiempo de SQLite. | Media | Medio | Serialización explícita UTC (`+00:00`) en backend y conversión automática a zona horaria local en `chat.js`. |

---

## 12. Plan de Despliegue, Operación y Mantenimiento

### 12.1 Procedimiento de despliegue local / producción (Windows y Linux)

1. **Preparar entorno virtual e instalar dependencias:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
2. **Configurar variables de entorno:** copiar `.env.example` a `.env` y definir `SECRET_KEY`, `JWT_SECRET_KEY` y (opcionalmente) `GEMINI_API_KEY` + `GEMINI_MODEL=gemini-3.5-flash-lite`.
3. **Inicializar administrador y datos demo:**
   ```powershell
   .\.venv\Scripts\python.exe backend/create_admin.py
   .\.venv\Scripts\python.exe backend/seed_demo.py
   ```
4. **Ejecutar servidor WSGI de producción:**
   - Windows (Waitress): `.\.venv\Scripts\python.exe backend/wsgi.py`
   - Linux / PaaS (`Procfile`): `gunicorn --chdir backend wsgi:app --bind 0.0.0.0:$PORT --workers 2`

### 12.2 Criterios de aceptación final del SRS

El sistema **HelpDesk AI** cumple integralmente con los requisitos funcionales (`RF-01`–`RF-18`), requisitos no funcionales (`RNF-01`–`RNF-12`), historias de usuario (`HU-01`–`HU-22`), modelos UML, diseño de datos de 7 tablas, seguridad multicapa y verificación automatizada (`38/38` pruebas en verde), encontrándose en estado **Aprobado para Sustentación y Producción**.
