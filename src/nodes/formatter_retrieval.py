from src.graph.state import MessagesState
from src.nodes.formatter import RQ2FormatterAgent
from src.core.llm import llm


async def rq2_formatter_agent(state: MessagesState) -> dict:
    agent = RQ2FormatterAgent(model=llm(temperature=0.0))

    reasoning = await agent.run(reasoning_output=state.rq2_results)

    return {"formatter_results": reasoning}
