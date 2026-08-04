from collections import defaultdict, deque


class ConversationMemory:
    def __init__(self, max_messages: int = 6):
        self.max_messages = max_messages
        self._messages = defaultdict(lambda: deque(maxlen=max_messages))

    def get(self, session_id: str) -> list[dict[str, str]]:
        return list(self._messages[session_id])

    def add(self, session_id: str, role: str, content: str) -> None:
        self._messages[session_id].append({"role": role, "content": content})


conversation_memory = ConversationMemory()
