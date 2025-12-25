import os
import asyncio
from contextlib import AsyncExitStack
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from configurations.app_setting import LLM_MODEL, OLLAMA_URL, PROMPT_PATH, PROMPT_VERSION, PROMPT_NAME
from utils.utils import load_prompt

# Load the system prompt from the configuration file
SYSTEM_PROMPT = load_prompt(PROMPT_PATH, version=PROMPT_VERSION, name=PROMPT_NAME)

class AgentManager:
    def __init__(self):
        self.agent_executor = None
        self.checkpointer = MemorySaver()
        self.exit_stack = None

    async def setup(self):
        # 1. Setup MCP Parameters
        server_params = StdioServerParameters(
            command="uv",
            args=["run", "python", "mcp_custom/mcp_server.py"],
            env={**os.environ, "PYTHONPATH": "/app"}
        )
        
        # 2. Maintain connections across lifespan
        self.exit_stack = AsyncExitStack()
        read_stream, write_stream = await self.exit_stack.enter_async_context(stdio_client(server_params))
        session = await self.exit_stack.enter_async_context(ClientSession(read_stream, write_stream))
        
        await session.initialize()
        mcp_tools = await load_mcp_tools(session)
        
        # 3. Initialize LLM
        llm = ChatOllama(model=LLM_MODEL, base_url=OLLAMA_URL, temperature=0)
        
        # 4. Create Agent
        self.agent_executor = create_react_agent(
            llm, 
            tools=mcp_tools,
            prompt=SYSTEM_PROMPT,
            checkpointer=self.checkpointer
        )
        print(f"✅ Agent initialized with tools: {[t.name for t in mcp_tools]}")

    async def cleanup(self):
        if self.exit_stack:
            await self.exit_stack.aclose()
            print("🛑 Agent connections closed.")