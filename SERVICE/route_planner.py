# SERVICE/route_planner.py
import osmnx as ox
import networkx as nx
import geopandas as gpd
from shapely.geometry import Point
from math import sqrt
from CORE.landmarks import landmarks
from CORE.map_loader import load_hcm_map
from CORE.distance_matrix import build_distance_matrix, get_nearest_nodes
from CORE.gts import gts


def a_star_path(G, a, b):
    """
    Tìm đường đi ngắn nhất bằng thuật toán A*,
    heuristic = khoảng cách thẳng (Euclidean)
    """

    from math import sqrt

    # heuristic: khoảng cách thẳng giữa hai node
    def heuristic(u, v):
        x1, y1 = G.nodes[u]['x'], G.nodes[u]['y']
        x2, y2 = G.nodes[v]['x'], G.nodes[v]['y']
        return sqrt((x1 - x2)**2 + (y1 - y2)**2)

    try:
        return nx.astar_path(G, a, b, heuristic=heuristic, weight="length")
    except Exception:
        return []


def path_length(G, path):
    if len(path) < 2:
        return 0.0

    total = 0.0
    for u, v in zip(path[:-1], path[1:]):
        edge = G.get_edge_data(u, v)
        if not edge:
            continue
        key = next(iter(edge))
        total += edge[key].get("length", 0.0)
    return total


# ================= FULL ROUTE (TẤT CẢ DANH THẮNG) =======================
def plan_full_route():
    """
    Tính lộ trình tối ưu GTS đi qua TẤT CẢ danh thắng trong CORE.landmarks.
    Không còn dùng điểm xuất phát nữa.

    Trả về:
        route_names: [A, B, C, ..., A] (chu trình đầy đủ)
        paths: list các path node-id (len(paths) = len(route_names) - 1)
        total: tổng quãng đường thực tế (m)
    """
    print("\n==============================")
    print("📌 BẮT ĐẦU TÍNH LỘ TRÌNH FULL (GTS + A*)")
    print("==============================\n")

    # Load graph
    print("📂 Đang load bản đồ từ cache.")
    G = load_hcm_map()
    print("✔ Load cache thành công!\n")

    # Ma trận khoảng cách giữa tất cả danh thắng
    matrix, names = build_distance_matrix(G, landmarks)
    print("📌 Ma trận khoảng cách (A*):")
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if i != j:
                print(f"   - {a} → {b}: {matrix[i][j]:.2f} m")
    print("✔ Ma trận hoàn tất!\n")

    # Chạy GTS trên ma trận
    print("📌 Đang chạy GTS (Greedy TSP).")
    route_idx, _ = gts(matrix)  # route_idx: list index, đã bao gồm quay về 0
    for i in range(len(route_idx) - 1):
        a = names[route_idx[i]]
        b = names[route_idx[i+1]]
        d = matrix[route_idx[i]][route_idx[i+1]]
        print(f"   - Từ {a} → chọn {b} ({d:.2f} m)")
    print("✔ GTS hoàn tất!\n")

    route_names = [names[i] for i in route_idx]

    # Đảm bảo là chu trình A → ... → A
    if len(route_names) > 1 and route_names[0] != route_names[-1]:
        route_names.append(route_names[0])

    # Map tên → node gần nhất
    nodes_map = get_nearest_nodes(G, landmarks)

    # Xây path A* giữa các cặp liên tiếp trong route_names
    paths = []
    total = 0.0
    print("📌 Đang chạy A* để vẽ đường giữa các địa điểm.")
    for i in range(len(route_names) - 1):
        a_name = route_names[i]
        b_name = route_names[i+1]

        node_a = nodes_map.get(a_name)
        node_b = nodes_map.get(b_name)
        if node_a is None or node_b is None:
            print(f"⚠ Không tìm được node cho {a_name} hoặc {b_name}")
            paths.append([])
            continue

        p = a_star_path(G, node_a, node_b)
        d = path_length(G, p)
        print(f"  → {a_name} → {b_name}: {d:.2f} m (nodes={len(p)})")
        paths.append(p)
        total += d

    print("\n📌 Lộ trình tối ưu GTS (FULL):")
    for name in route_names:
        print("  →", name)
    print(f"\n📏 Tổng quãng đường (FULL): {total:.2f} m")
    print("============================================\n")

    return route_names, paths, total


# ================= CUSTOM ROUTE (THEO LỰA CHỌN) =======================
def plan_custom_route(selected):
    """
    selected: list tên danh thắng được chọn.

    Trả về:
        route_names: [A, B, C, ..., A] (chu trình trên tập con được chọn)
        paths, total: giống plan_full_route
    """
    if not selected or len(selected) < 2:
        return [], [], 0.0

    print("\n==============================")
    print("📌 BẮT ĐẦU TÍNH LỘ TRÌNH CUSTOM (GTS + A*)")
    print("==============================\n")

    # Lọc landmarks theo danh sách được chọn
    selected_landmarks = {
        name: landmarks[name]
        for name in selected
        if name in landmarks
    }
    print("📌 Các điểm được chọn:")
    for n in selected_landmarks:
        print("   -", n)
    print("")

    # Load graph
    print("📂 Đang load bản đồ từ cache.")
    G = load_hcm_map()
    print("✔ Load cache thành công!\n")

    # Ma trận khoảng cách chỉ trên tập selected
    matrix, names = build_distance_matrix(G, selected_landmarks)
    print("📌 Ma trận khoảng cách (A*):")
    for i, a in enumerate(names):
        for j, b in enumerate(names):
            if i != j:
                print(f"   - {a} → {b}: {matrix[i][j]:.2f} m")
    print("✔ Ma trận hoàn tất!\n")

    # GTS
    print("📌 Đang chạy GTS (Greedy TSP).")
    route_idx, _ = gts(matrix)
    for i in range(len(route_idx) - 1):
        a = names[route_idx[i]]
        b = names[route_idx[i+1]]
        d = matrix[route_idx[i]][route_idx[i+1]]
        print(f"   - Từ {a} → chọn {b} ({d:.2f} m)")
    print("✔ GTS hoàn tất!\n")

    route_names = [names[i] for i in route_idx]
    if len(route_names) > 1 and route_names[0] != route_names[-1]:
        route_names.append(route_names[0])

    # Map tên → node gần nhất chỉ trên selected
    nodes_map = get_nearest_nodes(G, selected_landmarks)

    # Xây path A* giữa các cặp liên tiếp
    paths = []
    total = 0.0
    print("📌 Đang chạy A* để vẽ đường giữa các địa điểm (CUSTOM).")
    for i in range(len(route_names) - 1):
        a_name = route_names[i]
        b_name = route_names[i+1]

        node_a = nodes_map.get(a_name)
        node_b = nodes_map.get(b_name)
        if node_a is None or node_b is None:
            print(f"⚠ Không tìm được node cho {a_name} hoặc {b_name}")
            paths.append([])
            continue

        p = a_star_path(G, node_a, node_b)
        d = path_length(G, p)
        print(f"  → {a_name} → {b_name}: {d:.2f} m (nodes={len(p)})")
        paths.append(p)
        total += d

    print("\n📌 Lộ trình tối ưu GTS (CUSTOM):")
    for name in route_names:
        print("  →", name)
    print(f"\n📏 Tổng quãng đường (CUSTOM): {total:.2f} m")
    print("============================================\n")

    return route_names, paths, total
