from langchain.agents.structured_output import ProviderStrategy

from src.mcp.client import load_mcp_tools
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage, SystemMessage
from src.mcp.models.rq1_data import RQ1Input, FactCheckAnnotation, RQ1Annotations


class RQ1Agent:
    def __init__(self, model):
        self.llm = model
        self.instructions = SystemMessage(
            content=(
                "You are an AI agent with access to MCP tools. "
                "For this task you must only access the get_fact_checks tool exactly once. "
                "The tool will return a list of fact checks. You must produce exactly one annotation for each fact check returned by the tool. "
                "Do not drop, merge, summarize or filter any fact checks. Do not return a subset. "
                "You will inspect the retrieved fact checks and decide whether the given claim is addressed, providing justification. "
                "Finally, construct the output strictly according to the provided structured output schema. "
                "The attributes (claim, verdict, similarity_score, source_dataset, url) "
                "must be copied verbatim from each retrieved fact check. "
                "The number of annotations must exactly match the number of fact checks returned by the tool."
            )
        )

    async def run(self, claim: str) -> list[FactCheckAnnotation]:
        all_tools = await load_mcp_tools()
        tools = [t for t in all_tools if t.name == "get_fact_checks"]
        agent = create_agent(
            model=self.llm,
            tools=tools,
            system_prompt=self.instructions,
            response_format=ProviderStrategy(RQ1Annotations)
        )

        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=claim)]}
        )
        print(result["structured_response"].annotations)
        filtered_annotations = self._filter_annotations(annotations=result["structured_response"].annotations)
        print(filtered_annotations)
        return filtered_annotations

    def _filter_annotations(self, annotations: list[FactCheckAnnotation], min_similarity: float = 0.55) -> list[
        FactCheckAnnotation]:
        return [
            annotation for annotation in annotations
            if annotation.similarity_score >= min_similarity and annotation.addresses_claim
        ]
