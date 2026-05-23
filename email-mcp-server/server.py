import os
import smtplib
import ssl
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr

from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

GMAIL_USER = os.environ["GMAIL_USER"]
# Gmail muestra el App Password con espacios; SMTP los acepta pero algunos clientes no — normalizamos.
GMAIL_APP_PASSWORD = os.environ["GMAIL_APP_PASSWORD"].replace(" ", "")
FROM_NAME = os.getenv("FROM_NAME", "Claude Routine")
AUTH_TOKEN = os.getenv("AUTH_TOKEN")
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465"))

mcp = FastMCP(
    name="email-mcp",
    instructions=(
        "Servidor MCP para enviar emails reales vía SMTP de Gmail. "
        "Usá la tool send_email con HTML para mandar el resumen semanal."
    ),
)


@mcp.tool()
def send_email(
    to: str,
    subject: str,
    html_body: str,
    text_body: str = "",
) -> str:
    """Envía un email vía SMTP de Gmail.

    Args:
        to: Dirección destino (ej: julianpili05@gmail.com). Acepta múltiples separadas por coma.
        subject: Asunto del email.
        html_body: Contenido en HTML. Se renderiza en clientes que soporten HTML.
        text_body: Fallback en texto plano para clientes sin HTML. Si está vacío, se genera uno básico.

    Returns:
        Mensaje confirmando el envío con el destinatario.
    """
    recipients = [addr.strip() for addr in to.split(",") if addr.strip()]
    if not recipients:
        raise ValueError("Falta el destinatario (parámetro 'to').")

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = formataddr((FROM_NAME, GMAIL_USER))
    msg["To"] = ", ".join(recipients)

    if not text_body:
        text_body = "Este email contiene HTML. Abrilo con un cliente compatible."

    msg.attach(MIMEText(text_body, "plain", "utf-8"))
    msg.attach(MIMEText(html_body, "html", "utf-8"))

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=context) as server:
        server.login(GMAIL_USER, GMAIL_APP_PASSWORD)
        server.sendmail(GMAIL_USER, recipients, msg.as_string())

    return f"Email enviado a {', '.join(recipients)} (asunto: {subject!r})."


@mcp.tool()
def ping() -> str:
    """Health check del servidor MCP. Útil para verificar que el endpoint está vivo."""
    return "email-mcp OK"


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    mcp.run(transport="http", host="0.0.0.0", port=port, path="/mcp")
