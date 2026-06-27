import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()
def create_mcp_client() -> MultiServerMCPClient:
    """
    Create and configure an instance of MultiServerMCPClient for MCP client connections and return it.
    """
    client  = MultiServerMCPClient(
        {
            "fact-checking-agents":{
                "transport": "http",
                "url": os.getenv("MCP_SERVER_URL"),
                "headers":{
                    "Authorization": f"Bearer {os.getenv('MCP_API_TOKEN')}"
                }
            }
        }
    )
    return client

async def load_mcp_tools():
    """
    Loads MCP tools as Langchain-compatible tools and returns them.
    """
    client = create_mcp_client()
    tools = await client.get_tools()
    return tools
