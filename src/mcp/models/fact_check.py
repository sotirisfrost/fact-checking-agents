from typing import Optional

from pydantic import BaseModel

class FactCheck(BaseModel):
    claim: str
    verdict: str
    similarity_score: float
    source_dataset: str
    url: Optional[str] = None