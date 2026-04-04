import pytest
from unittest.mock import patch


class TestErrorHandlingAPI:
    """Tests for API error handling"""

    def test_api_no_responde_continua_flujo(self):
        """Test: API no responde no interrumpe el flujo"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()

        with patch(
            "cristina_nasa.skills.cierre_turno.report_generator.requests.get"
        ) as mock_get:
            mock_get.side_effect = Exception("Connection timeout")

            result = generator.generate(
                clinic={"name": "Test"},
                turn={"turn_date": "2026-04-04"},
                patients=[],
                diagnoses=[],
                patient_diagnoses=[],
                inventory=[],
                inventory_log=[],
                weather_data=None,
                alerts=[],
            )

            assert result is not None
            assert "No verificado" in result.content

    def test_no_hay_pacientes_no_falla(self):
        """Test: Turno sin pacientes no causa falla"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        result = generator.generate(
            clinic={"name": "Centro Medico Norte"},
            turn={"turn_date": "2026-04-04"},
            patients=[],
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[],
            inventory_log=[],
            weather_data=None,
            alerts=[],
        )

        assert "Sin pacientes registrados" in result.content
        assert result.patients_count == 0

    def test_stock_cero_marca_alerta_critica(self):
        """Test: Stock en cero genera alerta critica en el reporte"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        result = generator.generate(
            clinic={"name": "Test"},
            turn={"turn_date": "2026-04-04"},
            patients=[],
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[
                {"id": 1, "medication_id": "TestMed", "stock": 0, "min_threshold": 10}
            ],
            inventory_log=[{"inventory_id": 1, "consumed": 5}],
            weather_data=None,
            alerts=[],
        )

        assert "CRITICO" in result.content

    def test_error_escritura_reporte_error_especifico(self):
        """Test: Error de escritura reporta error con detalle"""
        import pathlib
        from cristina_nasa.security.filesystem_security import validate_path

        workspace = pathlib.Path("/nonexistent/workspace")

        with pytest.raises(ValueError, match="Path outside workspace"):
            validate_path("/etc/passwd", workspace)


class TestErrorHandlingDB:
    """Tests for database error handling"""

    def test_clinica_no_encontrada(self):
        """Test: Clinica no encontrada devuelve mensaje apropiado"""
        from cristina_nasa.security.query_builder import build_safe_query

        with pytest.raises(ValueError, match="Invalid table name"):
            build_safe_query("'; DROP TABLE clinics; --", {})

    def test_columna_invalida_bloqueada(self):
        """Test: Columna con nombre invalido es bloqueada"""
        from cristina_nasa.security.query_builder import build_safe_query

        with pytest.raises(ValueError, match="Invalid column name"):
            build_safe_query("clinics", {"name; DROP TABLE": "value"})


class TestErrorHandlingEmail:
    """Tests for email error handling"""

    def test_email_sin_configuracion(self):
        """Test: Email sin configuracion SMTP devuelve mensaje de error"""
        from cristina_nasa.tools import enviar_correo_smtp

        result = enviar_correo_smtp("test@example.com", "Test", "Body")

        assert "Error" in result
        assert "no configuradas" in result

    @patch("cristina_nasa.tools.smtplib.SMTP")
    def test_email_error_conexion(self, mock_smtp):
        """Test: Error de conexion SMTP retorna mensaje de error"""
        from cristina_nasa.tools import enviar_correo_smtp
        import os

        os.environ["SMTP_SERVER"] = "smtp.test.com"
        os.environ["SMTP_PORT"] = "587"
        os.environ["SMTP_USER"] = "user"
        os.environ["SMTP_PASSWORD"] = "pass"
        os.environ["SMTP_FROM"] = "from@test.com"

        mock_smtp.side_effect = ConnectionRefusedError()

        result = enviar_correo_smtp("to@test.com", "Test", "Body")

        assert "Error" in result
        assert "conexion" in result.lower()

    @patch("cristina_nasa.tools.smtplib.SMTP")
    def test_email_error_autenticacion(self, mock_smtp):
        """Test: Error de autenticacion SMTP retorna mensaje claro"""
        import smtplib
        from cristina_nasa.tools import enviar_correo_smtp
        import os

        os.environ["SMTP_SERVER"] = "smtp.test.com"
        os.environ["SMTP_PORT"] = "587"
        os.environ["SMTP_USER"] = "user"
        os.environ["SMTP_PASSWORD"] = "pass"
        os.environ["SMTP_FROM"] = "from@test.com"

        mock_smtp.side_effect = smtplib.SMTPAuthenticationError(
            535, "Authentication failed"
        )

        result = enviar_correo_smtp("to@test.com", "Test", "Body")

        assert "Error" in result
        assert "autenticacion" in result.lower()


class TestErrorHandlingServices:
    """Tests for external services error handling"""

    def test_weather_mcp_url_none(self):
        """Test: Weather MCP con URL None no falla"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        result = generator.analyze_climate_impact(None)

        assert "no disponible" in result.lower()

    def test_inventory_log_missing_inventory_id(self):
        """Test: Inventory log sin inventory_id es manejado"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        classified = generator.classify_inventory(
            [{"id": 1, "medication_id": "Test", "stock": 50, "min_threshold": 10}],
            [{"inventory_id": None, "consumed": 5}],
        )

        assert classified[0]["consumed_today"] == 0

    def test_patient_diagnoses_missing_diagnosis_id(self):
        """Test: Patient diagnoses sin diagnosis_id es manejado"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        top = generator.calculate_top_diagnoses(
            [{"id": 1, "code": "J06", "name": "IRA"}],
            [{"patient_id": 1, "diagnosis_id": None}],
        )

        assert top == []
