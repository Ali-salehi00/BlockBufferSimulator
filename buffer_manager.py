
"""
Manage and compare FIFO and LRU buffer algorithms.
"""

from fifo import FIFOBuffer
from lru import LRUBuffer


class BufferManager:
    """Manage buffer simulations and compare replacement algorithms."""

    def __init__(self, capacity=3):
        """
        Initialize the buffer manager.

        Args:
            capacity (int): Maximum number of blocks in the buffer.
        """
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("Buffer capacity must be an integer.")

        if capacity <= 0:
            raise ValueError("Buffer capacity must be positive.")

        self.capacity = capacity

    def simulate(self, algorithm, requests):
        """
        Simulate buffer accesses using a selected algorithm.

        Args:
            algorithm (str): Replacement algorithm, FIFO or LRU.
            requests (list): Sequence of requested block numbers.

        Returns:
            dict: Simulation statistics and access details.
        """
        algorithms = {
            "FIFO": FIFOBuffer,
            "LRU": LRUBuffer,
        }

        algorithm = algorithm.upper()

        if algorithm not in algorithms:
            raise ValueError("Algorithm must be FIFO or LRU.")

        if not isinstance(requests, (list, tuple)):
            raise TypeError("Requests must be a list or tuple.")

        if any(
            not isinstance(block, int)
            or isinstance(block, bool)
            or block <= 0
            for block in requests
        ):
            raise ValueError("All block numbers must be positive integers.")

        buffer = algorithms[algorithm](self.capacity)

        hits = 0
        misses = 0
        events = []

        for block_number in requests:
            result = buffer.access(block_number)

            if result["hit"]:
                hits += 1
            else:
                misses += 1

            events.append({
                "block_number": block_number,
                "status": "HIT" if result["hit"] else "MISS",
                "evicted": result["evicted"],
                "buffer": result["buffer"],
            })

        total_requests = len(requests)

        hit_rate = (
            (hits / total_requests) * 100
            if total_requests > 0 else 0
        )

        miss_rate = (
            (misses / total_requests) * 100
            if total_requests > 0 else 0
        )

        return {
            "algorithm": algorithm,
            "capacity": self.capacity,
            "total_requests": total_requests,
            "hits": hits,
            "misses": misses,
            "disk_accesses": misses,
            "hit_rate": round(hit_rate, 2),
            "miss_rate": round(miss_rate, 2),
            "events": events,
        }

    def compare(self, requests):
        """
        Compare FIFO and LRU using the same request sequence.

        Args:
            requests (list): Sequence of requested block numbers.

        Returns:
            dict: Results of both algorithms.
        """
        fifo_result = self.simulate("FIFO", requests)
        lru_result = self.simulate("LRU", requests)

        return {
            "FIFO": fifo_result,
            "LRU": lru_result,
        }
