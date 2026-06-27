from __future__ import annotations
from typing import Dict, List, Optional
import re

from pydantic import BaseModel, Field
from langchain.agents import create_agent
from langchain.agents.structured_output import ProviderStrategy
from langchain_core.messages import HumanMessage, SystemMessage

from src.mcp.models.extracted_entity import ExtractedEntity


class EntityExtractionResult(BaseModel):
    entities: List[ExtractedEntity] = Field(
        description="A list of the extracted real-world entities and their confidence scores.",
        default_factory=list
    )


class EntityExtractionChain:
    def __init__(self, model, domain_synonyms: Optional[Dict[str, str]] = None) -> None:
        self.llm = model
        self.domain_synonyms = domain_synonyms or {}
        
        self.instructions = SystemMessage(
            content=(
                "You are an entity extraction system."
                "Extract the most important real-world entities from the user's claim."
                "Rules:"
                "- Return only entities useful for knowledge graph lookup."
                "- Entities should be people, organizations, locations, diseases, products, technologies, or events."
                "- Do not return pronouns or filler words."
                "- Strictly follow the provided structured output schema."
            )
        )

    async def extract(self, claim: str, max_entities: int = 8) -> List[ExtractedEntity]:
        claim = " ".join(claim.split()).strip()
        if not claim:
            return []

        agent = create_agent(
            model=self.llm,
            tools=[],
            system_prompt=self.instructions,
            response_format=ProviderStrategy(EntityExtractionResult)
        )

        human_prompt = f"Claim: {claim}\n\nMaximum {max_entities} entities."
        
        result = await agent.ainvoke(
            {"messages": [HumanMessage(content=human_prompt)]}
        )

        structured_data: EntityExtractionResult = result.get("structured_response")
        
        if not structured_data or not structured_data.entities:
            candidates = []
        else:
            candidates = structured_data.entities

        lower = claim.lower()
        for needle, canonical in self.domain_synonyms.items():
            if needle and needle in lower:
                candidates.append(ExtractedEntity(text=canonical, score=0.80))

        # deduplicate and rank
        best: Dict[str, ExtractedEntity] = {}
        for c in candidates:
            # clean the text
            key = re.sub(r"[^a-z0-9]+", " ", c.text.lower()).strip()
            if not key:
                continue
            
            # keep highest score of entity
            if key not in best or c.score > best[key].score:
                best[key] = c

        ranked = sorted(best.values(), key=lambda x: x.score, reverse=True)

        return ranked[:max_entities]
