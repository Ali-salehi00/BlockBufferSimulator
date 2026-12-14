# Block Buffer Simulator

A desktop application developed as a **university course project for Information Retrieval**. It demonstrates how records can be organized into disk blocks and how a limited buffer manages block requests using the FIFO and LRU replacement algorithms.

The application provides a graphical interface built with Python and PySide6.

## Features

- Load records from a CSV file.
- Calculate the number of records that fit in each block.
- Map a logical record number to its block and position.
- Calculate used, allocated, and wasted storage.
- Simulate sequential disk reads and count disk accesses.
- Simulate buffer requests using **FIFO (First-In, First-Out)** and **LRU (Least Recently Used)**.
- Compare buffer hits, misses, disk accesses, and hit/miss rates.
- Display a comparison chart for buffer performance.

## Technologies

- Python
- PySide6 — desktop graphical user interface
- Matplotlib — charts
- pytest — automated tests

## Requirements

- Python 3.10 or newer
- pip

## Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/Ali-salehi00/BlockBufferSimulator.git
   cd BlockBufferSimulator
   ```

2. (Recommended) Create and activate a virtual environment:

   **Windows (Command Prompt):**

   ```cmd
   python -m venv .venv
   .venv\Scripts\activate
   ```

   **Linux / macOS:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the required libraries:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

## Run the application

From the project's root directory, run:

```bash
python main.py
```

## CSV input format

The CSV file must contain a column named `record_id`. Each data row must have a non-empty value in that column. Other columns may be included as record fields.

Example:

```csv
record_id,title,category
1,Introduction to Information Retrieval,Computer Science
2,Database Systems,Computer Science
3,Operating Systems,Computer Science
```

A sample CSV file is available at `data/sample.csv`. You can also select another CSV file through the application interface.

## Run tests

Run the automated tests from the project root:

```bash
python -m pytest
```

## Project structure

```text
BlockBufferSimulator/
├── data/
│   └── sample.csv
├── gui/
│   └── main_window.py
├── tests/
│   ├── test_block_manager.py
│   ├── test_buffer_manager.py
│   ├── test_disk_simulator.py
│   ├── test_fifo.py
│   ├── test_lru.py
│   └── test_storage.py
├── block_manager.py
├── buffer_manager.py
├── disk_simulator.py
├── fifo.py
├── lru.py
├── main.py
├── storage_calculator.py
├── requirements.txt
└── README.md
```

## Notes

This project is an educational simulation. It models block allocation, sequential disk access, and buffer replacement behavior; it does not perform low-level physical disk operations.

## Author

GitHub: [Ali-salehi00](https://github.com/Ali-salehi00)
