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


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle('TH_QAQC Analyzer v1.0.0')
        self.resize(1100, 700)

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
        load_button = QPushButton('Load Data')
        run_button = QPushButton('Run Censored Detection')
        table = QTableWidget()

        load_button.clicked.connect(lambda: self.load_file_placeholder('Censored QA Report'))
        run_button.clicked.connect(lambda: self.not_ready_message('Censored Core is not connected yet.'))

        layout.addWidget(title)
        layout.addWidget(load_button)
        layout.addWidget(run_button)
        layout.addWidget(table)

        widget.setLayout(layout)
        return widget

    def load_file_placeholder(self, module_name):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f'Load file for {module_name}',
            '',
            'Excel Files (*.xlsx *.xls);;CSV Files (*.csv);;All Files (*.*)'
        )

        if file_path:
            QMessageBox.information(
                self,
                'File selected',
                f'{module_name} file selected:\\n{file_path}'
            )

    def not_ready_message(self, message):
        QMessageBox.warning(self, 'Not connected yet', message)
