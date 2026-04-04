import os
import smtplib
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def enviar_correo_smtp(destinatario: str, asunto: str, file_path: str) -> str:
    """
    Envía un correo electrónico mediante SMTP con resumen y archivo adjunto.

    Args:
        destinatario: Dirección de email del destinatario.
        asunto: Asunto del mensaje.
        file_path: Ruta al archivo con el contenido del reporte.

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
        with open(file_path, "r") as f:
            contenido = f.read()

        msg = MIMEMultipart()
        msg["Subject"] = asunto
        msg["From"] = smtp_from
        msg["To"] = destinatario

        resumen = generar_resumen(contenido)

        msg.attach(MIMEText(resumen, "plain", "utf-8"))

        filename = os.path.basename(file_path)
        attachment = MIMEText(contenido, "plain", "utf-8")
        attachment.add_header("Content-Disposition", "attachment", filename=filename)
        msg.attach(attachment)

        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.send_message(msg)

        return f"Correo enviado exitosamente a {destinatario}."

    except FileNotFoundError:
        return f"Error: No se encontró el archivo {file_path}"
    except smtplib.SMTPAuthenticationError:
        return "Error de autenticacion SMTP: Credenciales incorrectas o cuenta requiere contrasena de aplicacion."
    except ConnectionRefusedError:
        return "Error de conexion SMTP: No se pudo conectar al servidor de correo."
    except Exception as e:
        return f"Error al enviar correo: {str(e)}"


def generar_resumen(contenido: str) -> str:
    """
    Genera un resumen con puntos del contenido del reporte.

    Args:
        contenido: Contenido completo del reporte.

    Returns:
        Resumen en formato texto con bullets.
    """
    lineas = contenido.split("\n")
    resumen = []
    seccion_actual = ""

    for linea in lineas:
        linea = linea.strip()
        if not linea:
            continue
        if linea.startswith("# "):
            resumen.append(f"\n{linea}\n{'=' * len(linea)}")
        elif linea.startswith("## "):
            resumen.append(f"\n{linea}\n{'-' * len(linea)}")
            seccion_actual = linea.replace("## ", "").strip()
        elif linea.startswith("|") and "|" in linea:
            if seccion_actual and not resumen[-1].endswith(":"):
                resumen.append(f"  • {seccion_actual}")
            continue
        elif linea.startswith("-"):
            resumen.append(f"  {linea}")
        elif linea.startswith("**") and linea.endswith("**"):
            resumen.append(f"  • {linea.strip('*')}")

    resumen_final = "\n".join(resumen[:50])

    resumen_final += "\n\n... (ver archivo adjunto para reporte completo)"

    return resumen_final
