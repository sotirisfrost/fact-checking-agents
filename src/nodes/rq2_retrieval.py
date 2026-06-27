from src.graph.state import MessagesState
from src.nodes.rq2_agent import Rq2Agent


async def rq2_agent(state: MessagesState) -> dict:
    urls = [r.url for r in state.rq1_results if r.url]

    agent = Rq2Agent()
    verdict = await agent.run(claim=state.claim, urls=urls)

    return {"rq2_results": verdict}
