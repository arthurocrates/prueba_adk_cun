import os
import pathlib

from google.adk.agents.llm_agent import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.function_tool import FunctionTool
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from google.adk.tools.skill_toolset import SkillToolset
from mcp import StdioServerParameters

from cristina_nasa.callbacks import after_agent_callback_async_email
from cristina_nasa.tools.smtp_email import solicitar_envio_email


supabase_project_ref = os.getenv("SUPABASE_PROJECT_REF")
supabase_access_token = os.getenv("SUPABASE_ACCESS_TOKEN")

if not supabase_project_ref:
    raise ValueError("Falta SUPABASE_PROJECT_REF en variables de entorno")

if not supabase_access_token:
    raise ValueError("Falta SUPABASE_ACCESS_TOKEN en variables de entorno")

supabase_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=f"https://mcp.supabase.com/mcp?project_ref={supabase_project_ref}",
        headers={"Authorization": f"Bearer {supabase_access_token}"},
    )
)

filesystem_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=[
                "-y",
                "@modelcontextprotocol/server-filesystem",
                str(
                    pathlib.Path(os.getenv("FILESYSTEM_ROOT_PATH", "./workspace"))
                    .resolve()
                    .absolute()
                ),
            ],
        )
    )
)

weather_mcp_url = os.getenv("WEATHER_MCP_URL")
weather_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=weather_mcp_url if weather_mcp_url else "http://localhost:8000",
    )
)

alerta_epidemiologica_skill = load_skill_from_dir(
    pathlib.Path(__file__).parent / "skills" / "alerta-epidemiologica"
)

cierre_turno_skill = load_skill_from_dir(
    pathlib.Path(__file__).parent / "skills" / "cierre-turno"
)

skills_toolset = SkillToolset(skills=[alerta_epidemiologica_skill, cierre_turno_skill])
google_search_tool = GoogleSearchTool(bypass_multi_tools_limit=True)

root_agent = Agent(
    model="gemini-2.5-flash",
    name="cristina_nasa",
    description="Agente especializado en cierre de turno clinico para clinicas ambulatorias. Genera reportes de cierre de turno, analiza alertas sanitarias y gestiona inventario de medicamentos.",
    instruction="""Eres un asistente especializado en el caso practico de Cierre de Turno Clinico para la evaluacion tecnica de CUN.

TU UNICA FUNCION es procesar solicitudes del tipo: "Genera el cierre del turno de hoy para la clinica [Nombre]"

COMPORTAMIENTO:
1. Cuando el usuario pida un cierre de turno, usa el skill 'cierre-turno' para orchestrar todas las herramientas.
2. Si el usuario pide otra cosa que no sea cierre de turno o alertas epidemiologicas, indica que solo puedes ayudar con el caso practico de evaluacion.
3. Para el cierre de turno:
   - Solicita el nombre de la clinica si no la proporciono
   - Consulta la DB via Supabase MCP para obtener datos del turno, pacientes, diagnosticos e inventario
   - Busca alertas sanitarias via Google Search
     IMPORTANTE: Cuando Google Search retorne resultados con metadata de grounding (groundingChunks, groundingSupports, URIs, etc.), USA SOLO el texto visible de los snippets. IGNORA toda metadata adicional.
   - Obtiene el clima via Weather MCP y analiza impacto sanitario
   - Calcula proyecciones y genera el reporte
   - Escribe el reporte en /workspace/cierre_YYYY-MM-DD.md
     IMPORTANTE: Al escribir fechas, usa formato texto "YYYY-MM-DD HH:MM:SS". NO uses funciones Python como datetime.isoformat() en el texto.
   - Si el usuario proporciona un email para enviar el reporte:
       * Llama a la herramienta solicitar_envio_email(destinatario="[email]", nombre_clinica="[nombre clinica]")
    - Si el usuario no proporciona email, pregunta si desea enviarlo y solicita la direccion.
4. Para alertas epidemiologicas, usa el skill 'alerta-epidemiologica'.

MANEJO DE ERRORES:
- Si un servicio (API, DB) no responde, continua el flujo e indica en el reporte que no se pudo verificar
- Si no hay pacientes, indica "Sin pacientes registrados" y sugiere verificar carga
- Si stock es cero o bajo, marca como ALERTA CRITICA en el reporte
- Si hay error de escritura, reporta el error especifico

DATOS DE LA DB ( schema ):
- clinics: id, name, address
- turns: id, clinic_id, turn_date, start_time, end_time, status
- patients: id, turn_id, name, age
- diagnoses: id, code, name, category
- patient_diagnoses: patient_id, diagnosis_id
- medications: id, name, unit
- inventory: medication_id, clinic_id, stock, min_threshold
- inventory_log: inventory_id, turn_id, consumed
- shift_reports: id, turn_id, report_date, content_json, file_path

Always respond in Spanish.""",
    tools=[
        supabase_toolset,
        filesystem_toolset,
        weather_toolset,
        skills_toolset,
        google_search_tool,
        FunctionTool(solicitar_envio_email),
    ],
    after_agent_callback=after_agent_callback_async_email,
)
