from __future__ import annotations
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

import httpx


CLAIMSKG_SPARQL_ENDPOINT = "https://data.gesis.org/claimskg/sparql"


class ClaimsKGClaim(BaseModel):
    claim_uri: str
    text: str
    date_published: Optional[str] = None
    review_url: Optional[str] = None
    rating: Optional[str] = None
    author: Optional[str] = None
    headline: Optional[str] = None


async def _sparql_select(query: str) -> Dict[str, Any]:
    headers = {"Accept": "application/sparql-results+json"}
    data = {"query": query}

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            r = await client.post(CLAIMSKG_SPARQL_ENDPOINT, data=data, headers=headers)
            r.raise_for_status()
            return r.json()
        except httpx.ReadTimeout:
            print("Warning: ClaimsKG SPARQL endpoint timed out.")
            return {"results": {"bindings": []}}
        except httpx.HTTPError as e:
            print(f"Warning: ClaimsKG HTTP error occurred: {e}")
            return {"results": {"bindings": []}}


async def search_claimskg_claims_core(keyword: str | List[str], k: int = 10) -> List[ClaimsKGClaim]:
    """
    If keyword is string -> return claims whose text contains keyword
    If keyword is list of strings -> returns claims whose text contains all keywords
    """
    if isinstance(keyword, list):
        keywords = [" ".join(x.split()).strip() for x in keyword if x and x.strip()]
    else:
        keywords = [" ".join(keyword.split()).strip()] if keyword and keyword.strip() else []

    if not keywords:
        return []

    def esc(s: str) -> str:
        return s.replace("\\", "\\\\").replace('"', '\\"')

    contains_parts = [
        f'CONTAINS(LCASE(STR(?text)), LCASE("{esc(w)}"))'
        for w in keywords
    ]
    filter_expr = " && ".join(contains_parts)

    sparql = f"""
        PREFIX schema: <http://schema.org/>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

        SELECT ?claim ?text ?date ?reviewurl ?ratingName ?authorName ?headline WHERE {{
          ?claim a schema:CreativeWork ;
                 schema:text ?text .
          
          FILTER({filter_expr})

          OPTIONAL {{ ?claim schema:datePublished ?date . }}
          OPTIONAL {{ ?claim schema:author [ schema:name ?authorName ] . }}
          
          OPTIONAL {{
            ?claimReview schema:itemReviewed ?claim ;
                         schema:url ?reviewurl .
            OPTIONAL {{ ?claimReview schema:reviewRating [ schema:alternateName ?ratingName ] . }}
            OPTIONAL {{ ?claimReview schema:headline ?headline . }}
          }}
        }}
        LIMIT {int(k)}
    """

    results = await _sparql_select(sparql)
    bindings = results.get("results", {}).get("bindings", [])

    out: List[ClaimsKGClaim] = []
    for b in bindings:
        out.append(
            ClaimsKGClaim(
                claim_uri=b["claim"]["value"],
                text=b["text"]["value"],
                date_published=b.get("date", {}).get("value"),
                review_url=b.get("reviewurl", {}).get("value"),
                rating=b.get("ratingName", {}).get("value"),
                author=b.get("authorName", {}).get("value"),
                headline=b.get("headline", {}).get("value"),
            )
        )
    return out


def register_claimskg_tools(mcp) -> None:
    @mcp.tool()
    async def search_claimskg_claims(keyword: str, k: int = 10) -> List[ClaimsKGClaim]:
        """
        MCP tool wrapper around the core ClaimsKG search
        """
        return await search_claimskg_claims_core(keyword, k)
