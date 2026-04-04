import pytest
from unittest.mock import patch
import tempfile
import os


class TestErrorHandlingEmail:
    """Tests for email error handling"""

    def test_email_sin_configuracion(self, tmp_path):
        """Test: Email sin configuracion SMTP devuelve mensaje de error"""
        from cristina_nasa.tools.smtp_email import enviar_correo_smtp

        test_file = tmp_path / "test.md"
        test_file.write_text("# Test content")

        os.environ.pop("SMTP_SERVER", None)
        os.environ.pop("SMTP_USER", None)
        os.environ.pop("SMTP_PASSWORD", None)
        os.environ.pop("SMTP_FROM", None)

        result = enviar_correo_smtp("test@example.com", "Test", str(test_file))

        assert "Error" in result
        assert "no configuradas" in result

    @patch("cristina_nasa.tools.smtp_email.smtplib.SMTP")
    def test_email_error_conexion(self, mock_smtp, tmp_path):
        """Test: Error de conexion SMTP retorna mensaje de error"""
        from cristina_nasa.tools.smtp_email import enviar_correo_smtp

        test_file = tmp_path / "test.md"
        test_file.write_text("# Test content")

        os.environ["SMTP_SERVER"] = "smtp.test.com"
        os.environ["SMTP_PORT"] = "587"
        os.environ["SMTP_USER"] = "user"
        os.environ["SMTP_PASSWORD"] = "pass"
        os.environ["SMTP_FROM"] = "from@test.com"

        mock_smtp.side_effect = ConnectionRefusedError()

        result = enviar_correo_smtp("to@test.com", "Test", str(test_file))

        assert "Error" in result
        assert "conexion" in result.lower()

    @patch("cristina_nasa.tools.smtp_email.smtplib.SMTP")
    def test_email_error_autenticacion(self, mock_smtp, tmp_path):
        """Test: Error de autenticacion SMTP retorna mensaje claro"""
        import smtplib
        from cristina_nasa.tools.smtp_email import enviar_correo_smtp

        test_file = tmp_path / "test.md"
        test_file.write_text("# Test content")

        os.environ["SMTP_SERVER"] = "smtp.test.com"
        os.environ["SMTP_PORT"] = "587"
        os.environ["SMTP_USER"] = "user"
        os.environ["SMTP_PASSWORD"] = "pass"
        os.environ["SMTP_FROM"] = "from@test.com"

        mock_smtp.side_effect = smtplib.SMTPAuthenticationError(
            535, "Authentication failed"
        )

        result = enviar_correo_smtp("to@test.com", "Test", str(test_file))

        assert "Error" in result
        assert "autenticacion" in result.lower()

    def test_solicitar_envio_email_sin_parametros(self):
        """Test: solicitar_envio_email requiere parametros"""
        from cristina_nasa.tools.smtp_email import solicitar_envio_email

        result = solicitar_envio_email("test@test.com", "Test Clinica")

        assert "Solicitud de email registrada" in result
        assert "test@test.com" in result

    def test_generar_resumen_con_contenido_vacio(self):
        """Test: generar_resumen maneja contenido vacio"""
        from cristina_nasa.tools.smtp_email import generar_resumen

        result = generar_resumen("")

        assert "ver archivo adjunto" in result

    def test_generar_resumen_solo_headers(self):
        """Test: generar_resumen con solo headers markdown"""
        from cristina_nasa.tools.smtp_email import generar_resumen

        contenido = """# Reporte
## Seccion 1
---
## Seccion 2
---
"""
        result = generar_resumen(contenido)

        assert "# Reporte" in result
        assert "## Seccion 1" in result
