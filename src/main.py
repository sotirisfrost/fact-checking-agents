import asyncio
from src.nodes.orchestrator import orchestrator
from src.graph.graph import graph
from src.graph.state import MessagesState, OrchestratorState


async def run(raw_input: str):
    orch_state = OrchestratorState(raw_input=raw_input)
    claims = orchestrator(orch_state)["claim"]

    results = []
    for claim in claims:
        state = MessagesState(claim=claim, rq1_results=[])
        result = await graph.ainvoke(state)
        results.append(result)

    for result in results:
        print(result)
    return results


if __name__ == "__main__":
    user_input = input("Enter claim(s): ")
    asyncio.run(run(user_input))
