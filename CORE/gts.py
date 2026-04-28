# import math

# # ======== THUẬT TOÁN GTS (Greedy TSP) ==========

# def khoang_cach(p1, p2):
#     return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

# def gts(points):
#     """
#     points: list các điểm [(x, y), ...]
#     return: (route, total_distance)
#     """
#     n = len(points)
#     visited = [False]*n
#     route = [0]  # bắt đầu từ điểm 0
#     visited[0] = True
#     tong_quang_duong = 0

#     for _ in range(n-1):
#         last = route[-1]
#         min_d = float('inf')
#         next_point = None
#         for j in range(n):
#             if not visited[j]:
#                 d = khoang_cach(points[last], points[j])
#                 if d < min_d:
#                     min_d = d
#                     next_point = j
#         route.append(next_point)
#         visited[next_point] = True
#         tong_quang_duong += min_d

#     tong_quang_duong += khoang_cach(points[route[-1]], points[0])
#     route.append(0)

#     return route, tong_quang_duong








# #---------------------SÀI BẢNG MỚI ( SỬ LÝ THUẬT TOÁN GTS TRÊN MA TRẬN CHO PHÙ HỢP)------------------------------------#
# # ======== THUẬT TOÁN GTS (Greedy TSP) DÙNG MA TRẬN KHOẢNG CÁCH ==========

# def gts(matrix):
#     """
#     matrix: ma trận NxN (list of list)
#         matrix[i][j] = khoảng cách từ điểm i -> j (meters)

#     return:
#         route: danh sách index theo thứ tự đi, ví dụ: [0, 2, 5, 1, 0]
#         total_distance: tổng quãng đường (meters)
#     """

#     n = len(matrix)
#     visited = [False] * n
#     route = [0]             # bắt đầu từ điểm 0
#     visited[0] = True
#     total = 0.0

#     current = 0
#     for _ in range(n - 1):
#         next_node = None
#         min_dist = float("inf")

#         for j in range(n):
#             if not visited[j] and matrix[current][j] < min_dist:
#                 min_dist = matrix[current][j]
#                 next_node = j

#         route.append(next_node)
#         visited[next_node] = True
#         total += min_dist
#         current = next_node

#     # quay về điểm đầu
#     total += matrix[current][0]
#     route.append(0)

#     return route, total






# # ======== THUẬT TOÁN GTS (Greedy TSP)============# #
# SERVICE/gts.py

def gts(matrix):
    n = len(matrix)
    visited = [False] * n
    route = [0]
    visited[0] = True
    total = 0

    current = 0
    for _ in range(n - 1):
        next_node = None
        best = float("inf")

        for j in range(n):
            if not visited[j] and matrix[current][j] < best:
                best = matrix[current][j]
                next_node = j

        visited[next_node] = True
        route.append(next_node)
        total += best
        current = next_node

    # quay về điểm đầu (nếu muốn)
    route.append(0)
    total += matrix[current][0]

    return route, total

