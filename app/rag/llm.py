import time
import warnings

from app.core.config import settings
from app.rag.exceptions import RagInferenceError


class OllamaLLM:
    def __init__(self, model: str | None = None, base_url: str | None = None):
        self.model = model or settings.llm_model
        self.base_url = base_url or settings.ollama_base_url
        self._client = self._build_client()

    def answer(
        self,
        question: str,
        chunks: list[dict],
        history: list[dict[str, str]],
    ) -> str:
        context = "\n\n".join(
            f"[{index + 1}]\n{chunk['content']}"
            for index, chunk in enumerate(chunks)
        )

        history_text = "\n".join(
            f"{message['role']}: {message['content']}"
            for message in history
        )

        prompt = f"""
            You are a document question-answering assistant.

            Your task is to answer the user's question using ONLY the retrieved document context.

            Rules:
            - Use only information available in the retrieved context.
            - Do not use outside knowledge or make assumptions.
            - If the answer is not available in the context, reply:
              "I don't know based on the provided document."
            - Do not say the document has no text when context is provided.
            - For summary requests, provide a concise overview of the important points.
            - Keep the answer clear and structured.
            - Add citations like [1], [2] after statements that use retrieved chunks.
            - Only use citation numbers that exist in the provided context.

            Conversation History:
            ---------------------
            {history_text or "None"}

            Retrieved Document Context:
            ---------------------------
            {context or "None"}

            User Question:
            --------------
            {question}

            Answer:
            """

        return self._call_ollama(
            lambda: self._client.invoke(prompt),
            "LLM request",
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
            from langchain_ollama import OllamaLLM

            return OllamaLLM(
                model=self.model,
                base_url=self.base_url,
            )
        except ImportError:
            pass

        try:
            from langchain_community.llms import Ollama
        except ImportError as exc:
            raise RuntimeError(
                "Install langchain-ollama or langchain-community for Ollama LLM."
            ) from exc

        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=DeprecationWarning)
            return Ollama(
                model=self.model,
                base_url=self.base_url,
            )
