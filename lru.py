
"""
Implement the LRU buffer replacement algorithm.
"""


class LRUBuffer:
    """Manage disk blocks using the LRU replacement algorithm."""

    def __init__(self, capacity):
        """
        Initialize the LRU buffer.

        Args:
            capacity (int): Maximum number of blocks in the buffer.
        """
        if not isinstance(capacity, int) or isinstance(capacity, bool):
            raise TypeError("Buffer capacity must be an integer.")

        if capacity <= 0:
            raise ValueError("Buffer capacity must be positive.")

        self.capacity = capacity
        self.blocks = []

    def access(self, block_number):
        """
        Access a block and update its recent usage.

        The most recently used block is kept at the end of the list.

        Args:
            block_number (int): Block number to access.

        Returns:
            dict: Access result containing hit, evicted block,
                  and current buffer contents.
        """
        if not isinstance(block_number, int) or isinstance(block_number, bool):
            raise TypeError("Block number must be an integer.")

        if block_number <= 0:
            raise ValueError("Block number must be positive.")

        if block_number in self.blocks:
            self.blocks.remove(block_number)
            self.blocks.append(block_number)

            return {
                "hit": True,
                "evicted": None,
                "buffer": self.blocks.copy(),
            }

        evicted = None

        if len(self.blocks) == self.capacity:
            evicted = self.blocks.pop(0)

        self.blocks.append(block_number)

        return {
            "hit": False,
            "evicted": evicted,
            "buffer": self.blocks.copy(),
        }

    def clear(self):
        """Remove all blocks from the buffer."""
        self.blocks.clear()
