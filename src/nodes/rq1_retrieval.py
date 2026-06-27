from src.graph.state import MessagesState
from src.nodes.rq1_agent import RQ1Agent
from src.core.llm import llm


async def rq1_agent(state: MessagesState) -> dict:
    agent = RQ1Agent(model=llm(temperature=0.0))

    claims_to_check = state.reformulator_claims if state.reformulator_claims else [state.claim]

    all_results = []
    for claim in claims_to_check:
        results = await agent.run(claim)
        all_results.extend(results)

    return {"rq1_results": all_results}
