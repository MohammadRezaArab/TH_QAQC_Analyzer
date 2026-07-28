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
from Core.duplicate_qaqc import run_duplicate_qaqc
from Reports.duplicate_report import export_duplicate_report


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('TH_QAQC Analyzer v1.0.0')
        self.resize(1100, 700)

        self.censored_df = None
        self.censored_file_path = None

        self.duplicate_df = None
        self.duplicate_file_path = None
        self.duplicate_output = None
        self.duplicate_rpd_limit = 20.0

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
        self.duplicate_file_label = QLabel('No file loaded')
        self.duplicate_settings_label = QLabel('Expected schema: Sample_ID, Duplicate_ID, Element, Element_DUP | RPD Limit = 20%')

        load_button = QPushButton('Load Duplicate Data')
        run_button = QPushButton('Run Duplicate QA/QC')
        export_button = QPushButton('Export Duplicate Report')

        self.duplicate_table = QTableWidget()

        load_button.clicked.connect(self.load_duplicate_file)
        run_button.clicked.connect(self.run_duplicate_analysis)
        export_button.clicked.connect(self.export_duplicate_analysis)

        layout.addWidget(title)
        layout.addWidget(self.duplicate_settings_label)
        layout.addWidget(self.duplicate_file_label)
        layout.addWidget(load_button)
        layout.addWidget(run_button)
        layout.addWidget(export_button)
        layout.addWidget(self.duplicate_table)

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

    def load_duplicate_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Load data for Duplicate QA/QC',
            '',
            'Data Files (*.xlsx *.csv);;Excel Files (*.xlsx);;CSV Files (*.csv)'
        )

        if not file_path:
            return

        try:
            self.duplicate_df = load_table(file_path)
            self.duplicate_file_path = file_path
            self.duplicate_output = None

            rows, cols = self.duplicate_df.shape
            self.duplicate_file_label.setText(f'Loaded: {file_path}')

            element_columns = self.get_duplicate_element_columns(self.duplicate_df)

            QMessageBox.information(
                self,
                'Duplicate file loaded',
                f'File loaded successfully.\\nRows: {rows}\\nColumns: {cols}\\nDetected elements: {element_columns}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load duplicate file:\\n{str(e)}'
            )

    def run_duplicate_analysis(self):
        if self.duplicate_df is None:
            QMessageBox.warning(
                self,
                'No file',
                'Please load a CSV or XLSX duplicate file first.'
            )
            return

        try:
            required_columns = ['Sample_ID', 'Duplicate_ID']

            for col in required_columns:
                if col not in self.duplicate_df.columns:
                    QMessageBox.warning(
                        self,
                        'Missing required column',
                        f'Missing required column: {col}'
                    )
                    return

            element_columns = self.get_duplicate_element_columns(self.duplicate_df)

            if not element_columns:
                QMessageBox.warning(
                    self,
                    'No duplicate pairs',
                    'No Element + Element_DUP column pairs were found.'
                )
                return

            self.duplicate_output = run_duplicate_qaqc(
                df=self.duplicate_df,
                sample_id_col='Sample_ID',
                duplicate_id_col='Duplicate_ID',
                element_columns=element_columns,
                rpd_limit=self.duplicate_rpd_limit,
                duplicate_suffix='_DUP'
            )

            duplicate_summary = self.duplicate_output['duplicate_summary']
            self.set_table_dataframe(self.duplicate_table, duplicate_summary)

            QMessageBox.information(
                self,
                'Duplicate QA/QC complete',
                f'Duplicate QA/QC completed.\\nDetected elements: {len(element_columns)}\\nRPD Limit: {self.duplicate_rpd_limit}%'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Duplicate QA/QC error',
                f'Duplicate QA/QC failed:\\n{str(e)}'
            )

    def export_duplicate_analysis(self):
        if self.duplicate_output is None:
            QMessageBox.warning(
                self,
                'No results',
                'Please run Duplicate QA/QC before exporting.'
            )
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            'Save Duplicate QA/QC Report',
            'Outputs/duplicate_qaqc_report.xlsx',
            'Excel Files (*.xlsx)'
        )

        if not file_path:
            return

        try:
            saved_path = export_duplicate_report(
                output=self.duplicate_output,
                output_path=file_path,
                input_file=self.duplicate_file_path or '',
                rpd_limit=self.duplicate_rpd_limit
            )

            QMessageBox.information(
                self,
                'Export complete',
                f'Duplicate report exported successfully:\\n{saved_path}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Export error',
                f'Could not export duplicate report:\\n{str(e)}'
            )

    def get_duplicate_element_columns(self, df):
        elements = []

        for col in df.columns:
            col_text = str(col)

            if not col_text.endswith('_DUP'):
                continue

            base_element = col_text[:-4]

            if base_element in df.columns:
                elements.append(base_element)

        return elements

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
