import asyncio
from src.nodes.rq1_agent import RQ1Agent


async def test_rq1_agent():
    agent = RQ1Agent(model = "gpt-4.1-mini")
    await agent.run("Trump wants to take greenland.")

if __name__ == '__main__':
    asyncio.run(test_rq1_agent())

