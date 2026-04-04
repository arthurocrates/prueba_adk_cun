

class TestSkillCierreTurnoHappyPath:
    """Happy path tests for Cierre de Turno skill"""

    def test_generar_cierre_exito(
        self,
        sample_clinic_data,
        sample_turn_data,
        sample_patients_data,
        sample_diagnoses_data,
        sample_patient_diagnoses,
        sample_inventory_data,
        sample_inventory_log,
    ):
        """Test: Generacion exitosa de cierre de turno con todos los datos"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()

        result = generator.generate(
            clinic=sample_clinic_data,
            turn=sample_turn_data,
            patients=sample_patients_data,
            diagnoses=sample_diagnoses_data,
            patient_diagnoses=sample_patient_diagnoses,
            inventory=sample_inventory_data,
            inventory_log=sample_inventory_log,
            weather_data={"temp": 25, "condition": "sunny"},
            alerts=[],
        )

        assert result is not None
        assert "Centro Medico Norte" in result.content
        assert "2026-04-04" in result.content
        assert len(result.patients_count) == 4

    def test_top_3_diagnosticos_ordenados(
        self, sample_diagnoses_data, sample_patient_diagnoses
    ):
        """Test: Top 3 diagnosticos se calculan correctamente ordenados por frecuencia"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        top3 = generator.calculate_top_diagnoses(
            sample_diagnoses_data, sample_patient_diagnoses
        )

        assert len(top3) == 3
        assert top3[0]["count"] >= top3[1]["count"] >= top3[2]["count"]

    def test_clasificacion_inventario_critico(self, sample_inventory_data):
        """Test: Inventario con stock=0 se clasifica como critico"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        classified = generator.classify_inventory(sample_inventory_data)

        critico = [i for i in classified if i["status"] == "critico"]
        assert len(critico) == 1
        assert critico[0]["stock"] == 0

    def test_clasificacion_inventario_bajo(self, sample_inventory_data):
        """Test: Inventario con stock bajo se clasifica correctamente"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        classified = generator.classify_inventory(sample_inventory_data)

        bajo = [i for i in classified if i["status"] == "bajo"]
        assert len(bajo) == 1
        assert bajo[0]["stock"] == 5

    def test_proyeccion_stock(self, sample_inventory_data, sample_inventory_log):
        """Test: Proyeccion de stock se calcula correctamente"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        projections = generator.calculate_projections(
            sample_inventory_data, sample_inventory_log
        )

        for proj in projections:
            assert proj["projected"] == proj["stock"] - proj["consumed_today"]


class TestSkillCierreTurnoEdgeCases:
    """Edge case tests for Cierre de Turno skill"""

    def test_sin_pacientes(self, sample_clinic_data, sample_turn_data):
        """Test: Turno sin pacientes no falla, indica mensaje apropiado"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        result = generator.generate(
            clinic=sample_clinic_data,
            turn=sample_turn_data,
            patients=[],
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[],
            inventory_log=[],
            weather_data=None,
            alerts=[],
        )

        assert "Sin pacientes registrados" in result.content

    def test_sin_diagnosticos(
        self, sample_clinic_data, sample_turn_data, sample_patients_data
    ):
        """Test: Pacientes sin diagnosticos asignados"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        top3 = generator.calculate_top_diagnoses([], [])

        assert top3 == []

    def test_turno_abierto(
        self, sample_clinic_data, sample_turn_data, sample_patients_data
    ):
        """Test: Turno con status 'open' indica hora de cierre como 'En curso'"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        open_turn = {**sample_turn_data, "end_time": None, "status": "open"}

        generator = ReportGenerator()
        result = generator.generate(
            clinic=sample_clinic_data,
            turn=open_turn,
            patients=sample_patients_data,
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[],
            inventory_log=[],
            weather_data=None,
            alerts=[],
        )

        assert "En curso" in result.content


class TestSkillCierreTurnoAlerts:
    """Tests for alerts handling"""

    def test_alertas_sanitarias_incluidas(self, sample_clinic_data, sample_turn_data):
        """Test: Alertas sanitarias se incluyen en el reporte"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        alerts = [
            {"title": "Brote de Dengue", "source": "Ministerio de Salud"},
            {"title": "Alerta por calor extremo", "source": "Clima local"},
        ]

        result = generator.generate(
            clinic=sample_clinic_data,
            turn=sample_turn_data,
            patients=[],
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[],
            inventory_log=[],
            weather_data={"temp": 40, "condition": "hot"},
            alerts=alerts,
        )

        assert "Dengue" in result.content
        assert "calor extremo" in result.content

    def test_sin_alertas_mensaje_apropiado(self, sample_clinic_data, sample_turn_data):
        """Test: Cuando no hay alertas, reporte indica que no hay activas"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        result = generator.generate(
            clinic=sample_clinic_data,
            turn=sample_turn_data,
            patients=[],
            diagnoses=[],
            patient_diagnoses=[],
            inventory=[],
            inventory_log=[],
            weather_data=None,
            alerts=[],
        )

        assert (
            "No se reportan alertas" in result.content
            or "Sin alertas" in result.content
        )


class TestClimaAnalisis:
    """Tests for weather/health analysis"""

    def test_analisis_clima_lluvia(self):
        """Test: Lluvia se vincula con riesgo de dengue/enfermedades hidricas"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        analisis = generator.analyze_climate_impact(
            {"condition": "rain", "precipitation": 50}
        )

        assert "dengue" in analisis.lower() or "hidrica" in analisis.lower()

    def test_analisis_clima_calor_extremo(self):
        """Test: Calor extremo se vincula con golpe de calor"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        analisis = generator.analyze_climate_impact({"temp": 42, "condition": "sunny"})

        assert "calor" in analisis.lower() or "deshidratacion" in analisis.lower()

    def test_analisis_clima_sin_datos(self):
        """Test: Sin datos climaticos indica que no se pudo verificar"""
        from cristina_nasa.skills.cierre_turno.report_generator import ReportGenerator

        generator = ReportGenerator()
        analisis = generator.analyze_climate_impact(None)

        assert "no disponible" in analisis.lower() or "verificado" in analisis.lower()
