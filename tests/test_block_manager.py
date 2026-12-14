
from block_manager import BlockManager

manager = BlockManager(
    block_size=1024,
    record_size=100
)

print("Records per block:", manager.records_per_block)

print("Total blocks:", manager.calculate_block_count(25))

print("Record 23 location:", manager.locate_record(23))

print("Records in block 3:", manager.get_block_records(25, 3))
