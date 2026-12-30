from app.triage import TriageQueue


def test_highest_priority_first():
    q = TriageQueue()
    q.push(1, 1)
    q.push(2, 4)
    q.push(3, 3)
    assert [q.pop(), q.pop(), q.pop()] == [2, 3, 1]


def test_ties_broken_by_oldest_id():
    q = TriageQueue()
    q.push(5, 2)
    q.push(3, 2)
    assert q.pop() == 3


def test_empty_queue():
    q = TriageQueue()
    assert q.pop() is None and q.peek() is None and len(q) == 0
