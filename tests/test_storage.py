
from block_manager import BlockManager
from storage_calculator import StorageCalculator

manager = BlockManager(
    block_size=1024,
    record_size=100
)

calculator = StorageCalculator(manager)

result = calculator.calculate(25)

for key, value in result.items():
    print(f"{key}: {value}")
