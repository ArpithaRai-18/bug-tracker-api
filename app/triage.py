"""Triage queue built on a binary heap (data structures and algorithms).

Highest severity comes out first; ties are broken by the oldest bug (lowest id).
push/pop are O(log n), peek is O(1).
"""
import heapq


class TriageQueue:
    def __init__(self):
        self._heap = []

    def push(self, bug_id: int, priority: int) -> None:
        # heapq is a min-heap, so negate priority to pop the highest first
        heapq.heappush(self._heap, (-priority, bug_id))

    def pop(self):
        if not self._heap:
            return None
        _, bug_id = heapq.heappop(self._heap)
        return bug_id

    def peek(self):
        return self._heap[0][1] if self._heap else None

    def __len__(self) -> int:
        return len(self._heap)

    @classmethod
    def from_bugs(cls, bugs):
        q = cls()
        for b in bugs:
            q.push(b.id, b.priority)
        return q
