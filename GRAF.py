import csv
import os
import heapq
import networkx as nx
import matplotlib.pyplot as plt

# ==================== FUNGSI BACA DATA ====================

def baca_peta(filepath):
    """
    Membaca file CSV jarak antar kota.
    Output:
      - edges: list untuk keperluan visualisasi
      - graph: adjacency list untuk algoritma
    """
    edges, graph = [], {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter=";")
            next(reader)  # skip header
            for kota1, kota2, jarak in reader:
                jarak = int(jarak)
                edges.append((kota1, kota2, jarak))
                graph.setdefault(kota1, {})[kota2] = jarak
                graph.setdefault(kota2, {})[kota1] = jarak
    except FileNotFoundError:
        print(f"File {filepath} tidak ketemu.")
        return None, None
    return edges, graph

def baca_heuristik(filepath):
    """Membaca estimasi jarak (heuristik) dari CSV."""
    h = {}
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.reader(f, delimiter=";")
            next(reader)
            for kota, nilai in reader:
                h[kota] = int(nilai)
    except FileNotFoundError:
        print(f"File {filepath} tidak ketemu.")
        return None
    return h

# ==================== ALGORITMA ====================

def rekonstruksi(came_from, current):
    jalur = [current]
    while current in came_from:
        current = came_from[current]
        jalur.append(current)
    return jalur[::-1]

def uniform_cost(graph, start, goal):
    visited, pq = set(), [(0, start, [start])]
    while pq:
        biaya, node, path = heapq.heappop(pq)
        if node not in visited:
            visited.add(node)
            if node == goal:
                return path, biaya
            for tetangga, w in graph.get(node, {}).items():
                if tetangga not in visited:
                    heapq.heappush(pq, (biaya + w, tetangga, path + [tetangga]))
    return None, float("inf")

def depth_limited(graph, node, goal, limit, path):
    if node == goal:
        return path
    if limit == 0:
        return None
    for tetangga in graph.get(node, {}):
        if tetangga not in path:
            hasil = depth_limited(graph, tetangga, goal, limit - 1, path + [tetangga])
            if hasil:
                return hasil
    return None

def iterative_deepening(graph, start, goal):
    depth = 0
    while True:
        jalur = depth_limited(graph, start, goal, depth, [start])
        if jalur:
            total = sum(graph[jalur[i]][jalur[i+1]] for i in range(len(jalur) - 1))
            return jalur, total
        depth += 1

def greedy_bfs(graph, start, goal, h):
    visited, pq = set(), [(h.get(start, float("inf")), start, [start])]
    while pq:
        _, node, path = heapq.heappop(pq)
        if node in visited:
            continue
        visited.add(node)
        if node == goal:
            total = sum(graph[path[i]][path[i+1]] for i in range(len(path) - 1))
            return path, total
        for tetangga in sorted(graph.get(node, {})):
            if tetangga not in visited and tetangga in h:
                heapq.heappush(pq, (h[tetangga], tetangga, path + [tetangga]))
    return None, float("inf")

def a_star(graph, start, goal, h):
    g_score = {k: float("inf") for k in graph}
    f_score = {k: float("inf") for k in graph}
    g_score[start] = 0
    f_score[start] = h.get(start, float("inf"))

    pq = [(f_score[start], start)]
    came_from = {}

    while pq:
        _, node = heapq.heappop(pq)
        if node == goal:
            return rekonstruksi(came_from, node), g_score[node]
        for tetangga, w in graph.get(node, {}).items():
            if tetangga not in h:
                continue
            g_baru = g_score[node] + w
            if g_baru < g_score[tetangga]:
                came_from[tetangga] = node
                g_score[tetangga] = g_baru
                f_score[tetangga] = g_baru + h[tetangga]
                heapq.heappush(pq, (f_score[tetangga], tetangga))
    return None, float("inf")

# ==================== VISUALISASI ====================

def gambar_rute(edges, path, cost, algo_name, warna, start, goal):
    if not path:
        print(f"{algo_name} tidak menemukan rute.")
        return

    G = nx.Graph()
    for a, b, _ in edges:
        G.add_edge(a, b)

    plt.figure(figsize=(20, 14))
    pos = nx.kamada_kawai_layout(G)

    # semua edge default abu-abu
    nx.draw_networkx_edges(G, pos, alpha=0.3, edge_color="#cccccc")

    # warna node
    warna_node, ukuran_node = [], []
    for n in G.nodes():
        if n == start:
            warna_node.append("#ffc107")
            ukuran_node.append(2500)
        elif n == goal:
            warna_node.append("#dc3545")
            ukuran_node.append(2500)
        elif n in path:
            warna_node.append(warna)
            ukuran_node.append(2000)
        else:
            warna_node.append("#ffffff")
            ukuran_node.append(1200)

    nx.draw_networkx_nodes(G, pos, node_color=warna_node, node_size=ukuran_node, edgecolors="black")
    nx.draw_networkx_labels(G, pos, font_size=8, font_weight="bold")

    # highlight rute
    path_edges = list(zip(path, path[1:]))
    nx.draw_networkx_edges(G, pos, edgelist=path_edges, width=3, edge_color=warna)

    plt.title(f"Rute {algo_name} (Jarak: {cost} km)", fontsize=18, weight="bold")
    plt.axis("off")
    fname = f"rute_{algo_name.lower().replace('*', 'star')}.png"
    plt.savefig(fname, dpi=300, bbox_inches="tight")
    print(f"Gambar {algo_name} disimpan sebagai {fname}")
    plt.close()

# ==================== MAIN ====================

if __name__ == "__main__":
    base = os.path.dirname(os.path.abspath(__file__))
    file_jarak = os.path.join(base, "data", "data2.csv")
    file_h = os.path.join(base, "data", "data1.csv")

    edges, graph = baca_peta(file_jarak)
    heur = baca_heuristik(file_h)

    if edges and heur:
        start, goal = "Cilegon", "Banyuwangi"

        hasil = {
            "UCS": uniform_cost(graph, start, goal),
            "IDS": iterative_deepening(graph, start, goal),
            "GBFS": greedy_bfs(graph, start, goal, heur),
            "A*": a_star(graph, start, goal, heur),
        }

        warna_map = {"UCS": "#007bff", "IDS": "#fd7e14", "GBFS": "#28a745", "A*": "#6f42c1"}

        for nama, (jalur, jarak) in hasil.items():
            gambar_rute(edges, jalur, jarak, nama, warna_map[nama], start, goal)
