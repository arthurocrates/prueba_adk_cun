import glob
import os
import threading
from datetime import datetime

from google.adk.agents.callback_context import CallbackContext


def send_email_async(destinatario: str, asunto: str, file_path: str) -> None:
    """
    Envía email en un thread separado para no bloquear.
    """
    try:
        from cristina_nasa.tools.smtp_email import enviar_correo_smtp

        result = enviar_correo_smtp(destinatario, asunto, file_path)
        print(f"[EMAIL ASYNC] Result: {result}")
    except Exception as e:
        print(f"[EMAIL ASYNC] Error: {e}")


def after_agent_callback_async_email(callback_context: CallbackContext) -> None:
    """
    Callback que se ejecuta después del agente.
    Verifica si se solicitó email y lo envía de forma asíncrona.
    """
    import cristina_nasa.tools.smtp_email as smtp_module

    if not getattr(smtp_module, "_email_requested", False):
        return None

    email_destinatario = getattr(smtp_module, "_email_destinatario", "")
    report_asunto = getattr(smtp_module, "_email_asunto", "Cierre de Turno Clinico")

    if not email_destinatario:
        print("[EMAIL ASYNC] Email requested but no recipient")
        return None

    workspace_path = os.getenv("FILESYSTEM_ROOT_PATH", "./workspace")

    report_files = glob.glob(os.path.join(workspace_path, "cierre_*.md"))
    if not report_files:
        print("[EMAIL ASYNC] No report files found")
        return None

    latest_report = max(report_files, key=os.path.getmtime)

    report_mtime = os.path.getmtime(latest_report)
    now = datetime.now().timestamp()
    if now - report_mtime > 300:
        print(f"[EMAIL ASYNC] Report too old ({now - report_mtime}s), not sending")
        return None

    thread = threading.Thread(
        target=send_email_async, args=(email_destinatario, report_asunto, latest_report)
    )
    thread.start()
    print(f"[EMAIL ASYNC] Email sending in background to {email_destinatario}")

    smtp_module._email_requested = False
    smtp_module._email_destinatario = ""
    smtp_module._email_asunto = ""

    return None
