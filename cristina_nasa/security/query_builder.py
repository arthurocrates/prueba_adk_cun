import re


DANGEROUS_PATTERNS = [
    r"UNION",
    r"SELECT",
    r"INSERT",
    r"UPDATE",
    r"DELETE",
    r"DROP",
    r"CREATE",
    r"ALTER",
    r";--",
    r"--",
    r"\x00",
    r"'\s*(OR|AND)\s+'",
]


def sanitize_input(user_input: str) -> str:
    """
    Sanitiza input de usuario para prevenir SQL injection.
    Elimina patrones peligrosos y caracteres de escape.

    Args:
        user_input: Input del usuario a sanitizar

    Returns:
        Input sanitizado seguro para usar en queries
    """
    if not user_input:
        return ""

    sanitized = user_input

    sanitized = re.sub(r"['\"]", "", sanitized)

    for pattern in DANGEROUS_PATTERNS:
        sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)

    sanitized = sanitized.strip()

    return sanitized


def build_safe_query(table: str, conditions: dict) -> tuple[str, list]:
    """
    Construye una query SQL segura con parametros.

    Args:
        table: Nombre de la tabla
        conditions: Dict de condiciones {columna: valor}

    Returns:
        Tuple de (query, parametros)
    """
    import re

    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", table):
        raise ValueError("Invalid table name")

    allowed_columns = set()
    for col in conditions:
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", col):
            raise ValueError(f"Invalid column name: {col}")
        allowed_columns.add(col)

    where_clauses = []
    params = []

    for col, val in conditions.items():
        where_clauses.append(f"{col} = ?")
        params.append(str(val))

    where_str = " AND ".join(where_clauses) if where_clauses else "1=1"

    query = f"SELECT * FROM {table} WHERE {where_str}"

    return query, params
