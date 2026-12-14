
from buffer_manager import BufferManager


def test_buffer_comparison():
    """Test FIFO and LRU comparison."""
    manager = BufferManager(capacity=3)

    requests = [1, 2, 3, 1, 4]

    results = manager.compare(requests)

    fifo = results["FIFO"]
    lru = results["LRU"]

    assert fifo["hits"] == 1
    assert fifo["misses"] == 4

    assert lru["hits"] == 1
    assert lru["misses"] == 4

    assert fifo["disk_accesses"] == 4
    assert lru["disk_accesses"] == 4


def test_buffer_capacity():
    """Test buffer capacity."""
    manager = BufferManager(capacity=2)

    result = manager.simulate("FIFO", [1, 2, 3])

    assert result["misses"] == 3
    assert result["disk_accesses"] == 3


def test_empty_requests():
    """Test simulation with no requests."""
    manager = BufferManager(capacity=3)

    result = manager.simulate("LRU", [])

    assert result["hits"] == 0
    assert result["misses"] == 0
    assert result["hit_rate"] == 0
