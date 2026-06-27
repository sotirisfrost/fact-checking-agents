from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import HumanMessage, SystemMessage

from src.mcp.models.rq2_data import RQ2Verdict
from src.mcp.models.rq2_formatter import EDMOArticle


class RQ2FormatterAgent:
    def __init__(self, model):
        self.llm = model
        self.instructions = SystemMessage(
            content=(
                "You are a Writer Agent that formats fact-checking reasoning into an EDMO-style article. "
                "Your output must strictly follow the structured output schema. "
                "Write clearly, formally, and concisely. "
                "The article must contain exactly these sections: Title, Summary, Analysis, Conclusion. "
                "Do not include markdown headings, bullet points, JSON, or extra sections. "
                "If the input reasoning is incomplete or missing, still produce a valid placeholder EDMO-style article "
                "based only on the provided input, without inventing unsupported factual details."
            )
        )

    async def run(self, reasoning_output: RQ2Verdict) -> EDMOArticle:
        agent = create_agent(
            model=self.llm,
            tools=[],
            system_prompt=self.instructions,
            response_format=ProviderStrategy(EDMOArticle),
        )

        if(
            reasoning_output is None or
            not reasoning_output.verdict or
            not reasoning_output.explanation
        ):
            input_text = (
                "No reasoning output has been provided. "
                "Create a neutral EDMO-style article template."
            )
        else:
            input_text = f"""
                Verdict: {reasoning_output.verdict}
    
                Explanation:
                {reasoning_output.explanation}
            """


        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=input_text)]}
        )

        return result["structured_response"]
