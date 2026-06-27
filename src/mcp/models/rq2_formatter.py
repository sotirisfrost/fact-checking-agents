from pydantic import BaseModel


class EDMOArticle(BaseModel):
    title: str
    summary: str
    analysis: str
    conclusion: str
