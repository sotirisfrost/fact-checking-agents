from langchain_core.messages import SystemMessage, HumanMessage
from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from src.core.llm import llm
from src.mcp.client import load_mcp_tools
from src.mcp.models.rq2_data import RQ2Verdict


class Rq2Agent:
    def __init__(self):
        self.model = llm(temperature=0.0)
        self.instructions = SystemMessage(content=("""
            You are a fact-checking agent. You are given a claim and a list of URLs from relevant sources.
            Your job is to:
            1. Use the crawl_url tool to fetch the content of the provided URLs.
            2. Analyse the crawled content carefully.
            3. Use the query_knowledge_graph, get_entity_relations, get_evidence_triplets tools exactly in that order for accessing ClaimsKG repository.
            4. Decide whether the claim is TRUE, FALSE, or UNVERIFIABLE based solely on the crawled evidence, if the crawled evidence do not sufficiently answer the user's claim, use langsearch_web_search tool for your own web search.
            5. Write a clear explanation justifying your verdict.

            Rules:
            - Only use the provided URLs. Do not crawl other pages, unless necessary.
            - Only use the crawled evidence. Do not rely on prior knowledge.
            - If the evidence is insufficient to make a determination, return UNVERIFIABLE.
            - Be concise and factual in your explanation, while also providing citations when available.
        """))

    async def run(self, claim: str, urls: list[str]) -> RQ2Verdict:
        tools = await load_mcp_tools()
        agent = create_agent(
            model=self.model,
            tools=tools,
            system_prompt=self.instructions,
            response_format=ProviderStrategy(RQ2Verdict)
        )

        urls_text = "\n".join(f"- {url}" for url in urls)
        result = await agent.ainvoke({
            "messages": [HumanMessage(content=f"Claim: {claim}\n\nURLs to crawl:\n{urls_text}")]
        })

        return result["structured_response"]
