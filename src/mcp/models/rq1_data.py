from pydantic import BaseModel
from typing import List, Optional


class RQ1Input(BaseModel):
    claim : str
    top_k : int = 10

class FactCheckAnnotation(BaseModel):
    claim : str
    verdict : str
    similarity_score : float
    source_dataset : str
    url: Optional[str] = None
    addresses_claim : bool
    justification : str

class RQ1Annotations(BaseModel):
    annotations : List[FactCheckAnnotation]

