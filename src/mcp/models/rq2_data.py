from pydantic import BaseModel
from typing import List

from src.mcp.models.rq1_data import FactCheckAnnotation


class Reformulator(BaseModel):
    subclaims: List[str]

class SubClaimResults(BaseModel):
    subclaim: str
    annotations: List[FactCheckAnnotation]


class RQ2Verdict(BaseModel):
    verdict: str
    explanation: str
    sources: List[str]