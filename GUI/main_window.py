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
import traceback

from PySide6.QtCore import QObject, QThread, Signal, QTimer, Slot, Qt
from PySide6.QtWidgets import QProgressBar
from Core.data_loader import load_table
from Core.censored_detector import build_censored_summary
from Core.duplicate_qaqc import run_duplicate_qaqc
from Core.crm_zscore import run_crm_zscore
from Reports.duplicate_report import export_duplicate_report
from Reports.crm_report import export_crm_report
from Reports.censored_report import export_censored_report
from pathlib import Path
from datetime import datetime
from app_info import (
    APP_NAME,
    APP_VERSION,
    APP_AUTHOR,
    APP_LICENSE,
    GITHUB_URL,
    APP_DESCRIPTION,
    APP_NOTES,
)
class TaskWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, task_function):
        super().__init__()
        self.task_function = task_function

    @Slot()
    def run(self):
        try:
            result = self.task_function()
            self.finished.emit(result)
        except Exception:
            self.failed.emit(traceback.format_exc())
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('TH_QAQC Analyzer v1.0.0')
        self.resize(1100, 700)

        self.censored_df = None
        self.censored_file_path = None
        self.censored_export_dir = ''

        self.duplicate_df = None
        self.duplicate_file_path = None
        self.duplicate_output = None
        self.duplicate_rpd_limit = 20.0

        self.crm_df = None
        self.crm_reference_df = None
        self.crm_file_path = None
        self.crm_reference_file_path = None
        self.crm_output = None
        
        self.duplicate_export_dir = ''
        self.crm_export_dir = ''

        self.tabs = QTabWidget()

        self.duplicate_tab = self.build_duplicate_tab()
        self.crm_tab = self.build_crm_tab()
        self.censored_tab = self.build_censored_tab()

        self.tabs.addTab(self.duplicate_tab, 'Duplicate QA/QC')
        self.tabs.addTab(self.crm_tab, 'CRM Z-score')
        self.tabs.addTab(self.censored_tab, 'Censored QA Report')
        self.about_tab = self.build_about_tab()
        self.tabs.addTab(self.about_tab, 'About')

        self.setCentralWidget(self.tabs)
        self.worker_thread = None
        self.worker = None
        self.setup_global_progress()
        self.current_success_callback = None
        self.current_success_message = "Done"

    def build_duplicate_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('Duplicate QA/QC - Thompson & Howarth / RPD / RSD')
        self.duplicate_file_label = QLabel('No file loaded')
        self.duplicate_settings_label = QLabel('Expected schema: Sample_ID, Duplicate_ID, Element, Element_DUP | RPD Limit = 20%')

        load_button = QPushButton('Load Duplicate Data')
        export_dir_button = QPushButton('Select Export Directory')
        export_dir_button.clicked.connect(self.choose_duplicate_export_directory)

        self.duplicate_export_dir_label = QLabel('No export directory selected')
        self.duplicate_export_dir_label.setWordWrap(True)    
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
        layout.addWidget(export_dir_button)
        layout.addWidget(self.duplicate_export_dir_label)
        layout.addWidget(run_button)
        layout.addWidget(export_button)
        layout.addWidget(self.duplicate_table)

        widget.setLayout(layout)
        return widget

    def build_crm_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('CRM QA/QC - Z-score')
        self.crm_file_label = QLabel('No CRM data file loaded')
        self.crm_reference_file_label = QLabel('No CRM reference file loaded')
        self.crm_settings_label = QLabel(
            'CRM data schema: Sample_ID, CRM_ID, Element columns | '
            'Reference schema: CRM_ID, Element, Certified_Value, Standard_Deviation'
        )

        load_data_button = QPushButton('Load CRM Data')
        load_reference_button = QPushButton('Load CRM Reference')
        export_dir_button = QPushButton('Select Export Directory')
        export_dir_button.clicked.connect(self.choose_crm_export_directory)

        self.crm_export_dir_label = QLabel('No export directory selected')
        self.crm_export_dir_label.setWordWrap(True)
        run_button = QPushButton('Run CRM Z-score')
        export_button = QPushButton('Export CRM Report')

        self.crm_table = QTableWidget()

        load_data_button.clicked.connect(self.load_crm_file)
        load_reference_button.clicked.connect(self.load_crm_reference_file)
        run_button.clicked.connect(self.run_crm_analysis)
        export_button.clicked.connect(self.export_crm_analysis)

        layout.addWidget(title)
        layout.addWidget(self.crm_settings_label)
        layout.addWidget(self.crm_file_label)
        layout.addWidget(self.crm_reference_file_label)
        layout.addWidget(load_data_button)
        layout.addWidget(load_reference_button)
        layout.addWidget(export_dir_button)
        layout.addWidget(self.crm_export_dir_label)
        layout.addWidget(run_button)
        layout.addWidget(export_button)
        layout.addWidget(self.crm_table)

        widget.setLayout(layout)
        return widget

    def build_censored_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel('Censored QA Report - Detection / Flagging / Exclusion Summary')
        self.censored_file_label = QLabel('No file loaded')

        load_button = QPushButton('Load Data')
        run_button = QPushButton('Run Censored Detection')
        export_dir_button = QPushButton('Select Export Directory')
        export_dir_button.clicked.connect(self.choose_censored_export_directory)

        self.censored_export_dir_label = QLabel('No export directory selected')
        self.censored_export_dir_label.setWordWrap(True)

        export_button = QPushButton('Export Censored Report')
        export_button.clicked.connect(self.export_censored_analysis)

        self.censored_table = QTableWidget()

        load_button.clicked.connect(self.load_censored_file)
        run_button.clicked.connect(self.run_censored_detection)

        layout.addWidget(title)
        layout.addWidget(load_button)
        layout.addWidget(self.censored_file_label)
        layout.addWidget(export_dir_button)
        layout.addWidget(self.censored_export_dir_label)
        layout.addWidget(run_button)
        layout.addWidget(export_button)
        layout.addWidget(self.censored_table)
        

        widget.setLayout(layout)
        return widget

    def build_about_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        title = QLabel(f"<h2>{APP_NAME}</h2>")
        title.setTextFormat(Qt.RichText)

        version = QLabel(f"<b>Version:</b> {APP_VERSION}")
        version.setTextFormat(Qt.RichText)

        author = QLabel(f"<b>Author:</b> {APP_AUTHOR}")
        author.setTextFormat(Qt.RichText)

        license_label = QLabel(f"<b>License:</b> {APP_LICENSE}")
        license_label.setTextFormat(Qt.RichText)

        github = QLabel(
            f'<b>GitHub:</b> <a href="{GITHUB_URL}">{GITHUB_URL}</a>'
        )
        github.setTextFormat(Qt.RichText)
        github.setOpenExternalLinks(True)
        github.setWordWrap(True)

        description = QLabel(APP_DESCRIPTION)
        description.setWordWrap(True)

        notes = QLabel(APP_NOTES)
        notes.setWordWrap(True)

        layout.addWidget(title)
        layout.addSpacing(10)
        layout.addWidget(version)
        layout.addWidget(author)
        layout.addWidget(license_label)
        layout.addWidget(github)
        layout.addSpacing(15)
        layout.addWidget(QLabel("<b>Description:</b>"))
        layout.addWidget(description)
        layout.addSpacing(15)
        layout.addWidget(QLabel("<b>Note:</b>"))
        layout.addWidget(notes)
        layout.addStretch()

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
                f'File loaded successfully.\nRows: {rows}\nColumns: {cols}\nDetected elements: {element_columns}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load duplicate file:\n{str(e)}'
            )


    def run_duplicate_analysis(self):
        if self.duplicate_df is None:
            QMessageBox.warning(
                self,
                'No file',
                'Please load a CSV or XLSX duplicate file first.'
            )
            return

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

        # Keep local copies before starting the worker thread.
        # Do not access GUI widgets inside task().
        duplicate_df = self.duplicate_df.copy()
        columns_to_process = element_columns.copy()
        rpd_limit = self.duplicate_rpd_limit

        def task():
            output = run_duplicate_qaqc(
                df=duplicate_df,
                sample_id_col='Sample_ID',
                duplicate_id_col='Duplicate_ID',
                element_columns=columns_to_process,
                rpd_limit=rpd_limit,
                duplicate_suffix='_DUP'
            )

            return {
                'output': output,
                'detected_elements_count': len(columns_to_process),
                'rpd_limit': rpd_limit,
            }

        def on_success(result):
            self.duplicate_output = result['output']

            duplicate_summary = self.duplicate_output['duplicate_summary']
            self.set_table_dataframe(self.duplicate_table, duplicate_summary)

            QMessageBox.information(
                self,
                'Duplicate QA/QC complete',
                (
                    'Duplicate QA/QC completed.\n'
                    f"Detected elements: {result['detected_elements_count']}\n"
                    f"RPD Limit: {result['rpd_limit']}%"
                )
            )

        self.run_background_task(
            message='Processing Duplicate QA/QC...',
            task_function=task,
            success_callback=on_success,
            success_message='Duplicate QA/QC completed'
        )

    def export_duplicate_analysis(self):
        if self.duplicate_output is None:
            QMessageBox.warning(
                self,
                'No Duplicate Results',
                'Please run duplicate QA/QC analysis before exporting the report.'
            )
            return

        if not self.duplicate_export_dir:
            QMessageBox.warning(
                self,
                'No Export Directory',
                'Please select an export directory before exporting the duplicate report.'
            )
            self.choose_duplicate_export_directory()

            if not self.duplicate_export_dir:
                return

        # Read GUI/main-thread state before starting the worker.
        duplicate_output = self.duplicate_output
        duplicate_export_dir = self.duplicate_export_dir
        duplicate_file_path = self.duplicate_file_path
        rpd_limit = self.duplicate_rpd_limit

        export_dir = Path(duplicate_export_dir)

        input_stem = 'Duplicate_QAQC'
        if duplicate_file_path:
            input_stem = Path(duplicate_file_path).stem

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_name = f'{input_stem}_Duplicate_QAQC_Report_{timestamp}.xlsx'
        report_path = export_dir / report_name

        def task():
            exported_report_path = export_duplicate_report(
                output=duplicate_output,
                output_path=str(report_path),
                input_file=duplicate_file_path,
                rpd_limit=rpd_limit,
                include_plots=True,
                mean_rpd_threshold=rpd_limit
            )

            report_path_obj = Path(exported_report_path)
            plots_dir = report_path_obj.parent / f'{report_path_obj.stem}_plots'

            return {
                'exported_report_path': exported_report_path,
                'plots_dir': str(plots_dir),
            }

        def on_success(result):
            QMessageBox.information(
                self,
                'Duplicate Report Exported',
                (
                    'Duplicate QA/QC report was exported successfully.\n\n'
                    f"Excel report:\n{result['exported_report_path']}\n\n"
                    f"Plot folder:\n{result['plots_dir']}"
                )
            )

        self.run_background_task(
            message='Exporting Duplicate QA/QC report...',
            task_function=task,
            success_callback=on_success,
            success_message='Duplicate report exported'
        )

    def load_crm_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Load CRM data file',
            '',
            'Data Files (*.xlsx *.csv);;Excel Files (*.xlsx);;CSV Files (*.csv)'
        )

        if not file_path:
            return

        try:
            self.crm_df = load_table(file_path)
            self.crm_file_path = file_path
            self.crm_output = None

            rows, cols = self.crm_df.shape
            self.crm_file_label.setText(f'CRM data loaded: {file_path}')

            QMessageBox.information(
                self,
                'CRM data loaded',
                f'CRM data loaded successfully.\nRows: {rows}\nColumns: {cols}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load CRM data file:\n{str(e)}'
            )

    def load_crm_reference_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            'Load CRM reference file',
            '',
            'Data Files (*.xlsx *.csv);;Excel Files (*.xlsx);;CSV Files (*.csv)'
        )

        if not file_path:
            return

        try:
            self.crm_reference_df = load_table(file_path)
            self.crm_reference_file_path = file_path
            self.crm_output = None

            rows, cols = self.crm_reference_df.shape
            self.crm_reference_file_label.setText(f'CRM reference loaded: {file_path}')

            QMessageBox.information(
                self,
                'CRM reference loaded',
                f'CRM reference loaded successfully.\nRows: {rows}\nColumns: {cols}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load CRM reference file:\n{str(e)}'
            )

    def run_crm_analysis(self):
        if self.crm_df is None:
            QMessageBox.warning(
                self,
                'No CRM data',
                'Please load the CRM data file first.'
            )
            return

        if self.crm_reference_df is None:
            QMessageBox.warning(
                self,
                'No CRM reference',
                'Please load the CRM reference file first.'
            )
            return

        try:
            required_data_columns = ['Sample_ID', 'CRM_ID']

            for col in required_data_columns:
                if col not in self.crm_df.columns:
                    QMessageBox.warning(
                        self,
                        'Missing required column',
                        f'Missing required CRM data column: {col}'
                    )
                    return

            required_reference_columns = [
                'CRM_ID',
                'Element',
                'Certified_Value',
                'Standard_Deviation'
            ]

            for col in required_reference_columns:
                if col not in self.crm_reference_df.columns:
                    QMessageBox.warning(
                        self,
                        'Missing required reference column',
                        f'Missing required CRM reference column: {col}'
                    )
                    return

            element_columns = self.get_crm_element_columns(
                self.crm_df,
                self.crm_reference_df
            )

            if not element_columns:
                QMessageBox.warning(
                    self,
                    'No elements',
                    'No matching element columns were found between CRM data and CRM reference.'
                )
                return

            self.crm_output = run_crm_zscore(
                df=self.crm_df,
                reference_df=self.crm_reference_df,
                sample_id_col='Sample_ID',
                crm_id_col='CRM_ID',
                element_columns=element_columns
            )

            crm_summary = self.crm_output['crm_summary']
            self.set_table_dataframe(self.crm_table, crm_summary)

            QMessageBox.information(
                self,
                'CRM Z-score complete',
                f'CRM Z-score completed.\nDetected elements: {element_columns}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'CRM Z-score error',
                f'CRM Z-score failed:\n{str(e)}'
            )

    def choose_duplicate_export_directory(self):
        directory = QFileDialog.getExistingDirectory(
            self,
            'Select Duplicate QA/QC Export Directory',
            ''
        )

        if not directory:
            return

        self.duplicate_export_dir = directory

        if hasattr(self, 'duplicate_export_dir_label'):
            self.duplicate_export_dir_label.setText(directory)

    def choose_crm_export_directory(self):
        directory = QFileDialog.getExistingDirectory(
            self,
            'Select CRM Z-score Export Directory',
            ''
        )

        if not directory:
            return

        self.crm_export_dir = directory

        if hasattr(self, 'crm_export_dir_label'):
            self.crm_export_dir_label.setText(directory)


    def export_crm_analysis(self):
        if self.crm_output is None:
            QMessageBox.warning(
                self,
                'No CRM Results',
                'Please run CRM Z-score analysis before exporting the report.'
            )
            return

        if not self.crm_export_dir:
            QMessageBox.warning(
                self,
                'No Export Directory',
                'Please select an export directory before exporting the CRM report.'
            )
            self.choose_crm_export_directory()

            if not self.crm_export_dir:
                return

        crm_output = self.crm_output
        crm_export_dir = self.crm_export_dir
        crm_file_path = self.crm_file_path
        crm_reference_file_path = self.crm_reference_file_path

        export_dir = Path(crm_export_dir)

        input_stem = 'CRM_Zscore'
        if crm_file_path:
            input_stem = Path(crm_file_path).stem

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        report_name = f'{input_stem}_CRM_Zscore_Report_{timestamp}.xlsx'
        report_path = export_dir / report_name

        def task():
            exported_report_path = export_crm_report(
                output=crm_output,
                output_path=str(report_path),
                input_file=crm_file_path,
                reference_file=crm_reference_file_path,
                include_plots=True
            )

            report_path_obj = Path(exported_report_path)
            plots_dir = report_path_obj.parent / f'{report_path_obj.stem}_plots'

            return {
                'exported_report_path': exported_report_path,
                'plots_dir': str(plots_dir),
            }

        def on_success(result):
            QMessageBox.information(
                self,
                'CRM Report Exported',
                (
                    'CRM Z-score report was exported successfully.\n\n'
                    f"Excel report:\n{result['exported_report_path']}\n\n"
                    f"Plot folder:\n{result['plots_dir']}"
                )
            )

        self.run_background_task(
            message='Exporting CRM Z-score report...',
            task_function=task,
            success_callback=on_success,
            success_message='CRM report exported'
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

    def get_crm_element_columns(self, crm_df, reference_df):
        reference_elements = []

        if 'Element' in reference_df.columns:
            reference_elements = [
                str(value).strip()
                for value in reference_df['Element'].dropna().unique()
            ]

        element_columns = []

        for element in reference_elements:
            if element in crm_df.columns:
                element_columns.append(element)

        return element_columns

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
                f'File loaded successfully.\nRows: {rows}\nColumns: {cols}'
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                'Load error',
                f'Could not load file:\n{str(e)}'
            )

    def run_censored_detection(self):
        if self.censored_df is None:
            QMessageBox.warning(
                self,
                'No file',
                'Please load a CSV or XLSX file first.'
            )
            return

        candidate_columns = self.get_candidate_element_columns(self.censored_df)

        if not candidate_columns:
            QMessageBox.warning(
                self,
                'No columns',
                'No candidate element columns were found.'
            )
            return

        # Keep local references before starting the background task.
        # Do not access GUI widgets inside the worker thread.
        censored_df = self.censored_df.copy()
        columns_to_check = candidate_columns.copy()

        def task():
            summary = build_censored_summary(
                censored_df,
                columns_to_check
            )

            total_censored = int(summary['Censored Count'].sum()) if not summary.empty else 0

            return {
                'summary': summary,
                'checked_columns_count': len(columns_to_check),
                'total_censored': total_censored,
            }

        def on_success(result):
            summary = result['summary']
            checked_columns_count = result['checked_columns_count']
            total_censored = result['total_censored']

            self.show_info_message(
                'Censored detection complete',
                (
                    'Censored detection completed.\n\n'
                    f'Checked columns: {checked_columns_count}\n'
                    f'Total censored values: {total_censored}'
                )
            )

        self.run_background_task(
            message='Processing Censored QA Report...',
            task_function=task,
            success_callback=on_success,
            success_message='Censored QA Report completed'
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
                f'{module_name} file selected:\n{file_path}'
            )

    def not_ready_message(self, message):
        QMessageBox.warning(self, 'Not connected yet', message)

    def choose_censored_export_directory(self):
        directory = QFileDialog.getExistingDirectory(
            self,
            'Select Censored QA Report Export Directory',
            ''
        )

        if not directory:
            return

        self.censored_export_dir = directory

        if hasattr(self, 'censored_export_dir_label'):
            self.censored_export_dir_label.setText(directory)

    def get_sample_id_column(self, df):
        if df is None:
            return None

        candidate_names = [
            'Sample_ID',
            'Sample ID',
            'SampleID',
            'sample_id',
            'sample id',
            'sampleid',
            'ID',
            'id'
        ]

        for candidate in candidate_names:
            if candidate in df.columns:
                return candidate

        return None
 
    def export_censored_analysis(self):
        if self.censored_df is None:
            QMessageBox.warning(
                self,
                'No Censored Data',
                'Please load a file before exporting the censored QA report.'
            )
            return

        if not self.censored_export_dir:
            QMessageBox.warning(
                self,
                'No Export Directory',
                'Please select an export directory before exporting the censored QA report.'
            )
            self.choose_censored_export_directory()

            if not self.censored_export_dir:
                return

        try:
            export_dir = Path(self.censored_export_dir)

            input_stem = 'Censored_QA'
            if self.censored_file_path:
                input_stem = Path(self.censored_file_path).stem

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_name = f'{input_stem}_Censored_QA_Report_{timestamp}.xlsx'
            report_path = export_dir / report_name

            candidate_columns = self.get_candidate_element_columns(self.censored_df)
            sample_id_col = self.get_sample_id_column(self.censored_df)

            exported_report_path = export_censored_report(
                df=self.censored_df,
                output_path=str(report_path),
                candidate_columns=candidate_columns,
                input_file=self.censored_file_path,
                sample_id_col=sample_id_col,
                include_plot=True
            )

            report_path_obj = Path(exported_report_path)
            plots_dir = report_path_obj.parent / f'{report_path_obj.stem}_plots'

            QMessageBox.information(
                self,
                'Censored Report Exported',
                (
                    'Censored QA report was exported successfully.\n\n'
                    f'Excel report:\n{exported_report_path}\n\n'
                    f'Plot folder:\n{plots_dir}'
                )
            )

        except Exception as error:
            QMessageBox.critical(
                self,
                'Export Error',
                f'Failed to export censored QA report:\n{error}'
            )
    def setup_global_progress(self):
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setMinimumWidth(220)

        self.statusBar().addPermanentWidget(self.progress_bar)
        self.statusBar().showMessage("Ready")
    def show_info_message(self, title, text):
        message_box = QMessageBox(self)
        message_box.setIcon(QMessageBox.Information)
        message_box.setWindowTitle(title)
        message_box.setText(text)
        message_box.setStandardButtons(QMessageBox.Ok)
        message_box.setDefaultButton(QMessageBox.Ok)
        message_box.setMinimumWidth(420)
        message_box.exec()

    def set_busy(self, message):
        self.progress_bar.setRange(0, 0)  # busy / indeterminate mode
        self.progress_bar.setVisible(True)
        self.statusBar().showMessage(message)

        # Disable tabs only, not the whole window/status bar.
        self.tabs.setEnabled(False)
        
        
    def run_background_task(
        self,
        message,
        task_function,
        success_callback,
        success_message="Done"
    ):
        if self.worker_thread is not None:
            QMessageBox.warning(
                self,
                "Task already running",
                "Another task is already running. Please wait until it finishes."
            )
            return

        self.current_success_callback = success_callback
        self.current_success_message = success_message

        self.set_busy(message)

        self.worker_thread = QThread()
        self.worker = TaskWorker(task_function)
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)

        # Force queued connection so GUI updates happen in the main thread.
        self.worker.finished.connect(
            self.on_background_task_finished,
            Qt.QueuedConnection
        )
        self.worker.failed.connect(
            self.on_background_task_failed,
            Qt.QueuedConnection
        )

        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.finished.connect(self.clear_background_worker)

        # Give Qt a moment to repaint the progress bar before starting work.
        QTimer.singleShot(50, self.worker_thread.start)


    @Slot(object)
    def on_background_task_finished(self, result):
        success_callback = self.current_success_callback
        success_message = self.current_success_message

        self.set_ready(success_message)

        if self.worker_thread is not None:
            self.worker_thread.quit()

        if success_callback is not None:
            success_callback(result)


    @Slot(str)
    def on_background_task_failed(self, error_text):
        self.set_ready("Failed")

        if self.worker_thread is not None:
            self.worker_thread.quit()

        QMessageBox.critical(
            self,
            "Processing Error",
            error_text
        )


    @Slot()
    def clear_background_worker(self):
        self.worker = None
        self.worker_thread = None
        self.current_success_callback = None
        self.current_success_message = "Done"


    def handle_background_error(self, error_text):
        self.set_ready("Failed")
        QMessageBox.critical(self, "Processing Error", error_text)

    def set_ready(self, message="Ready"):
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)
        self.statusBar().showMessage(message)

        self.tabs.setEnabled(True)




        def on_finished(result):
            try:
                self.set_ready(success_message)
                success_callback(result)
            finally:
                self.worker_thread.quit()

        def on_failed(error_text):
            self.set_ready("Failed")
            QMessageBox.critical(self, "Processing Error", error_text)
            self.worker_thread.quit()

        self.worker.finished.connect(on_finished)
        self.worker.failed.connect(on_failed)

        self.worker_thread.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)
        self.worker_thread.finished.connect(self.clear_background_worker)

        # Give Qt a tiny moment to repaint the progress bar before heavy work starts.
        QTimer.singleShot(50, self.worker_thread.start)

