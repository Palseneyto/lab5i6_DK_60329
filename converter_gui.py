import sys
import os
import json
import yaml
import xml.etree.ElementTree as ET
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QFileDialog, 
    QProgressBar, QMessageBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from converter_core import convert_file, load_json, load_yaml, load_xml, ConversionError

# Custom QSS styling for a beautiful, premium dark mode appearance
DARK_THEME_STYLE = """
QMainWindow {
    background-color: #121214;
}

QWidget {
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    font-size: 13px;
    color: #e1e1e6;
}

QLabel {
    color: #a8a8b2;
    font-weight: 600;
}

QLineEdit {
    background-color: #1a1a1e;
    border: 1px solid #2c2c35;
    border-radius: 6px;
    padding: 8px 12px;
    color: #ffffff;
}

QLineEdit:focus {
    border: 1px solid #7c4dff;
}

QLineEdit:read-only {
    color: #888888;
    background-color: #141416;
}

QPushButton {
    background-color: #25252e;
    color: #ffffff;
    border: 1px solid #32323f;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #32323f;
    border-color: #444455;
}

QPushButton:pressed {
    background-color: #1a1a24;
}

QPushButton#btnConvert {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c4dff, stop:1 #651fff);
    color: #ffffff;
    border: none;
    font-size: 14px;
    font-weight: bold;
    padding: 12px 24px;
    border-radius: 8px;
}

QPushButton#btnConvert:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9166ff, stop:1 #7c3aed);
}

QPushButton#btnConvert:pressed {
    background: #651fff;
}

QPushButton#btnConvert:disabled {
    background-color: #1e1e24;
    color: #666666;
    border: 1px solid #282830;
}

QTextEdit {
    background-color: #18181c;
    border: 1px solid #25252e;
    border-radius: 8px;
    padding: 10px;
    color: #f1f1f1;
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 12px;
}

QProgressBar {
    background-color: #1a1a1e;
    border: 1px solid #2c2c35;
    border-radius: 6px;
    text-align: center;
    color: #ffffff;
    font-weight: bold;
    height: 18px;
}

QProgressBar::chunk {
    background-color: #7c4dff;
    border-radius: 5px;
}
"""

class LoadWorker(QThread):
    """Asynchronous worker to load, validate and format file contents."""
    finished = pyqtSignal(object, str, str)  # data object, formatted string, file path
    error = pyqtSignal(str)                  # error message
    
    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path
        
    def run(self):
        try:
            if not os.path.exists(self.file_path):
                raise FileNotFoundError(f"File not found: {self.file_path}")
                
            ext = os.path.splitext(self.file_path.lower())[1]
            
            if ext == ".json":
                data = load_json(self.file_path)
                formatted = json.dumps(data, indent=4, ensure_ascii=False)
            elif ext in (".yml", ".yaml"):
                data = load_yaml(self.file_path)
                formatted = yaml.safe_dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)
            elif ext == ".xml":
                data = load_xml(self.file_path)
                # Formatted XML for preview
                tree = ET.parse(self.file_path)
                root = tree.getroot()
                try:
                    ET.indent(root, space="  ")
                except Exception:
                    pass
                formatted = ET.tostring(root, encoding='utf-8').decode('utf-8')
            else:
                raise ConversionError(f"Unsupported format extension: {ext}")
                
            self.finished.emit(data, formatted, self.file_path)
        except Exception as e:
            self.error.emit(str(e))

class ConversionWorker(QThread):
    """Asynchronous worker to perform file format conversion and write to disk."""
    finished = pyqtSignal(str, str)  # output file path, formatted output contents
    error = pyqtSignal(str)          # error message
    
    def __init__(self, src_path: str, dest_path: str):
        super().__init__()
        self.src_path = src_path
        self.dest_path = dest_path
        
    def run(self):
        try:
            # Run conversion
            convert_file(self.src_path, self.dest_path)
            
            # Load the newly created file to get a preview of it
            ext = os.path.splitext(self.dest_path.lower())[1]
            if ext == ".json":
                data = load_json(self.dest_path)
                formatted = json.dumps(data, indent=4, ensure_ascii=False)
            elif ext in (".yml", ".yaml"):
                data = load_yaml(self.dest_path)
                formatted = yaml.safe_dump(data, default_flow_style=False, sort_keys=False, allow_unicode=True)
            elif ext == ".xml":
                tree = ET.parse(self.dest_path)
                root = tree.getroot()
                try:
                    ET.indent(root, space="  ")
                except Exception:
                    pass
                formatted = ET.tostring(root, encoding='utf-8').decode('utf-8')
            else:
                formatted = "[Success, but preview is not supported for this extension]"
                
            self.finished.emit(self.dest_path, formatted)
        except Exception as e:
            self.error.emit(str(e))


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Data Converter & Validator (Lab 5 & 6 Final Project)")
        self.resize(1100, 750)
        self.setStyleSheet(DARK_THEME_STYLE)
        
        self.src_file_path = ""
        self.dest_file_path = ""
        
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # Header title
        title_label = QLabel("DATA CONVERTER & VALIDATOR")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #ffffff; letter-spacing: 1px;")
        main_layout.addWidget(title_label)
        
        # Horizontal Split Panel
        panels_layout = QHBoxLayout()
        panels_layout.setSpacing(20)
        
        # Left Panel (Source File)
        left_layout = QVBoxLayout()
        left_layout.setSpacing(8)
        
        lbl_source = QLabel("SOURCE FILE (.json, .yml, .yaml, .xml)")
        left_layout.addWidget(lbl_source)
        
        src_path_layout = QHBoxLayout()
        self.txt_source_path = QLineEdit()
        self.txt_source_path.setReadOnly(True)
        self.txt_source_path.setPlaceholderText("Select source file to convert...")
        btn_browse_src = QPushButton("Browse...")
        btn_browse_src.clicked.connect(self.browse_source)
        src_path_layout.addWidget(self.txt_source_path)
        src_path_layout.addWidget(btn_browse_src)
        left_layout.addLayout(src_path_layout)
        
        lbl_src_preview = QLabel("File Preview & Syntax Validation")
        left_layout.addWidget(lbl_src_preview)
        
        self.txt_src_preview = QTextEdit()
        self.txt_src_preview.setReadOnly(True)
        self.txt_src_preview.setPlaceholderText("Source file contents will be loaded here...")
        left_layout.addWidget(self.txt_src_preview)
        
        # Right Panel (Destination File)
        right_layout = QVBoxLayout()
        right_layout.setSpacing(8)
        
        lbl_dest = QLabel("DESTINATION FILE (.json, .yml, .yaml, .xml)")
        right_layout.addWidget(lbl_dest)
        
        dest_path_layout = QHBoxLayout()
        self.txt_dest_path = QLineEdit()
        self.txt_dest_path.setReadOnly(True)
        self.txt_dest_path.setPlaceholderText("Select output file target path...")
        btn_browse_dest = QPushButton("Browse...")
        btn_browse_dest.clicked.connect(self.browse_destination)
        dest_path_layout.addWidget(self.txt_dest_path)
        dest_path_layout.addWidget(btn_browse_dest)
        right_layout.addLayout(dest_path_layout)
        
        lbl_dest_preview = QLabel("Converted File Preview")
        right_layout.addWidget(lbl_dest_preview)
        
        self.txt_dest_preview = QTextEdit()
        self.txt_dest_preview.setReadOnly(True)
        self.txt_dest_preview.setPlaceholderText("Converted output preview will appear here upon conversion...")
        right_layout.addWidget(self.txt_dest_preview)
        
        # Add layouts to horizontal pane
        panels_layout.addLayout(left_layout, 1)
        panels_layout.addLayout(right_layout, 1)
        main_layout.addLayout(panels_layout)
        
        # Logs / Console Console
        lbl_logs = QLabel("SYSTEM MESSAGES & LOGS")
        main_layout.addWidget(lbl_logs)
        
        self.txt_logs = QTextEdit()
        self.txt_logs.setReadOnly(True)
        self.txt_logs.setMaximumHeight(100)
        self.txt_logs.setPlaceholderText("Ready.")
        main_layout.addWidget(self.txt_logs)
        
        # Progress Bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(False)
        main_layout.addWidget(self.progress_bar)
        
        # Action Panel
        actions_layout = QHBoxLayout()
        self.btn_convert = QPushButton("Convert & Save")
        self.btn_convert.setObjectName("btnConvert")
        self.btn_convert.setEnabled(False)
        self.btn_convert.clicked.connect(self.perform_conversion)
        
        actions_layout.addStretch()
        actions_layout.addWidget(self.btn_convert)
        main_layout.addLayout(actions_layout)
        
    def log(self, message: str, is_error: bool = False):
        color = "#ff5555" if is_error else "#00ff7f" if "Success" in message else "#cccccc"
        log_html = f"<span style='color: {color};'>&gt; {message}</span>"
        self.txt_logs.append(log_html)
        
    def browse_source(self):
        file_filter = "Data Files (*.json *.yml *.yaml *.xml);;JSON Files (*.json);;YAML Files (*.yml *.yaml);;XML Files (*.xml)"
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Source File", "", file_filter)
        
        if file_path:
            self.src_file_path = file_path
            self.txt_source_path.setText(file_path)
            self.txt_src_preview.clear()
            self.txt_dest_preview.clear()
            self.btn_convert.setEnabled(False)
            
            # Start Async Loading (Task 9)
            self.log(f"Asynchronously loading and validating: {os.path.basename(file_path)}...")
            self.progress_bar.setRange(0, 0)  # Indeterminate progress animation
            
            self.load_worker = LoadWorker(file_path)
            self.load_worker.finished.connect(self.on_load_success)
            self.load_worker.error.connect(self.on_load_error)
            self.load_worker.start()
            
    def on_load_success(self, data, formatted_text, file_path):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.txt_src_preview.setPlainText(formatted_text)
        self.log(f"File loaded successfully and verified! Format: {os.path.splitext(file_path)[1]}")
        self.check_ready_state()
        
    def on_load_error(self, error_msg):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.txt_src_preview.setPlainText(f"--- PARSING / SYNTAX ERROR ---\n\n{error_msg}")
        self.log(f"Parsing Error: {error_msg}", is_error=True)
        self.btn_convert.setEnabled(False)
        QMessageBox.critical(self, "Syntax Validation Error", f"The file has syntax errors and could not be validated:\n\n{error_msg}")
        
    def browse_destination(self):
        # Infer default extension based on source if selected
        default_ext = ""
        if self.src_file_path:
            src_ext = os.path.splitext(self.src_file_path.lower())[1]
            if src_ext == ".json":
                default_ext = "yaml"
            else:
                default_ext = "json"
                
        file_filter = "JSON Files (*.json);;YAML Files (*.yml *.yaml);;XML Files (*.xml)"
        file_path, _ = QFileDialog.getSaveFileName(self, "Select Output File Path", f"converted_output.{default_ext}", file_filter)
        
        if file_path:
            self.dest_file_path = file_path
            self.txt_dest_path.setText(file_path)
            self.txt_dest_preview.clear()
            self.check_ready_state()
            
    def check_ready_state(self):
        if self.src_file_path and self.dest_file_path:
            self.btn_convert.setEnabled(True)
        else:
            self.btn_convert.setEnabled(False)
            
    def perform_conversion(self):
        if not self.src_file_path or not self.dest_file_path:
            return
            
        self.btn_convert.setEnabled(False)
        self.progress_bar.setRange(0, 0)  # Indeterminate progress animation
        self.log(f"Asynchronously converting {os.path.basename(self.src_file_path)} to {os.path.basename(self.dest_file_path)}...")
        
        # Start Async Conversion (Task 9)
        self.conversion_worker = ConversionWorker(self.src_file_path, self.dest_file_path)
        self.conversion_worker.finished.connect(self.on_conversion_success)
        self.conversion_worker.error.connect(self.on_conversion_error)
        self.conversion_worker.start()
        
    def on_conversion_success(self, output_path, formatted_text):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(100)
        self.txt_dest_preview.setPlainText(formatted_text)
        self.log(f"Success! Output successfully saved to: {output_path}")
        self.btn_convert.setEnabled(True)
        QMessageBox.information(self, "Conversion Successful", f"File converted and saved to:\n{output_path}")
        
    def on_conversion_error(self, error_msg):
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.log(f"Conversion Error: {error_msg}", is_error=True)
        self.btn_convert.setEnabled(True)
        QMessageBox.critical(self, "Conversion Failed", f"An error occurred during conversion:\n\n{error_msg}")

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
