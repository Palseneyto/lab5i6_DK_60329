import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QTextEdit, QFileDialog, QMessageBox
)
from converter_core import convert_file, ConversionError

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Data Converter (Sync UI - Task 8)")
        self.resize(800, 600)
        self.init_ui()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        layout.addWidget(QLabel("Source File:"))
        self.txt_source = QLineEdit()
        layout.addWidget(self.txt_source)
        
        btn_browse_src = QPushButton("Browse Source")
        btn_browse_src.clicked.connect(self.browse_src)
        layout.addWidget(btn_browse_src)
        
        layout.addWidget(QLabel("Destination File:"))
        self.txt_dest = QLineEdit()
        layout.addWidget(self.txt_dest)
        
        btn_browse_dest = QPushButton("Browse Dest")
        btn_browse_dest.clicked.connect(self.browse_dest)
        layout.addWidget(btn_browse_dest)
        
        self.btn_convert = QPushButton("Convert (Synchronous)")
        self.btn_convert.clicked.connect(self.convert)
        layout.addWidget(self.btn_convert)
        
    def browse_src(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open File")
        if path:
            self.txt_source.setText(path)
            
    def browse_dest(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save File")
        if path:
            self.txt_dest.setText(path)
            
    def convert(self):
        try:
            convert_file(self.txt_source.text(), self.txt_dest.text())
            QMessageBox.information(self, "Success", "Conversion finished successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
