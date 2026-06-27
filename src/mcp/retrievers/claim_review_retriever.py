import sqlite3
import faiss
import numpy as np
from src.mcp.retrievers.base_retriever import BaseFaissRetriever
from src.config.paths import DATA_ROOT



INDEX_PATH = DATA_ROOT / "claim_review/claim_review_faiss.index"
DB_PATH = DATA_ROOT / "claim_review/claim_review_metadata.db"


class ClaimReviewRetriever(BaseFaissRetriever):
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
                cursor.execute("SELECT claim, verdict, source_dataset, URL FROM claim_review_metadata WHERE id = ? ", (int(idx),))
                row = cursor.fetchone()
                results.append({
                    "claim": row[0],
                    "verdict": row[1],
                    "similarity_score": distance,
                    "source_dataset": row[2],
                    "url": row[3],
                })
        return results


