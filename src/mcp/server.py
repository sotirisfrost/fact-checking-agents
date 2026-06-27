from typing import List
from mcp.server.fastmcp import FastMCP
import numpy as np
from fastmcp.server.middleware import Middleware, MiddlewareContext
from src.mcp import graph_tools
from src.mcp.embeddings.openai_embed import OpenAIEmbedder
from src.mcp.models.fact_check import FactCheck
from src.mcp.models.graph_result import GraphResult
from src.mcp.models.langsearch_result import LangSearchResult
from src.mcp.retrievers.claim_review_retriever import ClaimReviewRetriever
from src.mcp.retrievers.edmo_retriever import EdmoRetriever
from src.mcp.retrievers.fever_retriever import FeverRetriever
from src.mcp.chains.entity_extraction import EntityExtractionChain
from src.mcp.auth import mcp_token_validation
from src.mcp.retrievers.langsearch_retrieval import execute_web_search
import trafilatura


class AuthMiddleware(Middleware):
    async def on_request(self, context: MiddlewareContext, call_next):
        headers = getattr(context, "headers", {}) or {}
        auth_header = headers.get("authorization")

        token = None
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.removeprefix("Bearer ").strip()

        mcp_token_validation(token)
        return await call_next(context)



mcp = FastMCP("fact-checking-agents")
# mcp.add_middleware(AuthMiddleware())
graph_tools.register_claimskg_tools(mcp)

@mcp.tool()
async def get_fact_checks(query: str) -> List[FactCheck]:
    """
    Queries FAISS indexes for a given query string.
    Retrieves top_k sources per dataset.
    Returns a list of dictionaries where each dictionary is an item from the FAISS index
    """
    top_k = 3
    embedding_vector = OpenAIEmbedder().openai_embed_text(query)
    embedding_vector = np.array(embedding_vector, dtype="float32").reshape(1, -1)
    claim_review_results = ClaimReviewRetriever().search(query_embedding=embedding_vector, k=top_k)
    edmo_results = EdmoRetriever().search(query_embedding=embedding_vector, k=top_k)
    fever_results = FeverRetriever().search(query_embedding=embedding_vector, k=top_k)
    faiss_results = (
            claim_review_results
            + edmo_results
            + fever_results
    )
    print(f"[MCP] k={top_k}, datasets=3, total={len(faiss_results)}")
    sorted_faiss_results = sorted(
        faiss_results,
        key = lambda x: x["similarity_score"],
        reverse = True,
    )
    return [
        FactCheck(
            claim = item["claim"],
            verdict = item["verdict"],
            similarity_score = item["similarity_score"],
            source_dataset = item["source_dataset"],
            url = item.get("url"),
        )
        for item in sorted_faiss_results
    ]

@mcp.tool()
async def query_knowledge_graph(entity: str, k: int = 5, predicate: str = "mentioned_in") -> List[GraphResult]:
    claims = await graph_tools.search_claimskg_claims_core(entity, k)
    return [
        GraphResult(
            subject=entity,
            predicate=predicate,
            object=c.text,
            confidence=0.8,
        )
        for c in claims
    ]


@mcp.tool()
async def get_entity_relations(entity: str, k: int = 5, predicate: str = "mentioned_in") -> List[GraphResult]:
    return await query_knowledge_graph(entity, k, predicate)


@mcp.tool()
async def get_evidence_triplets(claim_keywords: str, k: int = 10) -> List[GraphResult]:
    """
    Returns evidence triples derived from ClaimsKG matches keywords (claim_uri, has_text, claim_text)
    """
    claims = await graph_tools.search_claimskg_claims_core(claim_keywords, k)

    return [
        GraphResult(
            subject=c.claim_uri,
            predicate="has_text",
            object=c.text,
            confidence=0.8,
        )
        for c in claims
    ]

@mcp.tool()
async def langsearch_web_search(query : str, count : int = 5) -> List[LangSearchResult]:
    """
    Perform web search using LangSearch Web Search API.

    Parameters:
    - query: Search query
    - count: Number of search results to return

    Returns:
    - Detailed information of search results, including web page title, web page URL, web page content, web page publication time, etc.
    """
    search_results = await execute_web_search(query,count)

    retrieved_webpages = search_results.get("webPages", {}).get("value", [])
    return [
        LangSearchResult(
            url = webpage["url"],
            date_published = webpage.get("datePublished"),
            article_name = webpage["name"],
            article_summary = webpage["summary"][:2000],
        )
        for webpage in retrieved_webpages
    ]

@mcp.tool()
async def crawl_url(url: str) -> str:

    if not url:
        return ""
    downloaded = trafilatura.fetch_url(url)
    if not downloaded:
        return ""
    text = trafilatura.extract(downloaded)
    return text or ""


if __name__ == "__main__":
    mcp.run(transport="streamable-http") # transport ="streamable-http" for containerization
