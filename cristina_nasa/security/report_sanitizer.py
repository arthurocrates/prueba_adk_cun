import html


def sanitize_for_markdown(text: str) -> str:
    """
    Sanitiza texto para uso en reportes Markdown.
    Previene XSS y problemas de rendering.

    Args:
        text: Texto a sanitizar

    Returns:
        Texto seguro para Markdown
    """
    if not text:
        return ""

    text = html.escape(text)

    text = text.replace("\x00", "")

    return text


def format_patient_name(name: str) -> str:
    """
    Formatea nombre de paciente de forma segura.

    Args:
        name: Nombre del paciente

    Returns:
        Nombre formateado
    """
    return sanitize_for_markdown(name.strip())


def format_diagnosis_name(name: str) -> str:
    """
    Formatea nombre de diagnostico de forma segura.

    Args:
        name: Nombre del diagnostico

    Returns:
        Nombre formateado
    """
    return sanitize_for_markdown(name.strip())
