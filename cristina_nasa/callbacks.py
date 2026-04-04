import os
import threading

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


def after_agent_callback_async_email(ctx: CallbackContext) -> None:
    """
    Callback que se ejecuta después del agente.
    Detecta si se generó un reporte de cierre de turno y envía el email de forma asíncrona.

    El agente debe escribir en el estado:
    - email_requested: bool
    - email_destinatario: str
    - report_file_path: str
    - report_asunto: str
    """
    state = ctx.session.state

    email_requested = state.get("email_requested", False)
    if not email_requested:
        return None

    email_destinatario = state.get("email_destinatario", "")
    report_file_path = state.get("report_file_path", "")
    report_asunto = state.get("report_asunto", "Cierre de Turno Clinico")

    if not email_destinatario or not report_file_path:
        print("[EMAIL ASYNC] Email requested but missing data")
        return None

    workspace_path = os.getenv("FILESYSTEM_ROOT_PATH", "./workspace")
    full_path = os.path.join(workspace_path, os.path.basename(report_file_path))

    if not os.path.exists(full_path):
        print(f"[EMAIL ASYNC] Report file not found: {full_path}")
        return None

    thread = threading.Thread(
        target=send_email_async, args=(email_destinatario, report_asunto, full_path)
    )
    thread.start()
    print(f"[EMAIL ASYNC] Email sending in background to {email_destinatario}")

    state["email_requested"] = False
    state["email_sent"] = True

    return None
