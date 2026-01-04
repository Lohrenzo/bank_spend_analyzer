import faiss
import os
import json
import numpy as np
from dotenv import load_dotenv

load_dotenv()

DATA_PATH = os.getenv("DATA_PATH")


class UserVectorStore:
    def __init__(self, user_id: int, dim: int = 3072):
        self.user_id = user_id
        self.base_path = f"{DATA_PATH}/user_{user_id}"
        os.makedirs(self.base_path, exist_ok=True)

        self.index_path = f"{self.base_path}/faiss.index"
        self.meta_path = f"{self.base_path}/metadata.json"

        self.index = (
            faiss.read_index(self.index_path)
            if os.path.exists(self.index_path)
            else faiss.IndexFlatL2(dim)
        )

        self.metadata = (
            json.load(open(self.meta_path)) if os.path.exists(self.meta_path) else []
        )

    def add(self, embeddings, metadatas):
        self.index.add(np.array(embeddings).astype("float32"))
        self.metadata.extend(metadatas)
        self._save()

    def search(self, embedding, k=5):
        D, I = self.index.search(np.array([embedding]).astype("float32"), k)
        return [self.metadata[i] for i in I[0]]

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        json.dump(self.metadata, open(self.meta_path, "w"))
