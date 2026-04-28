# import os
# import osmnx as ox

# # ===== DÙNG ĐƯỜNG DẪN TƯƠNG ĐỐI DỰA TRÊN FILE =====
# BASE_DIR = os.path.dirname(os.path.dirname(__file__))  # thư mục project
# CACHE_PATH = os.path.join(BASE_DIR, "ASSETS", "cache_graph.graphml")

# # Load graph từ cache
# print("📂 Load graph from:", CACHE_PATH)
# G = ox.load_graphml(CACHE_PATH)


# # Landmark thô (chỉ lat lon)
# raw_landmarks = {
#     "Dinh Độc Lập": (10.779785, 106.695185),
#     "Chợ Bến Thành": (10.772043, 106.698422),
#     "Bến Nhà Rồng": (10.772926, 106.704629),
#     "Nhà thờ Đức Bà": (10.779783, 106.699018),
#     "Bưu điện Thành phố": (10.779502, 106.700144),
#     "Bảo tàng Chứng tích Chiến tranh": (10.779274, 106.692520),
#     "Nhà hát Thành phố": (10.776889, 106.703248),
#     "Phố đi bộ Nguyễn Huệ": (10.774247, 106.704590),
#     "Bảo tàng Hồ Chí Minh": (10.772407, 106.704178),
#     "Cầu Mống": (10.768300, 106.704600),
#     "Địa đạo Củ Chi": (11.143421, 106.465984),
#     "Địa đạo Bến Đình": (11.170740, 106.512180),
#     "Bệnh viện Chợ Quán (Di tích lịch sử)": (10.759373, 106.673110),
#     "Lăng Lê Văn Duyệt (Lăng Ông Bà Chiểu)": (10.795051, 106.676474),
#     "Chùa Giác Lâm (Chùa cổ nhất Sài Gòn)": (10.777380, 106.639250),
#     "Chùa Ngọc Hoàng (Jade Emperor Pagoda)": (10.790278, 106.694444),
#     "Bảo tàng Lịch sử Việt Nam": (10.787050, 106.705320),
#     "Dinh Gia Long (Bảo tàng Mỹ thuật TP.HCM)": (10.772198, 106.699638),
#     "Bảo tàng Tôn Đức Thắng": (10.775274, 106.704497),
#     "Bảo tàng Phụ nữ Nam Bộ": (10.779258, 106.681501),
#     "Khu Truyền thống cách mạng Sài Gòn – Gia Định": (10.806500, 106.679400),
#     "Tòa án Nhân dân TP.HCM": (10.7785, 106.6975),
#     "Thương xá Tax (Di sản kiến trúc Pháp)": (10.7763, 106.7035),
#     "Dinh Thượng Thơ": (10.7810, 106.6995),
#     "Trụ sở UBND TP.HCM": (10.7768, 106.7043),
#     "Bia Quốc Học Sài Gòn": (10.7950, 106.6905),
# }


# # Landmark đầy đủ (lat, lon, node)
# landmarks = {}

# for name, (lat, lon) in raw_landmarks.items():
#     node = ox.nearest_nodes(G, lon, lat)
#     landmarks[name] = {
#         "lat": lat,
#         "lon": lon,
#         "node": node
#     }


#-------------------------Bản sửa mới---------------#
# CORE/landmarks.py
# Chỉ chứa dữ liệu lat/lon — không load graph ở đây

raw_landmarks = {
    "Dinh Độc Lập": (10.779785, 106.695185),
    "Chợ Bến Thành": (10.772043, 106.698422),
    "Bến Nhà Rồng": (10.772926, 106.704629),
    "Nhà thờ Đức Bà": (10.779783, 106.699018),
    "Bưu điện Thành phố": (10.779502, 106.700144),
    "Bảo tàng Chứng tích Chiến tranh": (10.779274, 106.692520),
    "Nhà hát Thành phố": (10.776889, 106.703248),
    "Phố đi bộ Nguyễn Huệ": (10.774247, 106.704590),
    "Bảo tàng Hồ Chí Minh": (10.772407, 106.704178),
    "Cầu Mống": (10.768300, 106.704600),
    "Địa đạo Củ Chi": (11.143421, 106.465984),
    "Địa đạo Bến Đình": (11.170740, 106.512180),
    "Bệnh viện Chợ Quán (Di tích lịch sử)": (10.759373, 106.673110),
    "Lăng Lê Văn Duyệt (Lăng Ông Bà Chiểu)": (10.795051, 106.676474),
    "Chùa Giác Lâm (Chùa cổ nhất Sài Gòn)": (10.777380, 106.639250),
    "Chùa Ngọc Hoàng (Jade Emperor Pagoda)": (10.790278, 106.694444),
    "Bảo tàng Lịch sử Việt Nam": (10.787050, 106.705320),
    "Dinh Gia Long (Bảo tàng Mỹ thuật TP.HCM)": (10.772198, 106.699638),
    "Bảo tàng Tôn Đức Thắng": (10.775274, 106.704497),
    "Bảo tàng Phụ nữ Nam Bộ": (10.779258, 106.681501),
    "Khu Truyền thống cách mạng Sài Gòn – Gia Định": (10.806500, 106.679400),
    "Tòa án Nhân dân TP.HCM": (10.7785, 106.6975),
    "Thương xá Tax (Di sản kiến trúc Pháp)": (10.7763, 106.7035),
    "Dinh Thượng Thơ": (10.7810, 106.6995),
    "Trụ sở UBND TP.HCM": (10.7768, 106.7043),
    "Bia Quốc Học Sài Gòn": (10.7950, 106.6905),
}

# Dạng dict tiện dùng: name -> {lat, lon}
landmarks = {
    name: {"lat": lat, "lon": lon,"visit_time": visit_time}
    for (name, (lat, lon)), visit_time in zip(raw_landmarks.items(), [
        30,  # Dinh Độc Lập
        20,  # Chợ Bến Thành
        25,  # Bến Nhà Rồng
        15,  # Nhà thờ Đức Bà
        10,  # Bưu điện Thành phố
        25,  # Bảo tàng Chứng tích Chiến tranh
        15,  # Nhà hát Thành phố
        10,  # Phố đi bộ Nguyễn Huệ
        20,  # Bảo tàng Hồ Chí Minh
        10,  # Cầu Mống
        120, # Địa đạo Củ Chi
        120, # Địa đạo Bến Đình
        20,  # Bệnh viện Chợ Quán
        20,  # Lăng Lê Văn Duyệt
        30,  # Chùa Giác Lâm
        30,  # Chùa Ngọc Hoàng
        30,  # Bảo tàng Lịch sử
        20,  # Dinh Gia Long
        20,  # Bảo tàng Tôn Đức Thắng
        20,  # Bảo tàng Phụ nữ
        20,  # Khu Truyền thống cách mạng
        10,  # Tòa án Nhân dân
        10,  # Thương xá Tax
        10,  # Dinh Thượng Thơ
        10,  # UBND TP
        10,  # Bia Quốc Học
    ])    # for name, (lat, lon) in raw_landmarks.items()
}
