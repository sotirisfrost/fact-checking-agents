import os
import httpx
from dotenv import load_dotenv
load_dotenv()

async def execute_web_search(search_query : str , num_results : int):
    """
    info: https://docs.langsearch.com/use-cases/using-langsearch-in-langchain
    """
    api_key = os.getenv('LANGSEARCH_API_KEY')
    endpoint = os.getenv('LANGSEARCH_WEBSEARCH_URL')

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "query": search_query,
        "freshness": "noLimit",
        "summary": True,
        "count": num_results,
    }
    async with httpx.AsyncClient(timeout = 30) as client:
        response = await client.post(endpoint, headers=headers, json = data)
    if response.status_code == 200:
        json_response = response.json()["data"]
        return json_response
    else:
        return []

