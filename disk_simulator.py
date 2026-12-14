
"""
Simulate sequential reading of records from disk blocks.
"""


class DiskSimulator:
    """Simulate disk access when reading records."""

    def __init__(self, block_manager):
        """
        Initialize the disk simulator.

        Args:
            block_manager (BlockManager): Block manager instance.
        """
        self.block_manager = block_manager

    def read_sequential(self, total_records):
        """
        Simulate sequential reading of all records.

        Each block is read only once during a sequential scan.

        Args:
            total_records (int): Total number of records.

        Returns:
            dict: Sequential reading results.
        """
        if total_records < 0:
            raise ValueError("Total records cannot be negative.")

        total_blocks = self.block_manager.calculate_block_count(
            total_records
        )

        read_blocks = []

        for block_number in range(1, total_blocks + 1):
            records = self.block_manager.get_block_records(
                total_records,
                block_number
            )

            read_blocks.append({
                "block_number": block_number,
                "records": records,
            })

        return {
            "total_records": total_records,
            "total_blocks": total_blocks,
            "disk_accesses": len(read_blocks),
            "read_blocks": read_blocks,
        }
