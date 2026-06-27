import numpy as np
import sqlite3
from src.mcp.retrievers.base_retriever import BaseFaissRetriever
from src.config.paths import DATA_ROOT
import faiss



INDEX_PATH = DATA_ROOT / "fever/fever_faiss.index"
DB_PATH = DATA_ROOT / "fever/fever_metadata.db"

class FeverRetriever(BaseFaissRetriever):
    def __init__(self):
        self.index = faiss.read_index(str(INDEX_PATH))
        self.db = DB_PATH

    def search(self,query_embedding: np.ndarray, k: int) -> list[dict]:
        results = []
        normalized_embedding = self.normalize_vector(query_embedding)
        distances, ids = self.index.search(normalized_embedding, k)
        with sqlite3.connect(self.db) as conn:
            cursor = conn.cursor()
            for (distance, idx) in zip(distances[0], ids[0]):
                cursor.execute("SELECT claim, verdict, source_dataset FROM fever_metadata WHERE id = ? ", (int(idx),))
                row = cursor.fetchone()
                results.append({
                    "claim": row[0],
                    "verdict": row[1],
                    "similarity_score": distance,
                    "source_dataset": row[2],
                })
        return results