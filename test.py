#--------------------------Test 1-------------------------------------------#
# from CORE.map_loader import load_hcm_map
# G = load_hcm_map()
# print(G.graph["crs"])
#--------------------------Test 2-------------------------------------------#

# import sys, folium
# print("PYTHON EXECUTABLE:", sys.executable)
# print("FOLIUM VERSION:", folium.__version__)
#--------------------------Test 3-------------------------------------------#

# from SERVICE.start_point_manager import *

# set_preset("Chợ Bến Thành")
# print(get_start_point())

from CORE.map_loader import load_hcm_map

# Load graph
G = load_hcm_map()

# Lấy 1 node bất kỳ để xem dữ liệu
first_node = list(G.nodes)[0]

print("🔍 Node ID đầu tiên:", first_node)
print("📌 Dữ liệu lưu trong node:")
print(G.nodes[first_node])


