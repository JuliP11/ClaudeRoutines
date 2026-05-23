# email-mcp-server

Servidor MCP HTTP que expone una tool `send_email` real (no draft) para que rutinas de claude.ai puedan enviar correos directamente vía SMTP de Gmail.

## 1. Setup local

```bash
cd /Users/julianpili/Documents/email-mcp-server
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env con GMAIL_USER y GMAIL_APP_PASSWORD reales
```

### Gmail App Password

1. Activar 2FA en https://myaccount.google.com/security
2. Generar App Password en https://myaccount.google.com/apppasswords (elegí "Mail" / "Other")
3. Pegar el password de 16 caracteres en `.env` como `GMAIL_APP_PASSWORD`

### Probar local

```bash
python server.py
# Servidor escucha en http://localhost:8000/mcp
```

En otra terminal, con el MCP Inspector:
```bash
npx @modelcontextprotocol/inspector http://localhost:8000/mcp
```

Llamar `send_email` con `to=tu_email@gmail.com`, `subject="test"`, `html_body="<h1>Hola</h1>"`. Debe llegar a tu bandeja.

## 2. Despliegue en Render (gratis)

1. Crear repo en GitHub con este código (sin `.env`).
2. En https://render.com → New → Web Service → conectar el repo.
3. Configuración:
   - **Runtime**: Python 3
   - **Build command**: `pip install -r requirements.txt`
   - **Start command**: `python server.py`
   - **Environment variables**: añadir `GMAIL_USER`, `GMAIL_APP_PASSWORD`, `FROM_NAME` (Render setea `PORT` solo).
4. Deploy. Anotá la URL: `https://email-mcp-server.onrender.com/mcp`.

> **Cold start**: free tier duerme tras 15 min. La rutina del domingo aguanta los ~30s de wake-up, pero si querés evitar latencia, agregá un cron externo (cron-job.org) que pingee `/mcp` cada 10 min, o pasá a paid tier.

## 3. Conectar en claude.ai

1. claude.ai → Settings → **Connectors** → **Add custom connector**.
2. URL: `https://email-mcp-server.onrender.com/mcp`
3. Transport: HTTP (Streamable).
4. Guardar. Verificá que aparece la tool `send_email`.

## 4. Modificar la rutina de noticias tech

En claude.ai → Rutinas → abrir la del resumen tech semanal:

- **Quitar**: cualquier mención a "crear draft" o "usar Gmail connector".
- **Agregar al prompt** algo como:
  ```
  Al final, enviá el resumen usando la tool `send_email` del conector
  `email-mcp` con:
    to: julianpili05@gmail.com
    subject: Resumen tech semanal — <fecha>
    html_body: <el resumen formateado en HTML>
  ```

## 5. Activar "Always allow" (CRÍTICO)

La primera vez que dispares la rutina manualmente (botón **Run now**), claude.ai pedirá permiso para usar `send_email`. **Elegí "Always allow"**. Si elegís "Allow once", la ejecución autónoma del domingo se va a quedar trabada.

## 6. Verificación

- [ ] `python server.py` local manda email real.
- [ ] Render deploy responde en `https://.../mcp`.
- [ ] claude.ai muestra `send_email` y `ping` en el connector.
- [ ] Run manual de la rutina → llega email **enviado** (no draft).
- [ ] Permiso marcado como "Always allow".
- [ ] Domingo siguiente → email llega solo.
