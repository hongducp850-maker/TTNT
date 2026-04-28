import os
import osmnx as ox
from shapely.geometry import box

# tắt warning
ox.settings.log_console = False
ox.settings.use_cache = True

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_PATH = os.path.join(BASE_DIR, "ASSETS", "cache_graph.graphml")

def load_hcm_map(cache_path=CACHE_PATH):
    """
    Load bản đồ TP.HCM bằng đường dẫn tương đối.
    Chỉ cần chạy file từ thư mục gốc của dự án.
    """

    # Nếu cache đã tồn tại thì load từ đó
    if os.path.exists(cache_path):
        print("📂 Đang load bản đồ từ cache...")
        G = ox.load_graphml(cache_path)
        print("✔ Load cache thành công!")
        return G

    # Nếu chưa có cache → tải map từ OSM
    print("🌐 Đang tải bản đồ TP.HCM từ OSM...")

    # BOUNDING BOX CHUẨN CHO TP.HCM
    north = 11.2000
    south = 10.3000
    east  = 106.9500
    west  = 106.5500

    # Tạo polygon từ bbox
    poly = box(west, south, east, north)

    # Lấy graph cho đường xe chạy
    G = ox.graph_from_polygon(poly, network_type="drive")

    # ❌ BỎ đoạn remove_isolated_nodes – bản OSMNX này không hỗ trợ
    # G = ox.utils_graph.remove_isolated_nodes(G)
    # hoặc
    # G = ox.utils.remove_isolated_nodes(G)

    # Project sang UTM để tính mét
    G = ox.project_graph(G)

    # Tạo thư mục nếu chưa có
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)

    # Lưu cache
    ox.save_graphml(G, cache_path)
    print(f"💾 Đã lưu cache vào: {cache_path}")

    return G

if __name__ == "__main__":
    G = load_hcm_map()
    print("Tổng số node:", len(G.nodes))
