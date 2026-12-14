"""
Main window of the BlockBufferSimulator application.

The window presents simulation settings, summary metrics, a detailed report,
and a buffer-performance chart. The simulation engine remains in the core
project modules.
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSpinBox,
    QComboBox,
    QTextEdit,
    QVBoxLayout,
    QWidget,
    QLineEdit,
)

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from block_manager import BlockManager
from storage_calculator import StorageCalculator
from disk_simulator import DiskSimulator
from buffer_manager import BufferManager


class MainWindow(QMainWindow):
    """Main application window for the block and buffer simulator."""

    def __init__(self, csv_loader):
        """Initialize the window and keep the CSV loader dependency.

        Args:
            csv_loader: Function that reads a CSV path and returns its records.
        """
        super().__init__()

        self.csv_loader = csv_loader
        self.last_buffer_results = None

        self.setWindowTitle("Block Buffer Simulator")
        self.resize(1180, 860)
        self.setMinimumSize(760, 620)
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        self.setup_ui()
        self.apply_styles()

    def setup_ui(self):
        """Create the scrollable application interface."""
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.setCentralWidget(scroll_area)

        content = QWidget()
        content.setObjectName("pageContent")
        scroll_area.setWidget(content)

        page_layout = QVBoxLayout(content)
        page_layout.setContentsMargins(26, 22, 26, 28)
        page_layout.setSpacing(18)

        # Header
        header_layout = QVBoxLayout()
        header_layout.setSpacing(5)

        title = QLabel("شبیه‌ساز مدیریت بلوک و حافظه بافر")
        title.setObjectName("pageTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel(
            "Block Storage  •  Disk Access  •  Buffer Replacement"
        )
        subtitle.setObjectName("pageSubtitle")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        header_layout.addWidget(title)
        header_layout.addWidget(subtitle)
        page_layout.addLayout(header_layout)

        # Settings section
        settings_card = QFrame()
        settings_card.setObjectName("sectionCard")
        settings_layout = QVBoxLayout(settings_card)
        settings_layout.setContentsMargins(20, 18, 20, 20)
        settings_layout.setSpacing(14)

        settings_title = QLabel("تنظیمات شبیه‌سازی")
        settings_title.setObjectName("sectionTitle")
        settings_layout.addWidget(settings_title)

        fields_layout = QGridLayout()
        fields_layout.setHorizontalSpacing(16)
        fields_layout.setVerticalSpacing(13)

        self.file_input = self._create_line_edit(
            "مسیر فایل CSV را انتخاب کنید..."
        )
        self.file_input.setLayoutDirection(Qt.LayoutDirection.LeftToRight)

        browse_button = QPushButton("انتخاب فایل")
        browse_button.setObjectName("secondaryButton")
        browse_button.clicked.connect(self.browse_csv)

        file_container = QWidget()
        file_layout = QHBoxLayout(file_container)
        file_layout.setContentsMargins(0, 0, 0, 0)
        file_layout.setSpacing(8)
        file_layout.addWidget(self.file_input, stretch=1)
        file_layout.addWidget(browse_button)

        self.block_size_input = self._create_spin_box(
            minimum=1,
            maximum=1_000_000,
            value=1024,
            suffix=" bytes",
        )
        self.record_size_input = self._create_spin_box(
            minimum=1,
            maximum=1_000_000,
            value=100,
            suffix=" bytes",
        )
        self.buffer_capacity_input = self._create_spin_box(
            minimum=1,
            maximum=100,
            value=2,
            suffix=" blocks",
        )

        self.algorithm_input = QComboBox()
        self.algorithm_input.addItems(
            ["مقایسه FIFO و LRU", "FIFO", "LRU"]
        )
        self.algorithm_input.setMinimumHeight(42)

        fields_layout.addWidget(
            self._create_field("فایل ورودی CSV", file_container), 0, 0, 1, 2
        )
        fields_layout.addWidget(
            self._create_field("اندازه Block", self.block_size_input), 1, 0
        )
        fields_layout.addWidget(
            self._create_field("اندازه Record", self.record_size_input), 1, 1
        )
        fields_layout.addWidget(
            self._create_field("ظرفیت Buffer", self.buffer_capacity_input),
            2,
            0,
        )
        fields_layout.addWidget(
            self._create_field("الگوریتم جایگزینی", self.algorithm_input),
            2,
            1,
        )

        fields_layout.setColumnStretch(0, 1)
        fields_layout.setColumnStretch(1, 1)
        settings_layout.addLayout(fields_layout)

        self.run_button = QPushButton("▶   اجرای شبیه‌سازی")
        self.run_button.setObjectName("runButton")
        self.run_button.setMinimumHeight(48)
        self.run_button.clicked.connect(self.run_simulation)
        settings_layout.addWidget(self.run_button)

        page_layout.addWidget(settings_card)

        # Summary metrics
        summary_card = QFrame()
        summary_card.setObjectName("sectionCard")
        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(20, 17, 20, 18)
        summary_layout.setSpacing(12)

        summary_title = QLabel("خلاصه نتایج")
        summary_title.setObjectName("sectionTitle")
        summary_layout.addWidget(summary_title)

        metrics_layout = QGridLayout()
        metrics_layout.setHorizontalSpacing(12)
        metrics_layout.setVerticalSpacing(12)

        self.metric_values = {}
        metric_definitions = [
            ("records", "تعداد رکوردها", "—"),
            ("blocks", "تعداد بلوک‌ها", "—"),
            ("wasted", "فضای هدررفته", "—"),
            ("utilization", "بهره‌وری فضا", "—"),
            ("fifo_hits", "FIFO Hits", "—"),
            ("lru_hits", "LRU Hits", "—"),
        ]

        for index, (key, label, initial_value) in enumerate(
            metric_definitions
        ):
            metric_card, value_label = self._create_metric_card(
                label, initial_value
            )
            self.metric_values[key] = value_label
            metrics_layout.addWidget(
                metric_card, index // 3, index % 3
            )

        for column in range(3):
            metrics_layout.setColumnStretch(column, 1)

        summary_layout.addLayout(metrics_layout)
        page_layout.addWidget(summary_card)

        # Detailed report
        report_card = QFrame()
        report_card.setObjectName("sectionCard")
        report_layout = QVBoxLayout(report_card)
        report_layout.setContentsMargins(20, 17, 20, 18)
        report_layout.setSpacing(10)

        report_header = QHBoxLayout()
        report_title = QLabel("گزارش تفصیلی")
        report_title.setObjectName("sectionTitle")

        report_hint = QLabel("جزئیات ذخیره‌سازی، دیسک و Buffer")
        report_hint.setObjectName("mutedLabel")

        report_header.addWidget(report_title)
        report_header.addStretch(1)
        report_header.addWidget(report_hint)
        report_layout.addLayout(report_header)

        self.output_area = QTextEdit()
        self.output_area.setObjectName("reportArea")
        self.output_area.setReadOnly(True)
        self.output_area.setMinimumHeight(280)
        self.output_area.setPlaceholderText(
            "پس از اجرای شبیه‌سازی، گزارش کامل در این قسمت نمایش داده می‌شود."
        )
        self.output_area.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        self.output_area.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        report_layout.addWidget(self.output_area)
        page_layout.addWidget(report_card)

        # Chart
        chart_card = QFrame()
        chart_card.setObjectName("sectionCard")
        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(20, 17, 20, 18)
        chart_layout.setSpacing(10)

        chart_title = QLabel("مقایسه عملکرد الگوریتم‌های Buffer")
        chart_title.setObjectName("sectionTitle")
        chart_layout.addWidget(chart_title)

        self.figure = Figure(figsize=(9, 3.8), dpi=100)
        self.figure.set_facecolor("#1B2230")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.canvas.setMinimumHeight(300)
        self.canvas.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )
        chart_layout.addWidget(self.canvas)

        page_layout.addWidget(chart_card)

        # GitHub profile link
        github_link = QLabel(
            '<a href="https://github.com/Ali-salehi00">'
            'GitHub Profile  •  github.com/Ali-salehi00'
            '</a>'
        )
        github_link.setObjectName("githubLink")
        github_link.setAlignment(Qt.AlignmentFlag.AlignCenter)
        github_link.setOpenExternalLinks(True)
        github_link.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextBrowserInteraction
        )
        page_layout.addWidget(github_link)

        page_layout.addStretch(1)

        self._show_empty_chart()
        self.statusBar().showMessage("آماده دریافت فایل و اجرای شبیه‌سازی")

    def _create_line_edit(self, placeholder):
        """Create a consistently styled line edit.

        Args:
            placeholder (str): Placeholder text for the input.

        Returns:
            QLineEdit: Configured line edit.
        """
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(placeholder)
        line_edit.setMinimumHeight(42)
        return line_edit

    def _create_spin_box(self, minimum, maximum, value, suffix):
        """Create a numeric input with a suffix.

        Args:
            minimum (int): Minimum accepted value.
            maximum (int): Maximum accepted value.
            value (int): Initial value.
            suffix (str): Unit displayed after the value.

        Returns:
            QSpinBox: Configured numeric input.
        """
        spin_box = QSpinBox()
        spin_box.setRange(minimum, maximum)
        spin_box.setValue(value)
        spin_box.setSuffix(suffix)
        spin_box.setMinimumHeight(42)
        return spin_box

    def _create_field(self, label_text, widget):
        """Create a label-and-control field container.

        Args:
            label_text (str): Persian field label.
            widget (QWidget): Input control.

        Returns:
            QWidget: Container holding the label and control.
        """
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)

        label = QLabel(label_text)
        label.setObjectName("fieldLabel")
        layout.addWidget(label)
        layout.addWidget(widget)
        return container

    def _create_metric_card(self, label_text, initial_value):
        """Create one summary metric card.

        Args:
            label_text (str): Metric caption.
            initial_value (str): Initial value shown in the card.

        Returns:
            tuple: Metric card widget and its value label.
        """
        card = QFrame()
        card.setObjectName("metricCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(14, 12, 14, 13)
        layout.setSpacing(7)

        caption = QLabel(label_text)
        caption.setObjectName("metricCaption")

        value = QLabel(initial_value)
        value.setObjectName("metricValue")
        value.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        layout.addWidget(caption)
        layout.addWidget(value)
        return card, value

    def browse_csv(self):
        """Open a file dialog and set the selected CSV path."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "انتخاب فایل CSV",
            "",
            "CSV Files (*.csv);;All Files (*)",
        )

        if file_path:
            self.file_input.setText(file_path)
            self.statusBar().showMessage("فایل ورودی انتخاب شد.")

    def run_simulation(self):
        """Run storage, disk, and buffer simulations using GUI settings."""
        file_path = self.file_input.text().strip()

        if not file_path:
            QMessageBox.warning(
                self,
                "فایل ورودی انتخاب نشده است",
                "ابتدا یک فایل CSV انتخاب کنید.",
            )
            return

        self.run_button.setEnabled(False)
        self.run_button.setText("در حال اجرای شبیه‌سازی...")

        try:
            records = self.csv_loader(file_path)
            total_records = len(records)

            if total_records == 0:
                raise ValueError("فایل CSV هیچ رکوردی ندارد.")

            block_size = self.block_size_input.value()
            record_size = self.record_size_input.value()
            buffer_capacity = self.buffer_capacity_input.value()

            block_manager = BlockManager(
                block_size=block_size,
                record_size=record_size,
            )

            storage_result = StorageCalculator(
                block_manager
            ).calculate(total_records)

            disk_result = DiskSimulator(
                block_manager
            ).read_sequential(total_records)

            total_blocks = storage_result["total_blocks"]
            access_sequence = [
                block_number
                for block_number in [1, 2, 1, 3, 1, 2, 3, 1, 2]
                if block_number <= total_blocks
            ]

            buffer_manager = BufferManager(capacity=buffer_capacity)
            selected_algorithm = self.algorithm_input.currentIndex()

            if selected_algorithm == 0:
                buffer_results = buffer_manager.compare(access_sequence)
            elif selected_algorithm == 1:
                buffer_results = {
                    "FIFO": buffer_manager.simulate(
                        "FIFO", access_sequence
                    )
                }
            else:
                buffer_results = {
                    "LRU": buffer_manager.simulate(
                        "LRU", access_sequence
                    )
                }

            self._update_summary(
                total_records,
                storage_result,
                buffer_results,
            )
            self._update_report(
                total_records,
                block_size,
                record_size,
                block_manager,
                storage_result,
                disk_result,
                buffer_capacity,
                access_sequence,
                buffer_results,
            )
            self.update_chart(buffer_results)

            self.last_buffer_results = buffer_results
            self.statusBar().showMessage(
                "شبیه‌سازی با موفقیت انجام شد."
            )

        except Exception as error:
            QMessageBox.warning(
                self,
                "خطا در اجرای شبیه‌سازی",
                str(error),
            )
            self.statusBar().showMessage(
                "اجرای شبیه‌سازی با خطا مواجه شد."
            )
        finally:
            self.run_button.setEnabled(True)
            self.run_button.setText("▶   اجرای شبیه‌سازی")

    def _update_summary(
        self, total_records, storage_result, buffer_results
    ):
        """Update the summary cards from simulation results.

        Args:
            total_records (int): Number of records loaded from CSV.
            storage_result (dict): Storage calculation result.
            buffer_results (dict): Buffer simulation results.
        """
        self.metric_values["records"].setText(str(total_records))
        self.metric_values["blocks"].setText(
            str(storage_result["total_blocks"])
        )
        self.metric_values["wasted"].setText(
            f'{storage_result["wasted_storage"]:,} B'
        )
        self.metric_values["utilization"].setText(
            f'{storage_result["utilization"]:.2f}%'
        )

        self.metric_values["fifo_hits"].setText(
            str(buffer_results["FIFO"]["hits"])
            if "FIFO" in buffer_results else "—"
        )
        self.metric_values["lru_hits"].setText(
            str(buffer_results["LRU"]["hits"])
            if "LRU" in buffer_results else "—"
        )

    def _update_report(
        self,
        total_records,
        block_size,
        record_size,
        block_manager,
        storage_result,
        disk_result,
        buffer_capacity,
        access_sequence,
        buffer_results,
    ):
        """Build and display the detailed simulation report.

        Args:
            total_records (int): Number of loaded records.
            block_size (int): Configured block size in bytes.
            record_size (int): Configured record size in bytes.
            block_manager (BlockManager): Block mapping manager.
            storage_result (dict): Storage calculation result.
            disk_result (dict): Sequential disk simulation result.
            buffer_capacity (int): Number of blocks in the buffer.
            access_sequence (list): Block request sequence.
            buffer_results (dict): Buffer simulation results.
        """
        report = [
            "STORAGE REPORT",
            "------------------------------",
            f"Total records          : {total_records:,}",
            f"Block size             : {block_size:,} bytes",
            f"Record size            : {record_size:,} bytes",
            f"Records per block      : {block_manager.records_per_block:,}",
            f"Total blocks           : {storage_result['total_blocks']:,}",
            f"Used storage           : {storage_result['used_storage']:,} bytes",
            f"Allocated storage      : {storage_result['total_storage']:,} bytes",
            f"Wasted storage         : {storage_result['wasted_storage']:,} bytes",
            f"Storage utilization    : {storage_result['utilization']:.2f}%",
            "",
            "SEQUENTIAL DISK SIMULATION",
            "------------------------------",
            f"Disk accesses           : {disk_result['disk_accesses']:,}",
        ]

        for block in disk_result["read_blocks"]:
            report.append(
                f"Block {block['block_number']:>4} | "
                f"Records: {block['records']}"
            )

        report.extend(
            [
                "",
                "BUFFER SIMULATION",
                "------------------------------",
                f"Access sequence         : {access_sequence}",
                f"Buffer capacity         : {buffer_capacity} blocks",
            ]
        )

        for algorithm, result in buffer_results.items():
            report.extend(
                [
                    "",
                    f"{algorithm} RESULTS",
                    "------------------------------",
                    f"Total requests          : {result['total_requests']}",
                    f"Hits                    : {result['hits']}",
                    f"Misses                  : {result['misses']}",
                    f"Disk accesses           : {result['disk_accesses']}",
                    f"Hit rate                : {result['hit_rate']:.2f}%",
                    f"Miss rate               : {result['miss_rate']:.2f}%",
                    "",
                    "Request-by-request details:",
                    "No. | Block | Result | Evicted | Buffer after request",
                ]
            )

            for index, event in enumerate(result["events"], start=1):
                evicted = (
                    str(event["evicted"])
                    if event["evicted"] is not None
                    else "-"
                )
                report.append(
                    f"{index:>3} | "
                    f"{event['block_number']:>5} | "
                    f"{event['status']:<6} | "
                    f"{evicted:>7} | "
                    f"{event['buffer']}"
                )

        self.output_area.setPlainText("\n".join(report))

    def _show_empty_chart(self):
        """Display a helpful placeholder before the first simulation."""
        self.figure.clear()
        axes = self.figure.add_subplot(111)
        axes.set_facecolor("#1B2230")
        axes.text(
            0.5,
            0.5,
            "Run a simulation to view the chart",
            color="#AAB4C5",
            ha="center",
            va="center",
            transform=axes.transAxes,
            fontsize=12,
        )
        axes.set_xticks([])
        axes.set_yticks([])
        for spine in axes.spines.values():
            spine.set_visible(False)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def update_chart(self, buffer_results):
        """Draw buffer algorithm metrics using the latest simulation data.

        Args:
            buffer_results (dict): Results returned by BufferManager.
        """
        self.figure.clear()
        axes = self.figure.add_subplot(111)

        algorithms = list(buffer_results.keys())
        metrics = ["Hits", "Misses", "Disk Accesses"]
        colors = {"FIFO": "#4C8DFF", "LRU": "#19B88A"}

        positions = list(range(len(metrics)))
        bar_width = 0.34 if len(algorithms) > 1 else 0.52

        for index, algorithm in enumerate(algorithms):
            values = [
                buffer_results[algorithm]["hits"],
                buffer_results[algorithm]["misses"],
                buffer_results[algorithm]["disk_accesses"],
            ]

            offset = (
                index - (len(algorithms) - 1) / 2
            ) * bar_width

            bars = axes.bar(
                [position + offset for position in positions],
                values,
                width=bar_width,
                label=algorithm,
                color=colors[algorithm],
                edgecolor="#1B2230",
                linewidth=0.7,
            )
            axes.bar_label(
                bars,
                padding=4,
                color="#E8EDF5",
                fontsize=9,
            )

        axes.set_title(
            "Buffer Algorithm Performance",
            color="#F2F5FA",
            fontsize=12,
            pad=16,
        )
        axes.set_ylabel("Number of requests", color="#B8C2D2", labelpad=10)
        axes.set_xticks(positions)
        axes.set_xticklabels(metrics, color="#DCE3ED")
        axes.tick_params(axis="y", colors="#B8C2D2")
        axes.set_facecolor("#1B2230")
        axes.grid(
            axis="y",
            linestyle="--",
            linewidth=0.7,
            alpha=0.22,
            color="#8491A5",
        )
        axes.set_axisbelow(True)

        for side in ("top", "right"):
            axes.spines[side].set_visible(False)

        axes.spines["bottom"].set_color("#536176")
        axes.spines["left"].set_color("#536176")

        legend = axes.legend(
            facecolor="#252F40",
            edgecolor="#3B485D",
            framealpha=1,
        )
        for legend_label in legend.get_texts():
            legend_label.set_color("#E8EDF5")

        self.figure.subplots_adjust(
            left=0.12,
            right=0.97,
            top=0.86,
            bottom=0.20,
        )
        self.canvas.draw_idle()

    def apply_styles(self):
        """Apply the application's dark theme and widget styling."""
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #111722;
            }

            QWidget#pageContent {
                background-color: #111722;
                color: #E7ECF4;
                font-family: "Segoe UI";
                font-size: 13px;
            }

            QLabel {
                color: #E7ECF4;
            }

            QLabel#pageTitle {
                color: #F7F9FC;
                font-size: 24px;
                font-weight: 700;
                padding-top: 5px;
            }

            QLabel#pageSubtitle {
                color: #8793A6;
                font-size: 11px;
                padding-bottom: 7px;
            }

            QFrame#sectionCard {
                background-color: #1B2230;
                border: 1px solid #303B4D;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                color: #78AFFF;
                font-size: 15px;
                font-weight: 700;
            }

            QLabel#fieldLabel {
                color: #B9C4D4;
                font-size: 12px;
                font-weight: 600;
            }

            QLabel#mutedLabel {
                color: #8491A5;
                font-size: 11px;
            }

            QLabel#githubLink {
                color: #8491A5;
                font-size: 11px;
                padding-top: 4px;
            }

            QLabel#githubLink a {
                color: #78AFFF;
                text-decoration: none;
            }

            QLabel#githubLink a:hover {
                color: #A4C8FF;
                text-decoration: underline;
            }

            QFrame#metricCard {
                background-color: #222C3C;
                border: 1px solid #344258;
                border-radius: 9px;
            }

            QLabel#metricCaption {
                color: #9EABC0;
                font-size: 11px;
            }

            QLabel#metricValue {
                color: #F4F7FB;
                font-size: 20px;
                font-weight: 700;
            }

            QLineEdit, QSpinBox, QComboBox {
                background-color: #121A27;
                color: #E7ECF4;
                border: 1px solid #3A465A;
                border-radius: 7px;
                padding: 8px 10px;
                selection-background-color: #326FD1;
                min-height: 24px;
            }

            QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
                border: 1px solid #5795F5;
            }

            QComboBox QAbstractItemView {
                background-color: #202A39;
                color: #E7ECF4;
                selection-background-color: #326FD1;
                border: 1px solid #3A465A;
                outline: 0;
            }

            QPushButton {
                background-color: #2B374A;
                color: #F3F6FA;
                border: 1px solid #3B4A61;
                border-radius: 7px;
                padding: 9px 15px;
                font-weight: 600;
            }

            QPushButton:hover {
                background-color: #35455D;
                border-color: #526987;
            }

            QPushButton:disabled {
                background-color: #263143;
                color: #8491A5;
            }

            QPushButton#secondaryButton {
                background-color: #2B374A;
                min-width: 105px;
            }

            QPushButton#runButton {
                background-color: #2869D8;
                border: 1px solid #397CEB;
                color: #FFFFFF;
                font-size: 14px;
                font-weight: 700;
            }

            QPushButton#runButton:hover {
                background-color: #3479E8;
            }

            QTextEdit#reportArea {
                background-color: #121A27;
                color: #DCE5F1;
                border: 1px solid #344258;
                border-radius: 8px;
                padding: 12px;
                font-family: "Consolas";
                font-size: 11px;
                selection-background-color: #326FD1;
            }

            QScrollArea {
                background-color: #111722;
                border: none;
            }

            QScrollBar:vertical {
                background-color: #151E2B;
                width: 11px;
                margin: 2px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical {
                background-color: #46556C;
                min-height: 28px;
                border-radius: 5px;
            }

            QScrollBar::handle:vertical:hover {
                background-color: #5A6D89;
            }

            QScrollBar:horizontal {
                background-color: #151E2B;
                height: 11px;
                margin: 2px;
                border-radius: 5px;
            }

            QScrollBar::handle:horizontal {
                background-color: #46556C;
                min-width: 28px;
                border-radius: 5px;
            }

            QStatusBar {
                background-color: #151E2B;
                color: #9EABC0;
                border-top: 1px solid #2C3748;
            }
            """
        )
