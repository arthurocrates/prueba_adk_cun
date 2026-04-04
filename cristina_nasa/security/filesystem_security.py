import pathlib


def validate_path(path: str, workspace: pathlib.Path) -> pathlib.Path:
    """
    Valida que un path esté dentro del workspace.
    Previene path traversal attacks.

    Args:
        path: Path a validar
        workspace: Directorio workspace base

    Returns:
        pathlib.Path validado

    Raises:
        ValueError: Si el path esta fuera del workspace o es maliciouso
    """
    if "\x00" in path:
        raise ValueError("Null byte detected in path")

    resolved = pathlib.Path(path).resolve()
    workspace_resolved = workspace.resolve()

    try:
        resolved.relative_to(workspace_resolved)
    except ValueError:
        raise ValueError(f"Path outside workspace: {path}")

    if resolved.is_symlink():
        target = resolved.resolve()
        try:
            target.relative_to(workspace_resolved)
        except ValueError:
            raise ValueError(f"Symlink pointing outside workspace: {path}")

    return resolved


def sanitize_filename(filename: str) -> str:
    """
    Sanitiza un nombre de archivo eliminando caracteres peligrosos.

    Args:
        filename: Nombre de archivo a sanitizar

    Returns:
        Nombre de archivo seguro
    """
    dangerous_chars = ["..", "/", "\\", "\x00", "\n", "\r"]
    sanitized = filename
    for char in dangerous_chars:
        sanitized = sanitized.replace(char, "_")

    return sanitized
