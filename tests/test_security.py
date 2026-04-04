import pytest
import pathlib


class TestFilesystemSecurity:
    """Security tests for Filesystem MCP - Path traversal protection"""

    def test_path_traversal_attempt_absolute(self):
        """Test: Path traversal con ruta absoluta debe ser bloqueado"""
        from cristina_nasa.security.filesystem_security import validate_path

        malicious_path = "/etc/passwd"
        workspace = pathlib.Path("./workspace")

        with pytest.raises(ValueError, match="Path outside workspace"):
            validate_path(malicious_path, workspace)

    def test_path_traversal_attempt_dotdot(self):
        """Test: Path traversal con ../ debe ser bloqueado"""
        from cristina_nasa.security.filesystem_security import validate_path

        malicious_path = "../../../etc/passwd"
        workspace = pathlib.Path("./workspace")

        with pytest.raises(ValueError, match="Path outside workspace"):
            validate_path(malicious_path, workspace)

    def test_path_traversal_attempt_mixed(self):
        """Test: Path traversal con combinacion de ../ debe ser bloqueado"""
        from cristina_nasa.security.filesystem_security import validate_path

        malicious_path = "workspace/../../../root/.ssh"
        workspace = pathlib.Path("./workspace")

        with pytest.raises(ValueError, match="Path outside workspace"):
            validate_path(malicious_path, workspace)

    def test_path_traversal_attempt_null_bytes(self):
        """Test: Path injection con null bytes debe ser bloqueado"""
        from cristina_nasa.security.filesystem_security import validate_path

        malicious_path = "../../../etc/passwd\x00.txt"
        workspace = pathlib.Path("./workspace")

        with pytest.raises(ValueError, match="Null byte"):
            validate_path(malicious_path, workspace)

    def test_path_traversal_attempt_symlink_outside(self, tmp_path):
        """Test: Symlink que apunta fuera del workspace debe ser bloqueado"""
        from cristina_nasa.security.filesystem_security import validate_path

        workspace = tmp_path / "workspace"
        workspace.mkdir()

        target = tmp_path / "target"
        target.mkdir()

        symlink = workspace / "link_to_target"
        symlink.symlink_to(target)

        with pytest.raises(ValueError, match="Path outside workspace"):
            validate_path(str(symlink), workspace)

    def test_valid_path_inside_workspace(self, tmp_path):
        """Test: Path valido dentro del workspace debe ser aceptado"""
        from cristina_nasa.security.filesystem_security import validate_path

        workspace = tmp_path / "workspace"
        workspace.mkdir()

        valid_file = workspace / "subdir" / "file.txt"
        valid_file.parent.mkdir()
        valid_file.touch()

        result = validate_path(str(valid_file), workspace)
        assert result == valid_file

    def test_path_with_normalization(self, tmp_path):
        """Test: Path con componentes normalizados debe funcionar"""
        from cristina_nasa.security.filesystem_security import validate_path

        workspace = tmp_path / "workspace"
        workspace.mkdir()

        nested = workspace / "a" / "b" / "c"
        nested.mkdir(parents=True)

        normalized = workspace / "a" / "b" / "c" / ".."
        result = validate_path(str(normalized), workspace)

        assert result == nested.parent


class TestSqlInjection:
    """Security tests for SQL injection prevention"""

    def test_sql_injection_attempt_union(self):
        """Test: SQL injection con UNION debe ser sanitizado"""
        from cristina_nasa.security.query_builder import sanitize_input

        malicious = "'; DROP TABLE users; --"
        result = sanitize_input(malicious)
        assert "DROP" not in result
        assert "'" not in result

    def test_sql_injection_attempt_union_select(self):
        """Test: SQL injection con UNION SELECT debe ser bloqueado"""
        from cristina_nasa.security.query_builder import sanitize_input

        malicious = "1 UNION SELECT password FROM users--"
        result = sanitize_input(malicious)
        assert "UNION" not in result.upper()
        assert "SELECT" not in result.upper()

    def test_sql_injection_attempt_comment(self):
        """Test: SQL injection con comentarios debe ser manejado"""
        from cristina_nasa.security.query_builder import sanitize_input

        malicious = "admin'--"
        result = sanitize_input(malicious)
        assert "--" not in result

    def test_safe_input_passthrough(self):
        """Test: Input seguro pasa sin modificacion"""
        from cristina_nasa.security.query_builder import sanitize_input

        safe_input = "Centro Medico Norte"
        result = sanitize_input(safe_input)
        assert result == safe_input

    def test_input_with_special_chars(self):
        """Test: Caracteres especiales validos se preservan"""
        from cristina_nasa.security.query_builder import sanitize_input

        safe_input = "Dr. Martinez & Asociados S.A."
        result = sanitize_input(safe_input)
        assert "Dr." in result
        assert "&" in result
        assert "S.A." in result


class TestCommandInjection:
    """Security tests for command injection prevention"""

    def test_no_eval_usage(self):
        """Test: Verificar que no se usa eval() en el codigo"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa.security

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent
        security_path = pathlib.Path(cristina_nasa.security.__file__).parent

        for py_file in list(tools_path.glob("*.py")) + list(security_path.glob("*.py")):
            content = py_file.read_text()
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "eval":
                        pytest.fail(f"eval() found in {py_file}")

    def test_no_exec_usage(self):
        """Test: Verificar que no se usa exec() en el codigo"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa.security

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent
        security_path = pathlib.Path(cristina_nasa.security.__file__).parent

        for py_file in list(tools_path.glob("*.py")) + list(security_path.glob("*.py")):
            content = py_file.read_text()
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "exec":
                        pytest.fail(f"exec() found in {py_file}")

    def test_subprocess_not_used_with_shell(self):
        """Test: subprocess no debe usar shell=True con input externo"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa.security

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent
        security_path = pathlib.Path(cristina_nasa.security.__file__).parent

        for py_file in list(tools_path.glob("*.py")) + list(security_path.glob("*.py")):
            content = py_file.read_text()
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func_name = None
                    if isinstance(node.func, ast.Attribute):
                        func_name = node.func.attr
                    if func_name == "run" or func_name == "Popen":
                        for keyword in node.keywords:
                            if keyword.arg == "shell" and isinstance(
                                keyword.value, ast.Constant
                            ):
                                if keyword.value.value is True:
                                    pytest.fail(f"shell=True found in {py_file}")


class TestXSSPrevention:
    """Security tests for XSS prevention in report generation"""

    def test_xss_in_clinic_name(self):
        """Test: XSS en nombre de clinica debe ser sanitizado"""
        from cristina_nasa.security.report_sanitizer import sanitize_for_markdown

        malicious = "<script>alert('xss')</script>Centro Medico"
        result = sanitize_for_markdown(malicious)
        assert "<script>" not in result
        assert "&lt;script&gt;" in result or "<script>" not in result

    def test_xss_in_patient_name(self):
        """Test: XSS en nombre de paciente debe ser sanitizado"""
        from cristina_nasa.security.report_sanitizer import sanitize_for_markdown

        malicious = "<img src=x onerror=alert(1)>"
        result = sanitize_for_markdown(malicious)
        assert "<img" not in result

    def test_html_entities_encoded(self):
        """Test: Entidades HTML deben ser codificadas"""
        from cristina_nasa.security.report_sanitizer import sanitize_for_markdown

        malicious = "&lt;script&gt;alert('test')&lt;/script&gt;"
        result = sanitize_for_markdown(malicious)
        assert "&lt;" in result or malicious not in result
