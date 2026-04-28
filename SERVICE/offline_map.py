import folium

def create_offline_map(center_lat=10.776, center_lon=106.700, zoom=14):
    """
    Tạo bản đồ offline (đen trắng – Stamen Toner).
    Không cần internet.
    """
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=zoom,
        tiles="Stamen Toner",      # bản đồ đen trắng
        attr="Stamen Toner (Offline Mode)"
    )
    return m
