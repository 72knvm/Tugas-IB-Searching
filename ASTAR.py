import csv
import heapq
import os  

def load_heuristic(path):
    h = {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader)  # skip header
            for row in reader:
                kota, nilai = row
                h[kota] = int(nilai)
    except FileNotFoundError:
        print(f"File '{path}' tidak ditemukan. Pastikan folder 'data' benar.")
        return None
    return h

def load_graph(path):
    g = {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader)
            for row in reader:
                kota1, kota2, jarak = row
                jarak = int(jarak)
                if kota1 not in g:
                    g[kota1] = {}
                if kota2 not in g:
                    g[kota2] = {}
                g[kota1][kota2] = jarak
                g[kota2][kota1] = jarak
    except FileNotFoundError:
        print(f"File '{path}' tidak ditemukan.")
        return None
    return g

def build_path(parent, current):
    jalur = [current]
    while current in parent:
        current = parent[current]
        jalur.append(current)
    return jalur[::-1]   # balik supaya start → goal

def astar(graph, start, goal, heur):
    semua_kota = set(graph.keys()) | set(heur.keys())

    g_score = {k: float("inf") for k in semua_kota}
    f_score = {k: float("inf") for k in semua_kota}
    g_score[start] = 0
    f_score[start] = heur[start]

    pq = [(f_score[start], start)]
    parent = {}
    open_set = {start}

    while pq:
        _, node = heapq.heappop(pq)

        if node == goal:
            return build_path(parent, node), g_score[node]

        open_set.discard(node)

        for tetangga, jarak in graph.get(node, {}).items():
            if tetangga not in heur:
                print(f"Warning: {tetangga} tidak punya nilai heuristik, dilewati.")
                continue

            g_baru = g_score[node] + jarak
            if g_baru < g_score.get(tetangga, float("inf")):
                parent[tetangga] = node
                g_score[tetangga] = g_baru
                f_score[tetangga] = g_baru + heur[tetangga]
                if tetangga not in open_set:
                    open_set.add(tetangga)
                    heapq.heappush(pq, (f_score[tetangga], tetangga))

    return None, float("inf")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    heur_file = os.path.join(base_dir, "data", "data1.csv")
    graph_file = os.path.join(base_dir, "data", "data2.csv")

    heur = load_heuristic(heur_file)
    graph = load_graph(graph_file)

    if heur and graph:
        start = "Cilegon"
        goal = "Banyuwangi"

        jalur, total = astar(graph, start, goal, heur)

        print("\n=== Hasil Algoritma A* ===")
        if jalur:
            print("Rute:", " -> ".join(jalur))
            print("Total jarak:", total, "km")
        else:
            print(f"Tidak ada rute dari {start} ke {goal}.")
