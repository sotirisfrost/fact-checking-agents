from pydantic import BaseModel

class GraphResult(BaseModel):
    subject: str
    predicate: str
    object: str
    confidence: float