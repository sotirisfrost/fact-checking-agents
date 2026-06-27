import asyncio
import trafilatura
from src.nodes.rq2_agent import Rq2Agent
from src.mcp.models.rq1_data import FactCheckAnnotation


async def test_rq2_agent():
    claim = "Donald Trump wants to take Greenland."

    # Sample data matching the exact return type of RQ1 agent
    rq1_results = [
        FactCheckAnnotation(
            claim="Trump wants to acquire Greenland",
            verdict="True",
            similarity_score=0.91,
            source_dataset="ClaimReview",
            url="nytimes.com",
            addresses_claim=True,
            justification="Directly discusses Trump's statements on Greenland acquisition."
        ),
        FactCheckAnnotation(
            claim="Trump has talked about acquiring Greenland for years",
            verdict="True",
            similarity_score=0.87,
            source_dataset="ClaimReview",
            url="https://en.wikipedia.org/wiki/Donald_Trump",
            addresses_claim=True,
            justification="PolitiFact review of Trump's Greenland claims."
        ),
    ]

    urls = [r.url for r in rq1_results if r.url]

    print("\n crawl")
    for url in urls:
        downloaded = trafilatura.fetch_url(url)
        text = trafilatura.extract(downloaded) if downloaded else None
        print(f"URL: {url}")
        print(f"Content: {text[:300] if text else 'EMPTY'}\n")


    agent = Rq2Agent()
    verdict = await agent.run(claim=claim, urls=urls)

    print(f"Verdict:     {verdict.verdict}")
    print(f"Explanation: {verdict.explanation}")
    print(f"Sources:     {verdict.sources}")


if __name__ == "__main__":
    asyncio.run(test_rq2_agent())
