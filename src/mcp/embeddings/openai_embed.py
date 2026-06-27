from openai import OpenAI
from dotenv import load_dotenv
import os


class OpenAIEmbedder:
    def __init__(self):
        load_dotenv()
        self.key = os.getenv("OPENAI_API_KEY")
        self.client = OpenAI(api_key=self.key)

    def openai_embed_text(self,embedding_text):
        try:
            response = self.client.embeddings.create(
                input=embedding_text,
                model="text-embedding-3-small"
            )
            return response.data[0].embedding
        except Exception as e:
            raise RuntimeError(f"Embedding failed: {e}")


