
from block_manager import BlockManager
from disk_simulator import DiskSimulator


manager = BlockManager(
    block_size=1024,
    record_size=100
)

simulator = DiskSimulator(manager)

result = simulator.read_sequential(25)

print("Total Records:", result["total_records"])
print("Total Blocks:", result["total_blocks"])
print("Disk Accesses:", result["disk_accesses"])

print("\nRead Operations:")

for block in result["read_blocks"]:
    print(
        f"Block {block['block_number']}: "
        f"Records {block['records']}"
    )
