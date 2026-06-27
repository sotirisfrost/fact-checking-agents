import os 


def mcp_token_validation(token: str | None):
    expected_token = os.getenv("MCP_API_TOKEN")
    if expected_token is None:
        raise ValueError("MCP_API_TOKEN environment variable is not set.")
    if token != expected_token:
        raise ValueError("Invalid authentication token.")
    
    return token == expected_token
