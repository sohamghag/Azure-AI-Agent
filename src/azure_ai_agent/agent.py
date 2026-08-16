import os 
from dotenv import load_dotenv
from semantic_kernel import Kernel
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.connectors.mcp import MCPStdioPlugin


load_dotenv()

async def create_agent():
    # Kernel Object
    kernel = Kernel() 

    # AI Service
    ai_service = AzureChatCompletion(
    deployment_name="gpt-4o",
    endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_key=os.getenv("API_KEY"),
    api_version="2024-12-01-preview"
    )

    # Binding AI Service with the kernel object

    kernel.add_service(ai_service)

    # Create MCP Plugin
    expense_plugin = MCPStdioPlugin(
        name="Expense",
        description="Expense management tools",
        command="uv",
        args=[
            "run",
            "--project",
            r"D:\mcp-server\Expense_MCP_Server",
            "python",
            r"D:\mcp-server\Expense_MCP_Server\src\expense_mcp_server\main.py"
        ]
    )

    # Connecting with the MCP Server
    await expense_plugin.connect()

    # Adding Plugin with semantic kernel
    kernel.add_plugin(
    expense_plugin,
    plugin_name="Expense"
    )

    # Chat Completion Agent --> Capability of chat completion + follows the instructions + has access to the tools 
    agent = ChatCompletionAgent(
            kernel=kernel,
            name="ExpenseAssistant",
            instructions="""
            You are an expense management assistant.

            You can help users understand and manage their expenses.

            Use the available expense tools whenever the user asks
            about actual transaction data.

            Do not invent transaction information.
            """,
        )

    return agent,expense_plugin
