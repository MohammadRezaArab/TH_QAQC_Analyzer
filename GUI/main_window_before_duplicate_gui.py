from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QTabWidget,
    QFileDialog,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox
)

from Core.data_loader import load_table
from Core.censored_detector import build_censored_summary


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('TH_QAQC Analyzer v1.0.0')
        self.resize(1100, 700)

        self.censored_df = None
        self.censored_file_path = None

        self.tabs = QTabWidget()

        self.duplicate_tab = self.build_duplicate_tab()
        self.crm_tab = self.build_crm_tab()
        self.censored_tab = self.build_censored_tab()

        self.tabs.addTab(self.duplicate_tab, 'Duplicate QA/QC')
        self.tabs.addTab(self.crm_tab, 'CRM Z-score')
        self.tabs.addTab(self.censored_tab, 'Censored QA Report')

        self.setCentralWidget(self.tabs)

    def build_duplicate_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('Duplicate QA/QC - Thompson & Howarth / RPD / RSD')
        load_button = QPushButton('Load Duplicate Data')
        run_button = QPushButton('Run Duplicate QA/QC')
        table = QTableWidget()

        load_button.clicked.connect(lambda: self.load_file_placeholder('Duplicate QA/QC'))
        run_button.clicked.connect(lambda: self.not_ready_message('Duplicate QA/QC Core is not connected yet.'))

        layout.addWidget(title)
        layout.addWidget(load_button)
        layout.addWidget(run_button)
        layout.addWidget(table)

        widget.setLayout(layout)
        return widget

    def build_crm_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('CRM QA/QC - Z-score')
        load_button = QPushButton('Load CRM Data')
        run_button = QPushButton('Run CRM Z-score')
        table = QTableWidget()

        load_button.clicked.connect(lambda: self.load_file_placeholder('CRM Z-score'))
        run_button.clicked.connect(lambda: self.not_ready_message('CRM Core is not connected yet.'))

        layout.addWidget(title)
        layout.addWidget(load_button)
        layout.addWidget(run_button)
        layout.addWidget(table)

        widget.setLayout(layout)
        return widget

    def build_censored_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('Censored QA Report - Detection / Flagging / Exclusion Summary')
        self.censored_file_label = QLabel('No file loaded')

        load_button = QPushButton('Load Data')
        run_button = QPushButton('Run Censored Detection')

        self.censored_table = QTableWidget()

        load_button.clicked.connect(self.load_censored_file)
        run_button.clicked.connect(self.run_censored_detection)

        layout.addWidget(title)
        layout.addWidget(self.censored_file_label)
        layout.addWidget(load_button)
        layout.addWidget(run_button)
        layout.addWidget(self.censored_table)

        widget.setLayout(layout)
        return widget

    def load_censored_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Load data for Censored QA Report',
            '',
            'Data Files (*.xlsx *.csv);;Excel Files (*.xlsx);;CSV Files (*.csv)'
        )

        if not file_path:
            return

        try:
            self.censored_df = load_table(file_path)
            self.censored_file_path = file_path

            rows, cols = self.censored_df.shape
            self.censored_file_label.setText(f'Loaded: {file_path}')

            QMessageBox.information(
                self,
                'File loaded',
                f'File loaded successfully.\\nRows: {rows}\\nColumns: {cols}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load file:\\n{str(e)}'
            )

    def run_censored_detection(self):
        if self.censored_df is None:
            QMessageBox.warning(
                self,
                'No file',
                'Please load a CSV or XLSX file first.'
            )
            return

        try:
            candidate_columns = self.get_candidate_element_columns(self.censored_df)

            if not candidate_columns:
                QMessageBox.warning(
                    self,
                    'No columns',
                    'No candidate element columns were found.'
                )
                return

            summary = build_censored_summary(
                self.censored_df,
                candidate_columns
            )

            self.set_table_dataframe(self.censored_table, summary)

            total_censored = int(summary['Censored Count'].sum()) if not summary.empty else 0

            QMessageBox.information(
                self,
                'Censored detection complete',
                f'Censored detection completed.\\nChecked columns: {len(candidate_columns)}\\nTotal censored values: {total_censored}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Detection error',
                f'Censored detection failed:\\n{str(e)}'
            )

    def get_candidate_element_columns(self, df):
        excluded_keywords = [
            'sample',
            'id',
            'date',
            'batch',
            'lab',
            'crm',
            'standard',
            'type',
            'name',
            'comment',
            'remark',
            'description',
            'note'
        ]

        candidate_columns = []

        for col in df.columns:
            lower_col = str(col).lower()

            should_exclude = False

            for keyword in excluded_keywords:
                if keyword in lower_col:
                    should_exclude = True
                    break

            if not should_exclude:
                candidate_columns.append(col)

        return candidate_columns

    def set_table_dataframe(self, table, df):
        table.clear()

        table.setRowCount(len(df))
        table.setColumnCount(len(df.columns))
        table.setHorizontalHeaderLabels([str(col) for col in df.columns])

        for row_idx in range(len(df)):
            for col_idx, col_name in enumerate(df.columns):
                value = df.iloc[row_idx, col_idx]
                item = QTableWidgetItem(str(value))
                table.setItem(row_idx, col_idx, item)

        table.resizeColumnsToContents()

    def load_file_placeholder(self, module_name):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f'Load file for {module_name}',
            '',
            'Excel Files (*.xlsx);;CSV Files (*.csv);;All Files (*.*)'
        )

        if file_path:
            QMessageBox.information(
                self,
                'File selected',
                f'{module_name} file selected:\\n{file_path}'
            )

    def not_ready_message(self, message):
        QMessageBox.warning(self, 'Not connected yet', message)
