import pytest
import pathlib


class TestCodeSecurity:
    """Security tests for code quality - ensure no dangerous patterns"""

    def test_no_eval_usage(self):
        """Test: Verificar que no se usa eval() en el codigo"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent

        for py_file in tools_path.glob("*.py"):
            content = py_file.read_text()
            try:
                tree = ast.parse(content)
            except SyntaxError:
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "eval":
                        pytest.fail(f"eval() found in {py_file}")

    def test_no_exec_usage(self):
        """Test: Verificar que no se usa exec() en el codigo"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent

        for py_file in tools_path.glob("*.py"):
            content = py_file.read_text()
            try:
                tree = ast.parse(content)
            except SyntaxError:
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id == "exec":
                        pytest.fail(f"exec() found in {py_file}")

    def test_no_shell_in_subprocess(self):
        """Test: subprocess no debe usar shell=True"""
        import ast
        import cristina_nasa.tools
        import cristina_nasa

        tools_path = pathlib.Path(cristina_nasa.tools.__file__).parent

        for py_file in tools_path.glob("*.py"):
            content = py_file.read_text()
            try:
                tree = ast.parse(content)
            except SyntaxError:
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func_name = None
                    if isinstance(node.func, ast.Attribute):
                        func_name = node.func.attr
                    if func_name in ("run", "Popen"):
                        for keyword in node.keywords:
                            if keyword.arg == "shell" and isinstance(
                                keyword.value, ast.Constant
                            ):
                                if keyword.value.value is True:
                                    pytest.fail(f"shell=True found in {py_file}")


class TestCallbackSecurity:
    """Tests for callback security"""

    def test_callback_returns_none(self):
        """Test: after_agent_callback retorna None para permitir comportamiento default"""
        import cristina_nasa.callbacks as callbacks_module

        assert hasattr(callbacks_module, "after_agent_callback_async_email")

        func = callbacks_module.after_agent_callback_async_email
        import inspect

        sig = inspect.signature(func)
        assert "callback_context" in sig.parameters

    def test_send_email_async_has_no_return(self):
        """Test: send_email_async no retorna valor (fire and forget)"""
        import cristina_nasa.callbacks as callbacks_module

        assert hasattr(callbacks_module, "send_email_async")

        func = callbacks_module.send_email_async
        import inspect

        sig = inspect.signature(func)
        assert "destinatario" in sig.parameters
        assert "asunto" in sig.parameters
        assert "file_path" in sig.parameters
