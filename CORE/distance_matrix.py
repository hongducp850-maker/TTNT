# CORE/distance_matrix.py
import osmnx as ox
import networkx as nx
import geopandas as gpd
from shapely.geometry import Point
from math import sqrt

def get_nearest_nodes(G, landmarks):
    nodes = {}
    for name, lm in landmarks.items():
        lat = lm["lat"]
        lon = lm["lon"]

        p = gpd.GeoDataFrame(geometry=[Point(lon, lat)], crs="EPSG:4326")
        p_proj = p.to_crs(G.graph["crs"])

        x = float(p_proj.geometry.x.values[0])
        y = float(p_proj.geometry.y.values[0])

        nodes[name] = ox.nearest_nodes(G, X=x, Y=y)

    return nodes


# A* chỉ trả về path
def a_star_path(G, a, b):
    def heuristic(u, v):
        x1, y1 = G.nodes[u]['x'], G.nodes[u]['y']
        x2, y2 = G.nodes[v]['x'], G.nodes[v]['y']
        return sqrt((x1 - x2)**2 + (y1 - y2)**2)

    try:
        return nx.astar_path(G, a, b, heuristic=heuristic, weight="length")
    except:
        return []


# Tính tổng chiều dài path
def path_length(G, path):
    if len(path) < 2:
        return 0.0
    total = 0.0
    for u, v in zip(path[:-1], path[1:]):
        data = G.get_edge_data(u, v)
        if data:
            key = next(iter(data))
            total += data[key].get("length", 0.0)
    return total


# ========= MA TRẬN KHOẢNG CÁCH DÙNG CHO GTS =========
def build_distance_matrix(G, landmarks):
    names = list(landmarks.keys())
    nodes = get_nearest_nodes(G, landmarks)

    matrix = []
    for a in names:
        row = []
        for b in names:
            if a == b:
                row.append(0.0)
            else:
                path = a_star_path(G, nodes[a], nodes[b])
                dist = path_length(G, path)
                row.append(dist)
        matrix.append(row)

    return matrix, names























































# import osmnx as ox
# import networkx as nx
# from CORE.landmarks import landmarks

# # Nếu graph đã project sang UTM thì cần geopandas -> dùng to_crs + nearest_nodes(X=,Y=)
# import geopandas as gpd
# from shapely.geometry import Point

# # ================================
# # Lấy node gần nhất (trả về dict name -> node)
# # ================================
# def get_nearest_nodes(G, landmarks):
#     print("🔍 Đang tìm node gần nhất cho từng địa điểm...")
#     nodes_map = {}  # name -> node id

#     for name, lm in landmarks.items():
#         lat = lm["lat"]
#         lon = lm["lon"]

#         # tạo point (lon, lat) ở EPSG:4326
#         p = Point(lon, lat)
#         gdf = gpd.GeoDataFrame(geometry=[p], crs="EPSG:4326")

#         # chuyển sang CRS của graph (UTM)
#         gdf = gdf.to_crs(G.graph["crs"])

#         x = float(gdf.geometry.x.values[0])
#         y = float(gdf.geometry.y.values[0])

#         # nearest node trong CRS project (X=x, Y=y)
#         node = ox.nearest_nodes(G, X=x, Y=y)

#         nodes_map[name] = node

#     return nodes_map


# # ================================
# # Tính khoảng cách thực tế bằng A* / shortest path (dùng weight='length')
# # ================================
# def astar_distance(G, node_a, node_b):
#     try:
#         length = nx.shortest_path_length(G, node_a, node_b, weight="length")
#         return length
#     except nx.NetworkXNoPath:
#         return float("inf")
#     except Exception as e:
#         # log để debug nếu cần
#         print("Lỗi khi tính astar_distance:", e)
#         return float("inf")


# # ================================
# # Tạo ma trận khoảng cách
# # Trả về: matrix (dict of dict), và names (ordered list) nếu cần
# # matrix[name_a][name_b] = distance (meters)
# # ================================
# def build_distance_matrix(G, landmarks):
#     print("🧮 Đang tạo ma trận khoảng cách...")

#     nodes_map = get_nearest_nodes(G, landmarks)   # dict name->node
#     #names = list(nodes_map.keys())
#     names = sorted(nodes_map.keys())
#     n = len(names)

#     # khởi tạo dictionary-of-dict
#     matrix = { name: {} for name in names }

#     for i, name_a in enumerate(names):
#         node_a = nodes_map[name_a]
#         for j, name_b in enumerate(names):
#             node_b = nodes_map[name_b]

#             if name_a == name_b:
#                 matrix[name_a][name_b] = 0.0
#             else:
#                 dist = astar_distance(G, node_a, node_b)
#                 matrix[name_a][name_b] = dist

#                 print(f"{name_a} → {name_b}: {dist:.2f} m")

#     return matrix, names


# # ================================
# # Test file trực tiếp
# # ================================
# if __name__ == "__main__":
#     print("📌 Test: Tạo ma trận khoảng cách")

#     # lưu ý: map_loader.load_hcm_map() phải trả về G đã project (UTM)
#     from CORE.map_loader import load_hcm_map
#     G = load_hcm_map()

#     matrix, names = build_distance_matrix(G, landmarks)
#     print("✔ Ma trận khoảng cách đã tạo xong!")
#     # in sample: in khoảng 5 x 5 đầu (theo names order)
#     for name in names[:5]:
#         row = [ f"{matrix[name][other]:.1f}" for other in names[:5] ]
#         print(name, row)








































# #------------------------------------code bỏ-----------------------------------------------#
# import osmnx as ox
# import networkx as nx

# # ==========================================
# # LẤY NODE GẦN NHẤT TỪ LANDMARKS
# # ==========================================
# def get_nearest_nodes(G, landmarks):
#     print("🔍 Đang tìm node gần nhất cho từng địa điểm...")

#     nodes = {}
#     for name, info in landmarks.items():
#         lat = info["lat"]
#         lon = info["lon"]

#         # nearest node theo lat/lon (OSM mặc định dùng EPSG:4326)
#         node = ox.nearest_nodes(G, lon, lat)

#         nodes[name] = node

#     return nodes


# # ==========================================
# # HÀM TÍNH KHOẢNG CÁCH (A* hoặc shortest_path_length)
# # ==========================================
# def astar_distance(G, node_a, node_b):
#     try:
#         length = nx.shortest_path_length(G, node_a, node_b, weight="length")
#         return length
#     except nx.NetworkXNoPath:
#         return float("inf")


# # ==========================================
# # TẠO MA TRẬN KHOẢNG CÁCH
# # landmarks: dict
# # matrix[name_a][name_b] = distance
# # ==========================================
# def build_distance_matrix(G, landmarks):
#     print("🧮 Đang tạo ma trận khoảng cách...")

#     nodes = get_nearest_nodes(G, landmarks)

#     matrix = {}
#     for name_a, node_a in nodes.items():
#         matrix[name_a] = {}
#         for name_b, node_b in nodes.items():

#             if name_a == name_b:
#                 matrix[name_a][name_b] = 0
#             else:
#                 dist = astar_distance(G, node_a, node_b)
#                 matrix[name_a][name_b] = dist

#                 print(f"{name_a} → {name_b}: {dist:.2f} m")

#     return matrix


# # ==========================================
# # TEST TRỰC TIẾP FILE
# # ==========================================
# if __name__ == "__main__":
#     from CORE.map_loader import load_hcm_map
#     from CORE.landmarks import landmarks

#     G = load_hcm_map()
#     matrix = build_distance_matrix(G, landmarks)

#     print("✔ DONE — Ma trận khoảng cách đã tạo xong!")
#     print(list(matrix.keys())[:5])
