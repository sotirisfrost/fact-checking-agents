import numpy as np
import faiss
from abc import ABC, abstractmethod
class BaseFaissRetriever(ABC):

    @abstractmethod
    def search(self,query_embedding: np.ndarray, k: int) -> list[dict]:
        pass

    def normalize_vector(self, query_embedding: np.ndarray) -> np.ndarray:
        faiss.normalize_L2(query_embedding)
        return query_embedding