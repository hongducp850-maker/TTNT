# UI/main_window.py
# ========================= BẢN FULL MAX FEATURE ================================
# GTS + A* + REALTIME ANIMATION + PROGRESSIVE-LINE + FADE + ICON ✔ + OSM HD
# ==============================================================================

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QListWidget,
    QListWidgetItem, QLabel, QMessageBox, QComboBox,
    QDialog, QLineEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QObject

from UI.map_viewer import MapViewer
from CORE.landmarks import landmarks
from SERVICE.route_planner import plan_full_route, plan_custom_route, path_length
from CORE.map_loader import load_hcm_map

import folium
import osmnx as ox
import traceback
import time
import os

# ==============================================================================
# WORKERS
# ==============================================================================

class PlannerWorker(QObject):
    finished = pyqtSignal(object, object, float)
    error = pyqtSignal(str)

    def __init__(self, mode="full", selected=None):
        super().__init__()
        self.mode = mode
        self.selected = selected or []

    def run(self):
        try:
            if self.mode == "full":
                names, paths, total = plan_full_route()
            else:
                names, paths, total = plan_custom_route(self.selected)

            self.finished.emit(names, paths, total)

        except Exception:
            self.error.emit(traceback.format_exc())


class PlaybackWorker(QObject):
    step = pyqtSignal(int)     # chạy từng đoạn
    finished = pyqtSignal()    # chạy xong
    error = pyqtSignal(str)

    def __init__(self, num_steps, delay_sec=2.5):
        super().__init__()
        self.num_steps = num_steps
        self.delay = delay_sec

    def run(self):
        try:
            for i in range(self.num_steps):
                self.step.emit(i)
                time.sleep(self.delay)
            self.finished.emit()
        except Exception:
            self.error.emit(traceback.format_exc())


# ==============================================================================
# DIALOG KIỂM TRA TỌA ĐỘ
# ==============================================================================

class CoordinateDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📌 Kiểm tra tọa độ")
        self.setMinimumWidth(300)

        layout = QVBoxLayout(self)

        self.lat_edit = QLineEdit()
        self.lon_edit = QLineEdit()

        r1 = QHBoxLayout()
        r1.addWidget(QLabel("Lat:"))
        r1.addWidget(self.lat_edit)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Lon:"))
        r2.addWidget(self.lon_edit)

        layout.addLayout(r1)
        layout.addLayout(r2)

        self.result = QLabel("")
        layout.addWidget(self.result)

        btn = QPushButton("Kiểm tra")
        btn.clicked.connect(self.check_coord)
        layout.addWidget(btn)

    def check_coord(self):
        try:
            lat = float(self.lat_edit.text())
            lon = float(self.lon_edit.text())
        except:
            self.result.setText("❌ Sai định dạng số.")
            return

        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            self.result.setText("❌ Ngoài phạm vi Lat/Lon.")
            return

        if 10 <= lat <= 11.5 and 106 <= lon <= 107.5:
            self.result.setText("✅ Thuộc khu vực TP.HCM.")
        else:
            self.result.setText("⚠ Hợp lệ nhưng ngoài TP.HCM.")


# ==============================================================================
# MAIN WINDOW
# ==============================================================================

class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("🚗 AI Guide – Lộ trình tham quan Sài Gòn (GTS + A*)")
        self.setMinimumSize(1280, 720)

        # State
        self.current_route_names = []
        self.current_paths = []
        self.last_total_distance = 0
        self.last_estimated_minutes = 0

        # Threads
        self.worker = None
        self.worker_thread = None
        self.play_worker = None
        self.play_thread = None

        # Layout
        main = QHBoxLayout(self)

        # ==========================================================================
        # SIDEBAR
        # ==========================================================================
        sidebar = QVBoxLayout()
        main.addLayout(sidebar, 30)

        lbl = QLabel("📍 Danh sách địa điểm")
        lbl.setStyleSheet("font-size: 20px; font-weight: bold;")
        sidebar.addWidget(lbl)

        # List check
        self.list_widget = QListWidget()
        for name in landmarks.keys():
            item = QListWidgetItem(name)
            item.setCheckState(Qt.CheckState.Unchecked)
            self.list_widget.addItem(item)
        sidebar.addWidget(self.list_widget)

        # Buttons
        btn_full = QPushButton("🚀 Lộ trình tối ưu (tất cả)")
        btn_full.clicked.connect(self.on_full)
        sidebar.addWidget(btn_full)

        btn_custom = QPushButton("🎯 Lộ trình theo lựa chọn")
        btn_custom.clicked.connect(self.on_custom)
        sidebar.addWidget(btn_custom)

        self.btn_play = QPushButton("▶ Chạy theo thứ tự")
        self.btn_play.clicked.connect(self.on_play)
        self.btn_play.setEnabled(False)
        sidebar.addWidget(self.btn_play)

        sidebar.addWidget(QLabel("🌍 Chế độ bản đồ"))
        self.map_mode = QComboBox()
        # self.map_mode.addItems(["Online (OSM)", "Offline (Toner)", "OSM + HD"])
        self.map_mode.addItems(["Online (OSM)", "Offline (Toner)", "OSM HD (Zoom 20)"])
        sidebar.addWidget(self.map_mode)

        # Check coord
        btn_check = QPushButton("📌 Kiểm tra tọa độ")
        btn_check.clicked.connect(self.on_check_coord)
        sidebar.addWidget(btn_check)

        # Status
        self.status_label = QLabel("")
        sidebar.addWidget(self.status_label)

        self.summary_label = QLabel("")
        sidebar.addWidget(self.summary_label)

        sidebar.addStretch()

        # ==========================================================================
        # MAP VIEW
        # ==========================================================================
        self.map_viewer = MapViewer()
        main.addWidget(self.map_viewer, 70)

    # ==============================================================================
    # WORKER CONTROL
    # ==============================================================================
    def start_worker(self, mode="full", selected=None):
        self.status_label.setText("⏳ Đang tính toán...")
        self.btn_play.setEnabled(False)

        self.worker = PlannerWorker(mode, selected)
        self.worker_thread = QThread()
        self.worker.moveToThread(self.worker_thread)

        self.worker_thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_worker_finished)
        self.worker.error.connect(self.on_worker_error)

        self.worker.finished.connect(self.worker_thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker_thread.finished.connect(self.worker_thread.deleteLater)

        self.worker_thread.start()

    def on_full(self):
        self.start_worker("full")

    def on_custom(self):
        selected = [
            self.list_widget.item(i).text()
            for i in range(self.list_widget.count())
            if self.list_widget.item(i).checkState() == Qt.CheckState.Checked
        ]

        if len(selected) < 2:
            QMessageBox.warning(self, "Lỗi", "Chọn ít nhất 2 địa điểm.")
            return

        # Cảnh báo trùng
        if len(selected) != len(set(selected)):
            QMessageBox.warning(self, "Lỗi", "Có địa điểm bị chọn trùng.")
            return

        self.start_worker("custom", selected)

    # ==============================================================================
    # WORKER DONE
    # ==============================================================================
    def on_worker_finished(self, names, paths, total):
        self.current_route_names = names
        self.current_paths = paths
        self.last_total_distance = total

        self.btn_play.setEnabled(True)
        self.status_label.setText("✅ Hoàn thành tính toán")
        
        # Estimated drive time (moving)
        speed_m_s = 40_000 / 3600            # 40 km/h
        drive_seconds = total / speed_m_s

        # Add visit time
        visit_minutes = 0
        for name in names:
            visit_minutes += landmarks[name].get("visit_time", 0)

        # Total estimated time
        estimated_minutes = drive_seconds / 60 + visit_minutes
        self.last_estimated_minutes = estimated_minutes

        self.summary_label.setText(
            f"⭐ Điểm: {len(names)}  |  📏 Tổng: {total:.1f} m  |  ⏱ Dự kiến: {estimated_minutes:.1f} phút"
        )

        self.render_map(names, paths)

    def on_worker_error(self, msg):
        self.status_label.setText("❌ Lỗi tính toán")
        QMessageBox.critical(self, "Lỗi Worker", msg)

    # ==============================================================================
    # PLAYBACK ANIMATION
    # ==============================================================================

    def on_play(self):
        if not self.current_paths:
            return

        n = len(self.current_paths)
        self.btn_play.setEnabled(False)
        self.status_label.setText("▶ Đang chạy theo thứ tự...")

        self.play_worker = PlaybackWorker(n, delay_sec=2.5)
        self.play_thread = QThread()

        self.play_worker.moveToThread(self.play_thread)
        self.play_thread.started.connect(self.play_worker.run)

        self.play_worker.step.connect(self.on_play_step)
        self.play_worker.finished.connect(self.on_play_finished)
        self.play_worker.error.connect(self.on_play_error)

        self.play_worker.finished.connect(self.play_thread.quit)
        self.play_worker.finished.connect(self.play_worker.deleteLater)
        self.play_thread.finished.connect(self.play_thread.deleteLater)

        self.play_thread.start()

    def on_play_step(self, idx):
        # Progressive fade (đỏ → xanh)
        self.map_viewer.run_js(f"""
            try {{
                let seg = window.route_segments[{idx}];
                if (seg) {{
                    let op = 0.0;
                    let fade = setInterval(() => {{
                        op += 0.1;
                        let r = Math.floor(255 * (1-op));
                        let g = Math.floor(255 * op);
                        seg.setStyle({{color: 'rgb(' + r + ',' + g + ',0)'}});
                        if (op >= 1) clearInterval(fade);
                    }}, 80);
                    if (window.moveArrowOnSegment)
                        window.moveArrowOnSegment({idx});
                }}
            }} catch (e) {{ console.log(e); }}
        """)

        # Icon ✔ + phóng to marker
        if idx + 1 < len(self.current_route_names):
            name = self.current_route_names[idx + 1]
            self.map_viewer.run_js(f"""
                try {{
                    if (window.route_markers["{name}"]) {{
                        window.route_markers["{name}"].setIcon(
                            L.icon({{
                                iconUrl: "https://cdn-icons-png.flaticon.com/512/845/845646.png",
                                iconSize: [50, 50]
                            }})
                        );
                    }}
                }} catch (e) {{ console.log(e); }}
            """)

    def on_play_finished(self):
        self.status_label.setText("🎉 Chạy xong!")
        self.btn_play.setEnabled(True)

    def on_play_error(self, msg):
        QMessageBox.critical(self, "Lỗi Playback", msg)


    # ==============================================================================
    # CHECK COORD
    # ==============================================================================
    def on_check_coord(self):
        CoordinateDialog(self).exec()

    # ==============================================================================
    # RENDER MAP + INJECT JS
    # ==============================================================================
    # ======================================================================
    # RENDER MAP (FOLIUM + LIVE JS)
    # ======================================================================
        # ======================================================================
    # RENDER MAP (KHÔNG DÙNG POLYLINEDECORATOR, CHỈ DÙNG MŨI TÊN CHẠY)
    # ======================================================================
    def render_map(self, route_names, paths):
        G = load_hcm_map()
        center_lat, center_lon = 10.776, 106.700

        # --------------------------- BASE MAP ---------------------------
        mode = self.map_mode.currentText()

        if mode == "Offline (Toner)":
            from SERVICE.offline_map import create_offline_map
            m = create_offline_map(center_lat, center_lon)

        elif mode == "OSM HD (Zoom 20)":
            m = folium.Map(location=[center_lat, center_lon], zoom_start=18, control_scale=True)
            folium.TileLayer(
                tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
                attr="© OSM Contributors",
                max_zoom=20,
                name="OSM HD"
            ).add_to(m)
        else:
            m = folium.Map(location=[center_lat, center_lon], zoom_start=14, control_scale=True)
            folium.TileLayer("OpenStreetMap").add_to(m)

        # --------------------------- BASIC MARKERS (FOLIUM) ---------------------------
        for name, info in landmarks.items():
            folium.Marker(
                [info["lat"], info["lon"]],
                tooltip=name,
                icon=folium.Icon(color="blue", icon="info-sign"),
            ).add_to(m)

        # --------------------------- SAVE FOLIUM HTML ---------------------------
        os.makedirs("output", exist_ok=True)
        html_path = "output/map.html"
        m.save(html_path)

        # ===================================================================
        # JS CORE — FIND MAP INSTANCE + GLOBALS
        # ===================================================================
        with open(html_path, "a", encoding="utf-8") as f:
            f.write("""
<script>
/* Tìm object map_... mà Folium tạo */
window.map = null;
for (let key in window) {
    if (key.startsWith("map_")) {
        window.map = window[key];
        break;
    }
}

if (!window.map) {
    console.error("❌ Folium map not found");
}

window.route_segments = [];
window.route_markers = {};
window.arrowMoving = null;

var greenCheckIconBig = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/5610/5610944.png",
    iconSize: [40, 40]
});

var defaultRedIcon = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/148/148836.png",
    iconSize: [32, 32]
});

var defaultBlueIcon = L.icon({
    iconUrl: "https://cdn-icons-png.flaticon.com/512/854/854878.png",
    iconSize: [28, 28]
});

var movingArrowIcon = L.icon({
    // Icon xe bus màu nổi
    iconUrl: "https://cdn-icons-png.flaticon.com/512/1068/1068631.png",
    iconSize: [36, 36]
});

</script>
""")

        # ===================================================================
        # LIVE MARKERS (ĐỎ = TRONG ROUTE, XANH = NGOÀI)
        # ===================================================================
        with open(html_path, "a", encoding="utf-8") as f:
            for name, info in landmarks.items():
                lat, lon = info["lat"], info["lon"]
                icon = "defaultRedIcon" if name in route_names else "defaultBlueIcon"
                f.write(f"""
<script>
window.route_markers["{name}"] = L.marker([{lat}, {lon}], {{
    icon: {icon}
}}).addTo(window.map).bindTooltip("{name}");
</script>
""")

        # ===================================================================
        # POLYLINES (RED INIT) + STATIC ARROWS (TỰ VẼ, KHÔNG DÙNG PLUGIN)
        # ===================================================================
        nodes_gdf, _ = ox.graph_to_gdfs(G)
        nodes_wgs = nodes_gdf.to_crs("EPSG:4326")

        with open(html_path, "a", encoding="utf-8") as f:
            for idx, path in enumerate(paths):
                coords = []
                for node in path:
                    geom = nodes_wgs.loc[node].geometry
                    coords.append([geom.y, geom.x])

                f.write(f"""
<script>
// vẽ đoạn đường đỏ
var seg = L.polyline({coords}, {{
    color: "red",
    weight: 5,
    opacity: 0.9
}}).addTo(window.map);
window.route_segments[{idx}] = seg;

// vẽ vài mũi tên nhỏ cố định dọc đường, KHÔNG dùng plugin
try {{
    let pts = seg.getLatLngs();
    let step = Math.max(2, Math.floor(pts.length / 5));
    for (let i = step; i < pts.length; i += step) {{
        let a = pts[i-1];
        let b = pts[i];
        let angleRad = Math.atan2(b.lat - a.lat, b.lng - a.lng);
        let angleDeg = angleRad * 180 / Math.PI;
        let arrowDiv = L.divIcon({{
            html: '<div style="transform: rotate(' + angleDeg + 'deg); font-size:18px;">➤</div>',
            iconSize: [20,20],
            className: 'arrow-div-icon'
        }});
        L.marker(pts[i], {{icon: arrowDiv, interactive:false}}).addTo(window.map);
    }}
}} catch(e) {{
    console.log("arrow static error", e);
}}
</script>
""")

        # ===================================================================
        # HÀM JS: MŨI TÊN CHẠY THEO SEGMENT
        # ===================================================================
        with open(html_path, "a", encoding="utf-8") as f:
            f.write("""
<script>
window.moveArrowOnSegment = function(segIndex) {
    try {
        let seg = window.route_segments[segIndex];
        if (!seg) return;

        let pts = seg.getLatLngs();
        if (!pts || pts.length < 2) return;

        // Xóa bus cũ nếu có
        if (window.arrowMoving) {
            window.map.removeLayer(window.arrowMoving);
            window.arrowMoving = null;
        }

        // Tạo bus mới ở đầu đoạn
        let marker = L.marker(pts[0], {icon: movingArrowIcon}).addTo(window.map);
        window.arrowMoving = marker;

        // Thời gian mong muốn: ~3000 ms cho cả đoạn
        let totalMs = 3000;
        let steps = pts.length;
        let stepMs = totalMs / Math.max(steps, 1);

        let i = 0;
        let timer = setInterval(function() {
            if (i >= pts.length) {
                clearInterval(timer);
                return;
            }
            marker.setLatLng(pts[i]);
            i++;
        }, stepMs);
    } catch(e) {
        console.log("moveArrowOnSegment error", e);
    }
};
</script>
""")

        # ===================================================================
        # LOAD MAP
        # ===================================================================
        self.map_viewer.load_map(html_path)













#     def render_map(self, route_names, paths):
#         G = load_hcm_map()
#         center_lat, center_lon = 10.776, 106.700

#         # ======================================================================
#         # LAYER MAP
#         # ======================================================================
#         mode = self.map_mode.currentText()

#         if mode == "Offline (Toner)":
#             from SERVICE.offline_map import create_offline_map
#             m = create_offline_map(center_lat, center_lon)

#         else:
#             m = folium.Map(location=[center_lat, center_lon], zoom_start=14)

#             # OpenStreetMap default
#             folium.TileLayer(
#                 tiles="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
#                 attr="© OpenStreetMap",
#                 name="OSM"
#             ).add_to(m)

#             # OSM HD Zoom 20
#             if mode == "OSM + HD":
#                 folium.TileLayer(
#                     tiles="https://tile.openstreetmap.org/{z}/{x}/{y}.png",
#                     attr="© OSM High Zoom",
#                     max_zoom=20,
#                     name="OSM HD"
#                 ).add_to(m)

#             folium.LayerControl().add_to(m)

#         # ======================================================================
#         # TOOLTIP MARKERS (FOLIUM)
#         # ======================================================================
#         for name, info in landmarks.items():
#             folium.Marker(
#                 [info["lat"], info["lon"]],
#                 tooltip=name,
#                 icon=folium.Icon(color="blue", icon="info-sign")
#             ).add_to(m)

#         # ======================================================================
#         # SAVE MAP
#         # ======================================================================
#         os.makedirs("output", exist_ok=True)
#         html_path = "output/map.html"
#         m.save(html_path)

#         # ======================================================================
#         # INJECT GLOBAL VARIABLES + DETECT FOLIUM MAP
#         # ======================================================================
#         with open(html_path, "a", encoding="utf-8") as f:
#             f.write("""
# <script>
# window.map = null;

# for (var k in window) {
#     if (k.startsWith("map_")) {
#         window.map = window[k];
#         break;
#     }
# }

# if (!window.map) console.error("Không tìm thấy Folium map!");

# window.route_segments = [];
# window.route_markers = {};

# var greenCheckIcon = L.icon({
#     iconUrl: "https://cdn-icons-png.flaticon.com/512/845/845646.png",
#     iconSize: [45, 45]
# });
# </script>
# """)

#         # ======================================================================
#         # INJECT LIVE MARKERS (JS)
#         # ======================================================================
#         with open(html_path, "a", encoding="utf-8") as f:
#             for name, info in landmarks.items():

#                 lat, lon = info["lat"], info["lon"]

#                 # màu icon (đỏ = được chọn trong route, xanh = không chọn)
#                 if name in route_names:
#                     icon_url = "https://cdn-icons-png.flaticon.com/512/148/148836.png"
#                 else:
#                     icon_url = "https://cdn-icons-png.flaticon.com/512/854/854878.png"

#                 f.write(f"""
# <script>
# window.route_markers["{name}"] = L.marker([{lat}, {lon}], {{
#     icon: L.icon({{
#         iconUrl: "{icon_url}",
#         iconSize: [32, 32]
#     }}),
#     title: "{name}"
# }}).addTo(window.map);
# </script>
# """)

#         # ======================================================================
#         # INJECT POLYLINES (JS)
#         # ======================================================================
#         nodes_gdf, _ = ox.graph_to_gdfs(G)
#         nodes_wgs = nodes_gdf.to_crs("EPSG:4326")

#         with open(html_path, "a", encoding="utf-8") as f:

#             for idx, path in enumerate(paths):
#                 coords = []

#                 for node in path:
#                     geom = nodes_wgs.loc[node].geometry
#                     coords.append([geom.y, geom.x])

#                 # inject JS polyline
#                 f.write(f"""
# <script>
# var seg = L.polyline({coords}, {{
#     color: "red",
#     weight: 5,
#     opacity: 0.95
# }}).addTo(window.map);

# window.route_segments[{idx}] = seg;
# </script>
# """)

#         # ======================================================================
#         # LOAD MAP TO VIEWER
#         # ======================================================================
#         self.map_viewer.load_map(html_path)

#         # ======================================================================
#         # UPDATE SUMMARY
#         # ======================================================================
#         total_points = len(route_names)
#         distance = self.last_total_distance

#         # thời gian dự kiến (40 km/h)
#         speed = 40_000 / 3600
#         t_min = distance / speed / 60
#         self.last_estimated_minutes = t_min

#         self.summary_label.setText(
#             f"📌 Điểm: {total_points} | 📏 Tổng: {distance:.1f} m | ⏱ Dự kiến: {t_min:.1f} phút"
#         )

#     # ==============================================================================
#     # CLOSE EVENT
#     # ==============================================================================
#     def closeEvent(self, event):
#         try:
#             if self.worker_thread:
#                 self.worker_thread.quit()
#                 self.worker_thread.wait(300)
#         except:
#             pass

#         try:
#             if self.play_thread:
#                 self.play_thread.quit()
#                 self.play_thread.wait(300)
#         except:
#             pass

#         event.accept()
