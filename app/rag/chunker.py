from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    index: int
    content: str


class RecursiveChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", ". ", " ", ""]

    def split(self, text: str) -> list[TextChunk]:
        pieces = self._split_recursive(text, self.separators)
        chunks: list[str] = []

        for piece in pieces:
            piece = piece.strip()
            if not piece:
                continue

            if not chunks:
                chunks.append(piece)
                continue

            candidate = f"{chunks[-1]} {piece}".strip()
            if len(candidate) <= self.chunk_size:
                chunks[-1] = candidate
            else:
                chunks.append(piece)

        overlapped: list[TextChunk] = []
        previous_tail = ""
        for index, chunk in enumerate(chunks):
            content = f"{previous_tail} {chunk}".strip() if previous_tail else chunk
            overlapped.append(TextChunk(index=index, content=content))
            previous_tail = chunk[-self.chunk_overlap:] if self.chunk_overlap else ""

        return overlapped

    def _split_recursive(self, text: str, separators: list[str]) -> list[str]:
        if len(text) <= self.chunk_size:
            return [text]

        separator = separators[0]
        rest = separators[1:]

        if separator == "":
            return [
                text[index : index + self.chunk_size]
                for index in range(0, len(text), self.chunk_size)
            ]

        parts = text.split(separator)
        if len(parts) == 1:
            return self._split_recursive(text, rest)

        chunks: list[str] = []
        for part in parts:
            if len(part) > self.chunk_size:
                chunks.extend(self._split_recursive(part, rest))
            else:
                chunks.append(part)
        return chunks
