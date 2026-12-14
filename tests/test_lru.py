
from lru import LRUBuffer


def test_lru_access():
    """Test LRU buffer hits, misses, and replacement."""
    buffer = LRUBuffer(capacity=3)

    requests = [1, 2, 3, 1, 4]

    results = [buffer.access(block) for block in requests]

    assert [result["hit"] for result in results] == [
        False, False, False, True, False
    ]

    assert results[-1]["evicted"] == 2
    assert results[-1]["buffer"] == [3, 1, 4]


def test_lru_clear():
    """Test clearing the LRU buffer."""
    buffer = LRUBuffer(capacity=3)

    buffer.access(1)
    buffer.access(2)
    buffer.clear()

    assert buffer.blocks == []
