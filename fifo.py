
"""
Implement the FIFO buffer replacement algorithm.
"""


class FIFOBuffer:
    """Manage disk blocks using the FIFO replacement algorithm."""

    def __init__(self, capacity):
        """
        Initialize the FIFO buffer.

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
        Access a block in the buffer.

        If the block is missing, load it into the buffer.
        When the buffer is full, remove the oldest loaded block.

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
