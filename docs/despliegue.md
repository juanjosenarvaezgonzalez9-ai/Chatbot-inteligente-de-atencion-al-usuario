# Guía de Despliegue en Servidor — HelpDesk AI

## 1. Preparación de variables de entorno

Antes de iniciar la aplicación en un servidor, crea el archivo `.env` a partir de `.env.example` o define las variables de entorno en el panel del proveedor:

| Variable | Descripción | Valor recomendado en servidor |
| :--- | :--- | :--- |
| `FLASK_ENV` | Perfil de configuración activo | `production` |
| `FLASK_DEBUG` | Modo depuración de Flask | `0` |
| `HOST` | Dirección de escucha (usado por `wsgi.py`) | `0.0.0.0` |
| `PORT` | Puerto HTTP de escucha | `5000` (o el puerto asignado por el hosting) |
| `SECRET_KEY` | Clave secreta de Flask | Cadena aleatoria larga ($\ge 32$ caracteres) |
| `JWT_SECRET_KEY` | Clave de firma HMAC para JWT | Cadena aleatoria larga ($\ge 32$ caracteres, distinta a `SECRET_KEY`) |
| `DATABASE_URL` | Ruta de base de datos SQLite | `sqlite:///helpdesk_ai.db` |
| `CORS_ORIGINS` | Orígenes permitidos para `/api/*` | Dominio del frontend o `*` si sirve desde el mismo origen |

> [!WARNING]
> Nunca uses las claves de ejemplo en producción ni subas el archivo `.env` al repositorio Git.

---

## 2. Ejecución en servidor Windows / multiplataforma (Waitress)

**HelpDesk AI** incluye el punto de entrada WSGI [backend/wsgi.py](../backend/wsgi.py) respaldado por **Waitress**, ideal para entornos Windows o servidores locales de demostración sin usar el servidor de desarrollo de Flask:

```powershell
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Crear administrador inicial (primera vez)
python backend/create_admin.py

# 3. Cargar base de conocimiento de demostración (opcional)
python backend/seed_demo.py

# 4. Iniciar servidor de producción WSGI
python backend/wsgi.py
```

---

## 3. Despliegue en servidor Linux / PaaS (Gunicorn)

Para plataformas Linux (Render, Railway, VPS Ubuntu con Nginx o similares), el repositorio incluye [Procfile](../Procfile) y `gunicorn` en `requirements.txt`:

```bash
pip install -r requirements.txt
gunicorn --chdir backend wsgi:app --bind 0.0.0.0:${PORT:-5000} --workers 2
```

---

## 4. Verificación posterior al despliegue y respaldo de SQLite

1. **Verificación de salud:**
   - Abrir `http://<servidor>:<puerto>/api/health` y confirmar respuesta JSON `200` con `"status": "ok"`.
2. **Verificación visual:**
   - Abrir `http://<servidor>:<puerto>/` y probar el botón **"Verificar conexión con el servidor"**.
3. **Respaldo de base de datos:**
   - La base de datos SQLite se almacena en `backend/instance/helpdesk_ai.db`. Copia periódicamente ese archivo mientras no haya escrituras activas para respaldar usuarios, conocimiento e historial.
