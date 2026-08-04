import time
import warnings

from app.core.config import settings
from app.rag.exceptions import RagInferenceError


class OllamaEmbeddingClient:
    def __init__(self, model: str | None = None, base_url: str | None = None):
        self.model = model or settings.embedding_model
        self.base_url = base_url or settings.ollama_base_url
        self._client = self._build_client()

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return self._call_ollama(
            lambda: self._client.embed_documents(texts),
            "embedding request",
        )

    def embed_query(self, text: str) -> list[float]:
        return self._call_ollama(
            lambda: self._client.embed_query(text),
            "embedding request",
        )

    def _call_ollama(self, operation, label: str):
        last_error: Exception | None = None

        for attempt in range(4):
            try:
                return operation()
            except Exception as exc:
                last_error = exc
                if attempt < 3:
                    time.sleep(2)

        raise RagInferenceError(
            f"Ollama {label} failed at {self.base_url}: {last_error}"
        ) from last_error

    def _build_client(self):
        try:
            from langchain_ollama import OllamaEmbeddings

            return OllamaEmbeddings(
                model=self.model,
                base_url=self.base_url,
            )
        except ImportError:
            pass

        try:
            from langchain_community.embeddings import OllamaEmbeddings
        except ImportError as exc:
            raise RuntimeError(
                "Install langchain-ollama or langchain-community for Ollama embeddings."
            ) from exc

        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=DeprecationWarning)
            return OllamaEmbeddings(
                model=self.model,
                base_url=self.base_url,
            )
