from typing import Optional

from pydantic import BaseModel

class LangSearchResult(BaseModel):
    url : str
    date_published : Optional[str] = None
    article_name : str
    article_summary : str