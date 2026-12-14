
"""
Calculate storage usage and wasted space in disk blocks.
"""

from block_manager import BlockManager


class StorageCalculator:
    """Calculate allocated, used, and wasted storage space."""

    def __init__(self, block_manager):
        """
        Initialize the storage calculator.

        Args:
            block_manager (BlockManager): Block manager instance.
        """
        self.block_manager = block_manager

    def calculate(self, total_records):
        """
        Calculate storage statistics.

        Args:
            total_records (int): Total number of records.

        Returns:
            dict: Storage calculation results.
        """
        if total_records < 0:
            raise ValueError("Total records cannot be negative.")

        block_size = self.block_manager.block_size
        record_size = self.block_manager.record_size

        total_blocks = self.block_manager.calculate_block_count(
            total_records
        )

        used_storage = total_records * record_size
        total_storage = total_blocks * block_size
        wasted_storage = total_storage - used_storage

        if total_storage == 0:
            utilization = 0
        else:
            utilization = (used_storage / total_storage) * 100

        return {
            "total_records": total_records,
            "total_blocks": total_blocks,
            "block_size": block_size,
            "record_size": record_size,
            "used_storage": used_storage,
            "total_storage": total_storage,
            "wasted_storage": wasted_storage,
            "utilization": round(utilization, 2),
        }
