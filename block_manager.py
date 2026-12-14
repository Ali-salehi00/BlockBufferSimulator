
"""
Manage records and their placement inside disk blocks.
"""

import math


class BlockManager:
    """Calculate block capacity and map records to disk blocks."""

    def __init__(self, block_size=1024, record_size=100):
        """
        Initialize the block manager.

        Args:
            block_size (int): Size of each block in bytes.
            record_size (int): Size of each record in bytes.
        """
        if block_size <= 0 or record_size <= 0:
            raise ValueError("Block size and record size must be positive.")

        if record_size > block_size:
            raise ValueError("Record size cannot exceed block size.")

        self.block_size = block_size
        self.record_size = record_size

        self.records_per_block = block_size // record_size

    def calculate_block_count(self, total_records):
        """
        Calculate the number of blocks required.

        Args:
            total_records (int): Total number of records.

        Returns:
            int: Number of required blocks.
        """
        if total_records < 0:
            raise ValueError("Total records cannot be negative.")

        if total_records == 0:
            return 0

        return math.ceil(total_records / self.records_per_block)

    def locate_record(self, record_number):
        """
        Find the block and position of a record.

        Record numbering starts from 1.

        Args:
            record_number (int): Logical record number.

        Returns:
            tuple: (block_number, position_in_block)
        """
        if record_number <= 0:
            raise ValueError("Record number must start from 1.")

        block_number = (
            (record_number - 1) // self.records_per_block
        ) + 1

        position = (
            (record_number - 1) % self.records_per_block
        ) + 1

        return block_number, position

    def get_block_records(self, total_records, block_number):
        """
        Get the record numbers stored in a specific block.

        Args:
            total_records (int): Total number of records.
            block_number (int): Block number starting from 1.

        Returns:
            list: Record numbers inside the selected block.
        """
        total_blocks = self.calculate_block_count(total_records)

        if block_number < 1 or block_number > total_blocks:
            raise ValueError("Invalid block number.")

        start = (block_number - 1) * self.records_per_block + 1
        end = min(start + self.records_per_block, total_records + 1)

        return list(range(start, end))
