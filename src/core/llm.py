
from langchain_openai import ChatOpenAI
from src.core.settings import settings


def llm(temperature: float = 0.0,model: str | None = None ,max_tokens: int = 3000):

    model_name = model or settings.LLM_MODEL
    if not model_name:

        raise ValueError("LLm is not defined")

    return ChatOpenAI(model = model_name ,temperature=temperature,max_tokens=max_tokens,timeout=30)
