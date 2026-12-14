
from buffer_manager import BufferManager


manager = BufferManager(capacity=3)

requests = [1, 2, 3, 1, 2, 4, 1, 3, 4, 2]

results = manager.compare(requests)

for algorithm, result in results.items():
    print(f"\n--- {algorithm} ---")

    for event in result["events"]:
        print(
            f"Block: {event['block_number']} | "
            f"{event['status']} | "
            f"Evicted: {event['evicted']} | "
            f"Buffer: {event['buffer']}"
        )

    print("Hits:", result["hits"])
    print("Misses:", result["misses"])
    print("Disk Accesses:", result["disk_accesses"])
    print("Hit Rate:", result["hit_rate"], "%")
    print("Miss Rate:", result["miss_rate"], "%")
