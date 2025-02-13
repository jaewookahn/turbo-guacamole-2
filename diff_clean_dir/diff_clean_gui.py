import sys
import os
import hashlib
import logging
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QPushButton, QFileDialog, QTextEdit, QVBoxLayout, QWidget, QCheckBox, QProgressBar
)
from PyQt5.QtCore import QThread, pyqtSignal

class FileComparatorThread(QThread):
    progress_signal = pyqtSignal(int)
    log_signal = pyqtSignal(str)
    
    def __init__(self, dir_a, dir_b, dryrun):
        super().__init__()
        self.dir_a = dir_a
        self.dir_b = dir_b
        self.dryrun = dryrun
        self.running = True

    def md5sum(self, file_path):
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def run(self):
        all_files = [os.path.join(root, file) for root, _, files in os.walk(self.dir_a) for file in files]
        total_files = len(all_files)
        deleted_count = 0
        
        for index, file_a in enumerate(all_files):
            if not self.running:
                break
            if file_a.endswith('.DS_Store'):
                continue
            rel_path = os.path.relpath(file_a, self.dir_a)
            file_b = os.path.join(self.dir_b, rel_path)
            
            if os.path.exists(file_b) and os.path.isfile(file_b):
                src_md5sum = self.md5sum(file_a)
                if src_md5sum == self.md5sum(file_b):
                    self.log_signal.emit(f"Identical file: {file_a}")
                    if not self.dryrun:
                        os.remove(file_a)
                        deleted_count += 1
                else:
                    self.log_signal.emit(f"Checksum mismatch: {file_a} {file_b}")
            else:
                self.log_signal.emit(f"File not found in B: {file_b}")
            
            self.progress_signal.emit(int((index + 1) / total_files * 100))
        
        self.log_signal.emit("Comparison complete.")

    def stop(self):
        self.running = False

class FileComparatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()

    def initUI(self):
        self.setWindowTitle("File Comparator")
        self.setGeometry(100, 100, 600, 400)
        
        layout = QVBoxLayout()
        
        self.label_dir_a = QLabel("Directory A: Not Selected")
        self.btn_dir_a = QPushButton("Select Directory A")
        self.btn_dir_a.clicked.connect(self.select_dir_a)
        
        self.label_dir_b = QLabel("Directory B: Not Selected")
        self.btn_dir_b = QPushButton("Select Directory B")
        self.btn_dir_b.clicked.connect(self.select_dir_b)
        
        self.label_log = QLabel("Log File: Not Selected")
        self.btn_log = QPushButton("Select Log File")
        self.btn_log.clicked.connect(self.select_log_file)
        
        self.check_dryrun = QCheckBox("Dry Run (Only Log, Do Not Delete)")
        self.check_dryrun.setChecked(True)
        
        self.btn_start = QPushButton("Start Comparison")
        self.btn_start.clicked.connect(self.start_comparison)
        
        self.btn_stop = QPushButton("Stop Comparison")
        self.btn_stop.clicked.connect(self.stop_comparison)
        self.btn_stop.setEnabled(False)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        
        layout.addWidget(self.label_dir_a)
        layout.addWidget(self.btn_dir_a)
        layout.addWidget(self.label_dir_b)
        layout.addWidget(self.btn_dir_b)
        layout.addWidget(self.label_log)
        layout.addWidget(self.btn_log)
        layout.addWidget(self.check_dryrun)
        layout.addWidget(self.btn_start)
        layout.addWidget(self.btn_stop)
        layout.addWidget(self.progress_bar)
        layout.addWidget(self.log_output)
        
        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        
        self.dir_a = None
        self.dir_b = None
        self.log_file = None
        self.worker_thread = None

    def select_dir_a(self):
        self.dir_a = QFileDialog.getExistingDirectory(self, "Select Directory A")
        if self.dir_a:
            self.label_dir_a.setText(f"Directory A: {self.dir_a}")

    def select_dir_b(self):
        self.dir_b = QFileDialog.getExistingDirectory(self, "Select Directory B")
        if self.dir_b:
            self.label_dir_b.setText(f"Directory B: {self.dir_b}")

    def select_log_file(self):
        self.log_file, _ = QFileDialog.getSaveFileName(self, "Select Log File", "", "Log Files (*.log);;All Files (*)")
        if self.log_file:
            self.label_log.setText(f"Log File: {self.log_file}")

    def log_message(self, message):
        self.log_output.append(message)
        QApplication.processEvents()

    def start_comparison(self):
        if not self.dir_a or not self.dir_b:
            self.log_message("Please select both directories before starting.")
            return
        
        self.worker_thread = FileComparatorThread(self.dir_a, self.dir_b, self.check_dryrun.isChecked())
        self.worker_thread.progress_signal.connect(self.progress_bar.setValue)
        self.worker_thread.log_signal.connect(self.log_message)
        self.worker_thread.start()
        
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

    def stop_comparison(self):
        if self.worker_thread:
            self.worker_thread.stop()
            self.worker_thread = None
        
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ex = FileComparatorApp()
    ex.show()
    sys.exit(app.exec_())
