# UI/map_viewer.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtCore import QUrl
from PyQt6.QtWebEngineCore import QWebEngineSettings
import os

class MapViewer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.webview = QWebEngineView(self)
        layout.addWidget(self.webview)

        settings = self.webview.settings()

        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.AutoLoadImages, True)

    def load_map(self, html_path):
        if not os.path.exists(html_path):
            print("❌ Không tìm thấy file map:", html_path)
            return

        full = os.path.abspath(html_path)
        print("🔎 Loading map file:", full)

        self.webview.setUrl(QUrl.fromLocalFile(full))

    # ---------------------------
    # 🔥 Hàm mới: chạy JavaScript
    # ---------------------------
    def run_js(self, script: str):
        """Chạy JS trong WebEngineView — không reload map."""
        try:
            self.webview.page().runJavaScript(script)
        except Exception as e:
            print("⚠ Lỗi run_js:", e)
