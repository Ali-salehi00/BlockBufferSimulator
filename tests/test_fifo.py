
from fifo import FIFOBuffer

buffer = FIFOBuffer(capacity=3)

requests = [1, 2, 3, 1, 4]

hits = 0
misses = 0

for block_number in requests:
    result = buffer.access(block_number)

    if result["hit"]:
        hits += 1
        status = "HIT"
    else:
        misses += 1
        status = "MISS"

    print(
        f"Block {block_number} | "
        f"{status} | "
        f"Evicted: {result['evicted']} | "
        f"Buffer: {result['buffer']}"
    )

print("\nTotal Hits:", hits)
print("Total Misses:", misses)
print("Disk Accesses:", misses)
