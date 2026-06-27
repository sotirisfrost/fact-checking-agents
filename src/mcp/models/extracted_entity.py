from pydantic import BaseModel

class ExtractedEntity(BaseModel):
    text: str
    score: float