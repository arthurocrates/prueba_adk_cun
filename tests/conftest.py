import pytest
from unittest.mock import MagicMock
import os

os.environ.setdefault("SUPABASE_PROJECT_REF", "test_project")
os.environ.setdefault("SUPABASE_ACCESS_TOKEN", "test_token")
os.environ.setdefault("FILESYSTEM_ROOT_PATH", "./workspace")
os.environ.setdefault("WEATHER_MCP_URL", "https://test.mcp.com")


@pytest.fixture
def mock_supabase_mcp():
    mock = MagicMock()
    mock.tools = [
        {"name": "query", "description": "Execute SQL query"},
        {"name": "list_tables", "description": "List all tables"},
    ]
    return mock


@pytest.fixture
def mock_filesystem_mcp():
    mock = MagicMock()
    mock.tools = [
        {"name": "read_file", "description": "Read a file"},
        {"name": "write_file", "description": "Write to a file"},
        {"name": "list_directory", "description": "List directory contents"},
    ]
    return mock


@pytest.fixture
def mock_weather_mcp():
    mock = MagicMock()
    mock.tools = [
        {"name": "get_current_weather", "description": "Get current weather"},
    ]
    return mock


@pytest.fixture
def mock_google_search():
    mock = MagicMock()
    mock.tools = [
        {"name": "google_search", "description": "Search the web"},
    ]
    return mock


@pytest.fixture
def sample_clinic_data():
    return {"id": 1, "name": "Centro Medico Norte", "address": "Calle Principal 123"}


@pytest.fixture
def sample_turn_data():
    return {
        "id": 1,
        "clinic_id": 1,
        "turn_date": "2026-04-04",
        "start_time": "2026-04-04T08:00:00Z",
        "end_time": "2026-04-04T16:00:00Z",
        "status": "closed",
    }


@pytest.fixture
def sample_patients_data():
    return [
        {"id": 1, "turn_id": 1, "name": "Juan Perez", "age": 45},
        {"id": 2, "turn_id": 1, "name": "Maria Garcia", "age": 32},
        {"id": 3, "turn_id": 1, "name": "Carlos Lopez", "age": 28},
        {"id": 4, "turn_id": 1, "name": "Ana Martinez", "age": 55},
    ]


@pytest.fixture
def sample_diagnoses_data():
    return [
        {
            "id": 1,
            "code": "J06.9",
            "name": "Infección respiratoria aguda",
            "category": "Respiratorio",
        },
        {"id": 2, "code": "K29.7", "name": "Gastritis", "category": "Digestivo"},
        {
            "id": 3,
            "code": "M54.5",
            "name": "Dolor lumbar",
            "category": "Musculoesquelético",
        },
        {"id": 4, "code": "R10.1", "name": "Dolor abdominal", "category": "Digestivo"},
    ]


@pytest.fixture
def sample_patient_diagnoses():
    return [
        {"patient_id": 1, "diagnosis_id": 1},
        {"patient_id": 2, "diagnosis_id": 1},
        {"patient_id": 3, "diagnosis_id": 2},
        {"patient_id": 4, "diagnosis_id": 3},
    ]


@pytest.fixture
def sample_medications_data():
    return [
        {"id": 1, "name": "Paracetamol 500mg", "unit": "tabletas"},
        {"id": 2, "name": "Ambroxol", "unit": "jarabe"},
        {"id": 3, "name": "Omeprazol 20mg", "unit": "cápsulas"},
        {"id": 4, "name": "Ibuprofeno 400mg", "unit": "tabletas"},
    ]


@pytest.fixture
def sample_inventory_data():
    return [
        {
            "id": 1,
            "medication_id": 1,
            "clinic_id": 1,
            "stock": 100,
            "min_threshold": 20,
        },
        {"id": 2, "medication_id": 2, "clinic_id": 1, "stock": 5, "min_threshold": 10},
        {"id": 3, "medication_id": 3, "clinic_id": 1, "stock": 50, "min_threshold": 15},
        {"id": 4, "medication_id": 4, "clinic_id": 1, "stock": 0, "min_threshold": 20},
    ]


@pytest.fixture
def sample_inventory_log():
    return [
        {"inventory_id": 1, "turn_id": 1, "consumed": 15},
        {"inventory_id": 2, "turn_id": 1, "consumed": 3},
        {"inventory_id": 3, "turn_id": 1, "consumed": 8},
        {"inventory_id": 4, "turn_id": 1, "consumed": 10},
    ]


@pytest.fixture
def env_vars():
    original = os.environ.copy()
    os.environ["SUPABASE_PROJECT_REF"] = "test_project"
    os.environ["SUPABASE_ACCESS_TOKEN"] = "test_token"
    os.environ["FILESYSTEM_ROOT_PATH"] = "./workspace"
    os.environ["WEATHER_MCP_URL"] = "https://test.mcp.com"
    yield os.environ
    os.environ.clear()
    os.environ.update(original)
