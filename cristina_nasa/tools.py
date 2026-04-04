import os
import smtplib
from email.message import EmailMessage


def enviar_correo_smtp(destinatario: str, asunto: str, cuerpo: str) -> str:
    """
    Envía un correo electrónico mediante SMTP.

    Args:
        destinatario: Dirección de email del destinatario.
        asunto: Asunto del mensaje.
        cuerpo: Contenido principal del mensaje.

    Returns:
        Mensaje de éxito o descripción del error.
    """
    smtp_server = os.getenv("SMTP_SERVER")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_password = os.getenv("SMTP_PASSWORD")
    smtp_from = os.getenv("SMTP_FROM")

    if not all([smtp_server, smtp_user, smtp_password, smtp_from]):
        return (
            "Error: Variables SMTP no configuradas. "
            "Necesitas SMTP_SERVER, SMTP_USER, SMTP_PASSWORD y SMTP_FROM."
        )

    try:
        msg = EmailMessage()
        msg.set_content(cuerpo)
        msg["Subject"] = asunto
        msg["From"] = smtp_from
        msg["To"] = destinatario

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)

        return f"Correo enviado exitosamente a {destinatario}."

    except smtplib.SMTPAuthenticationError:
        return "Error de autenticación SMTP: Credenciales incorrectas o cuenta requiere contraseña de aplicación."
    except ConnectionRefusedError:
        return "Error de conexión SMTP: No se pudo conectar al servidor de correo."
    except Exception as e:
        return f"Error al enviar correo: {str(e)}"
