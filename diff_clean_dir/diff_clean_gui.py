import sys
import os
import hashlib
import logging
import time
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QLabel, QPushButton, QFileDialog, QTextEdit, QVBoxLayout, QWidget, QCheckBox, QProgressBar
)
from PyQt5.QtCore import QThread, pyqtSignal

class FileComparatorThread(QThread):
    progress_signal = pyqtSignal(int)
    log_signal = pyqtSignal(str)
    progress_detail_signal = pyqtSignal(str)
    finished_signal = pyqtSignal(dict)

    def __init__(self, dir_a, dir_b, dryrun):
        super().__init__()
        self.dir_a = dir_a
        self.dir_b = dir_b
        self.dryrun = dryrun
        self.running = True
        self.matches = []
        self.mismatches = []
        self.not_found = []
        self.deleted_count = 0

    def md5sum(self, file_path):
        hash_md5 = hashlib.md5()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()

    def run(self):
        all_files = [os.path.join(root, file) for root, _, files in os.walk(self.dir_a) for file in files]
        total_files = len(all_files)

        # Calculate total size of all files
        self.log_signal.emit("Calculating total size...")
        total_size = 0
        file_sizes = {}
        for file_path in all_files:
            if not file_path.endswith('.DS_Store'):
                try:
                    size = os.path.getsize(file_path)
                    file_sizes[file_path] = size
                    total_size += size
                except OSError:
                    file_sizes[file_path] = 0

        self.log_signal.emit(f"Total size to process: {self.format_size(total_size)}")

        processed_size = 0
        start_time = time.time()

        for index, file_a in enumerate(all_files):
            if not self.running:
                break
            if file_a.endswith('.DS_Store'):
                continue

            rel_path = os.path.relpath(file_a, self.dir_a)
            file_b = os.path.join(self.dir_b, rel_path)
            file_size = file_sizes.get(file_a, 0)

            if os.path.exists(file_b) and os.path.isfile(file_b):
                src_md5sum = self.md5sum(file_a)
                if src_md5sum == self.md5sum(file_b):
                    self.log_signal.emit(f"Identical file: {file_a}")
                    self.matches.append(rel_path)
                    if not self.dryrun:
                        os.remove(file_a)
                        self.deleted_count += 1
                else:
                    self.log_signal.emit(f"Checksum mismatch: {file_a} {file_b}")
                    self.mismatches.append(rel_path)
            else:
                self.log_signal.emit(f"File not found in B: {file_b}")
                self.not_found.append(rel_path)

            processed_size += file_size
            progress = int((processed_size / total_size * 100)) if total_size > 0 else 0
            self.progress_signal.emit(progress)

            elapsed_time = time.time() - start_time
            if elapsed_time > 0 and processed_size > 0:
                speed_bytes = processed_size / elapsed_time
                remaining_size = total_size - processed_size
                time_left = remaining_size / speed_bytes if speed_bytes > 0 else 0

                detail = f"{progress}% | {self.format_size(processed_size)}/{self.format_size(total_size)} | Speed: {self.format_size(speed_bytes)}/s | ETA: {self.format_time(time_left)}"
                self.progress_detail_signal.emit(detail)

        self.log_signal.emit("Comparison complete.")

        report_data = {
            'total_files': total_files,
            'total_size': total_size,
            'matches': len(self.matches),
            'mismatches': len(self.mismatches),
            'not_found': len(self.not_found),
            'deleted': self.deleted_count,
            'mismatch_list': self.mismatches,
            'not_found_list': self.not_found,
            'dir_a': self.dir_a,
            'dir_b': self.dir_b,
            'dryrun': self.dryrun
        }
        self.finished_signal.emit(report_data)

    def format_time(self, seconds):
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            return f"{hours}h {minutes}m"

    def format_size(self, bytes_size):
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"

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

        self.progress_detail_label = QLabel("Ready to start")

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
        layout.addWidget(self.progress_detail_label)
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
        self.worker_thread.progress_detail_signal.connect(self.update_progress_detail)
        self.worker_thread.finished_signal.connect(self.generate_report)
        self.worker_thread.start()

        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress_detail_label.setText("Starting comparison...")

    def stop_comparison(self):
        if self.worker_thread:
            self.worker_thread.stop()
            self.worker_thread = None

        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        self.progress_detail_label.setText("Stopped")

    def update_progress_detail(self, detail):
        self.progress_detail_label.setText(detail)

    def format_size(self, bytes_size):
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} PB"

    def generate_report(self, report_data):
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"comparison_report_{timestamp}.txt"

        if self.log_file:
            log_dir = os.path.dirname(self.log_file)
            if log_dir:
                report_filename = os.path.join(log_dir, f"comparison_report_{timestamp}.txt")
        else:
            log_dir = "logs"
            if not os.path.exists(log_dir):
                os.makedirs(log_dir)
            report_filename = os.path.join(log_dir, f"comparison_report_{timestamp}.txt")

        try:
            with open(report_filename, 'w') as f:
                f.write("=" * 80 + "\n")
                f.write("DIRECTORY COMPARISON REPORT\n")
                f.write("=" * 80 + "\n\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Directory A: {report_data['dir_a']}\n")
                f.write(f"Directory B: {report_data['dir_b']}\n")
                f.write(f"Mode: {'Dry Run (No Deletions)' if report_data['dryrun'] else 'Live (Files Deleted)'}\n\n")

                f.write("=" * 80 + "\n")
                f.write("SUMMARY\n")
                f.write("=" * 80 + "\n")
                f.write(f"Total files processed:    {report_data['total_files']}\n")
                f.write(f"Total size processed:     {self.format_size(report_data.get('total_size', 0))}\n")
                f.write(f"Matching files:           {report_data['matches']}\n")
                f.write(f"Mismatched files:         {report_data['mismatches']}\n")
                f.write(f"Files not found in Dir B: {report_data['not_found']}\n")
                if not report_data['dryrun']:
                    f.write(f"Files deleted from Dir A: {report_data['deleted']}\n")
                f.write("\n")

                if report_data['mismatch_list']:
                    f.write("=" * 80 + "\n")
                    f.write("MISMATCHED FILES (Different Content)\n")
                    f.write("=" * 80 + "\n")
                    for filepath in report_data['mismatch_list']:
                        f.write(f"  - {filepath}\n")
                    f.write("\n")

                if report_data['not_found_list']:
                    f.write("=" * 80 + "\n")
                    f.write("FILES NOT FOUND IN DIRECTORY B\n")
                    f.write("=" * 80 + "\n")
                    for filepath in report_data['not_found_list']:
                        f.write(f"  - {filepath}\n")
                    f.write("\n")

                f.write("=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")

            self.log_message(f"\n{'='*60}")
            self.log_message(f"Report generated: {report_filename}")
            self.log_message(f"Total: {report_data['total_files']} | Matches: {report_data['matches']} | Mismatches: {report_data['mismatches']} | Not Found: {report_data['not_found']}")
            self.log_message(f"{'='*60}\n")
            self.progress_detail_label.setText(f"Complete! Report saved: {os.path.basename(report_filename)}")

        except Exception as e:
            self.log_message(f"Error generating report: {str(e)}")
            self.progress_detail_label.setText("Complete! (Report generation failed)")

        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    ex = FileComparatorApp()
    ex.show()
    sys.exit(app.exec_())
