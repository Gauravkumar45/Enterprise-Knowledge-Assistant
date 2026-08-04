from app.rag.conversation_memory import conversation_memory
from app.rag.hybrid_retriever import HybridRetriever
from app.rag.llm import OllamaLLM
from rapidfuzz import fuzz

class QAService:
    def __init__(
        self,
        repository,
        retriever: HybridRetriever | None = None,
        llm: OllamaLLM | None = None,
    ):
        self.repository = repository
        self.retriever = retriever or HybridRetriever(repository)
        self.llm = llm or OllamaLLM()

    def ask(self, question: str, session_id: str, top_k: int = 4) -> dict:
        history = conversation_memory.get(session_id)

        if self.is_summary_request(question):
            chunks = self.retriever.retrieve_all()
        else:
            chunks = self.retriever.retrieve(
                question,
                top_k=top_k
            )

        answer = self.llm.answer(
            question,
            chunks,
            history
        )

        conversation_memory.add(
            session_id,
            "user",
            question
        )

        conversation_memory.add(
            session_id,
            "assistant",
            answer
        )

        citations = [
            {
                "source_name": chunk["source_name"],
                "chunk_index": chunk["chunk_index"],
                "document_id": chunk["document_id"],
            }
            for chunk in chunks
        ]

        return {
            "answer": answer,
            "citations": citations,
        }


    def is_summary_request(self, question: str) -> bool:
        question = question.lower()

        keywords = [
            "summary",
            "summarize",
            "overview",
            "brief",
            "explain document",
        ]

        for keyword in keywords:
            score = fuzz.partial_ratio(
                keyword,
                question
            )

            if score >= 80:
                return True

        return False