import os

import httpx
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

RESEND_API_KEY = os.environ["RESEND_API_KEY"]
# Remitente por defecto. Sin dominio verificado en Resend, usar "onboarding@resend.dev"
# (solo permite enviar al email con el que te registraste en Resend).
# Con dominio propio verificado, podés poner algo tipo "claude@tudominio.com".
FROM_ADDRESS = os.getenv("FROM_ADDRESS", "Claude Routine <onboarding@resend.dev>")

RESEND_ENDPOINT = "https://api.resend.com/emails"

mcp = FastMCP(
    name="email-mcp",
    instructions=(
        "Servidor MCP para enviar emails reales vía Resend HTTP API. "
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
    """Envía un email usando la API de Resend.

    Args:
        to: Dirección destino (ej: julianpili05@gmail.com). Acepta múltiples separadas por coma.
        subject: Asunto del email.
        html_body: Contenido en HTML.
        text_body: Fallback en texto plano para clientes sin HTML. Opcional.

    Returns:
        Confirmación con el ID del email en Resend.
    """
    recipients = [addr.strip() for addr in to.split(",") if addr.strip()]
    if not recipients:
        raise ValueError("Falta el destinatario (parámetro 'to').")

    payload = {
        "from": FROM_ADDRESS,
        "to": recipients,
        "subject": subject,
        "html": html_body,
    }
    if text_body:
        payload["text"] = text_body

    headers = {
        "Authorization": f"Bearer {RESEND_API_KEY}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=30.0) as client:
        response = client.post(RESEND_ENDPOINT, json=payload, headers=headers)

    if response.status_code >= 400:
        raise RuntimeError(
            f"Resend API error {response.status_code}: {response.text}"
        )

    data = response.json()
    email_id = data.get("id", "desconocido")
    return f"Email enviado a {', '.join(recipients)} (asunto: {subject!r}, resend_id: {email_id})."


@mcp.tool()
def ping() -> str:
    """Health check del servidor MCP. Útil para verificar que el endpoint está vivo."""
    return "email-mcp OK"


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    mcp.run(transport="http", host="0.0.0.0", port=port, path="/mcp")
