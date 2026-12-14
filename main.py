
"""
Load CSV records and run the block storage simulation.
"""

import csv
from pathlib import Path

from block_manager import BlockManager
from storage_calculator import StorageCalculator
from disk_simulator import DiskSimulator
from buffer_manager import BufferManager


def load_csv_records(file_path):
    """
    Load records from a CSV file.

    Args:
        file_path (str): Path to the CSV file.

    Returns:
        list: Loaded records as dictionaries.
    """
    records = []

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames or "record_id" not in reader.fieldnames:
            raise ValueError("CSV file must contain a record_id column.")

        for row in reader:
            if not row.get("record_id"):
                raise ValueError("Every record must have a record_id.")

            records.append(row)

    return records


def display_storage_report(storage_result):
    """
    Display storage calculation results.

    Args:
        storage_result (dict): Storage statistics.
    """
    print("\n========== STORAGE REPORT ==========")

    print("Total Records:", storage_result["total_records"])
    print("Block Size:", storage_result["block_size"], "bytes")
    print("Record Size:", storage_result["record_size"], "bytes")
    print("Records Per Block:",
          storage_result["block_size"] // storage_result["record_size"])

    print("Total Blocks:", storage_result["total_blocks"])
    print("Used Storage:", storage_result["used_storage"], "bytes")
    print("Allocated Storage:", storage_result["total_storage"], "bytes")
    print("Wasted Storage:", storage_result["wasted_storage"], "bytes")
    print("Storage Utilization:", storage_result["utilization"], "%")


def display_disk_report(disk_result):
    """
    Display sequential disk reading results.

    Args:
        disk_result (dict): Sequential reading statistics.
    """
    print("\n========== DISK SIMULATION ==========")

    print("Total Records:", disk_result["total_records"])
    print("Total Blocks:", disk_result["total_blocks"])
    print("Disk Accesses:", disk_result["disk_accesses"])

    print("\nSequential Read Operations:")

    for block in disk_result["read_blocks"]:
        print(
            f"Block {block['block_number']}: "
            f"Records {block['records']}"
        )


def display_buffer_report(buffer_results):
    """
    Display FIFO and LRU buffer simulation results.

    Args:
        buffer_results (dict): Results of FIFO and LRU simulations.
    """
    print("\n========== BUFFER COMPARISON ==========")

    for algorithm, result in buffer_results.items():
        print(f"\n--- {algorithm} ---")

        print("Buffer Capacity:", result["capacity"])
        print("Total Requests:", result["total_requests"])
        print("Hits:", result["hits"])
        print("Misses:", result["misses"])
        print("Disk Accesses:", result["disk_accesses"])
        print("Hit Rate:", result["hit_rate"], "%")
        print("Miss Rate:", result["miss_rate"], "%")

        print("\nAccess Details:")

        for event in result["events"]:
            print(
                f"Block {event['block_number']} | "
                f"{event['status']} | "
                f"Evicted: {event['evicted']} | "
                f"Buffer: {event['buffer']}"
            )


def main():
    """Load CSV data and run the storage simulation."""

    # Step 1: Load CSV records
    csv_path = Path(__file__).parent / "data" / "sample.csv"
    records = load_csv_records(csv_path)

    total_records = len(records)

    print("CSV file loaded successfully.")
    print("Total Records:", total_records)

    # Step 2: Create the block manager
    block_manager = BlockManager(
        block_size=1024,
        record_size=100
    )

    # Step 3: Calculate storage statistics
    storage_calculator = StorageCalculator(block_manager)
    storage_result = storage_calculator.calculate(total_records)

    # Step 4: Simulate sequential disk reading
    disk_simulator = DiskSimulator(block_manager)
    disk_result = disk_simulator.read_sequential(total_records)

    # Step 5: Display reports
    display_storage_report(storage_result)
    display_disk_report(disk_result)

    # Step 6: Simulate FIFO and LRU buffer replacement

    access_sequence = [1, 2, 1, 3, 1, 2, 3, 1, 2]

    buffer_manager = BufferManager(capacity=2)
    buffer_results = buffer_manager.compare(access_sequence)

    # Step 7: Display buffer comparison
    print("\nAccess Sequence:", access_sequence)
    display_buffer_report(buffer_results)




if __name__ == "__main__":
    import sys

    from PySide6.QtWidgets import QApplication
    from gui.main_window import MainWindow

    app = QApplication(sys.argv)

    window = MainWindow(load_csv_records)
    window.show()

    sys.exit(app.exec())
