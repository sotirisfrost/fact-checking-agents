from pydantic import BaseModel
from typing import List

from src.mcp.models.rq1_data import FactCheckAnnotation
from src.mcp.models.rq2_data import RQ2Verdict
from src.mcp.models.rq2_formatter import EDMOArticle


class MessagesState(BaseModel):
    claim: str
    rq1_results: List[FactCheckAnnotation]
    rq2_results: RQ2Verdict = None
    formatter_results : EDMOArticle = None
    reformulator_claims: List[str] = []

class OrchestratorState(BaseModel):
    raw_input: str
    claims: List[str] = []