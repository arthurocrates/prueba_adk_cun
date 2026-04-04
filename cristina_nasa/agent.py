import os
import pathlib

from google.adk.agents.llm_agent import Agent
from google.adk.skills import load_skill_from_dir
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from google.adk.tools.skill_toolset import SkillToolset
from google.adk.tools.function_tool import FunctionTool
from mcp import StdioServerParameters

from cristina_nasa.tools import enviar_correo_smtp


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
                os.getenv("FILESYSTEM_ROOT_PATH"),
            ],
        )
    )
)

weather_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=os.getenv("WEATHER_MCP_URL"),
    )
)

alerta_epidemiologica_skill = load_skill_from_dir(
    pathlib.Path(__file__).parent / "skills" / "alerta-epidemiologica"
)

skills_toolset = SkillToolset(skills=[alerta_epidemiologica_skill])
google_search_tool = GoogleSearchTool(bypass_multi_tools_limit=True)
email_tool = FunctionTool(enviar_correo_smtp)

root_agent = Agent(
    model="gemini-2.5-flash",
    name="agent_name",
    description="A helpful assistant for user questions.",
    instruction="Answer user questions to the best of your knowledge",
    tools=[
        supabase_toolset,
        filesystem_toolset,
        weather_toolset,
        skills_toolset,
        google_search_tool,
        email_tool,
    ],
)
