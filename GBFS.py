import csv
import heapq
import os   

def load_heuristic(filepath):
    """
    Baca file CSV berisi estimasi jarak lurus (heuristik) dari tiap kota ke Banyuwangi.
    """
    h = {}
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader)  # skip header
            for row in reader:
                kota, nilai = row
                h[kota] = int(nilai)
    except FileNotFoundError:
        print(f"File '{filepath}' tidak ketemu. Pastikan folder 'data' ada dan namanya benar.")
        return None
    return h

def load_graph(filepath):
    """
    Baca file CSV jarak jalan antar kota dan bentuk graph (dictionary of dictionary).
    """
    graph = {}
    try:
        with open(filepath, "r", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader)  # skip header
            for row in reader:
                kota1, kota2, jarak = row
                jarak = int(jarak)

                if kota1 not in graph:
                    graph[kota1] = {}
                if kota2 not in graph:
                    graph[kota2] = {}

                graph[kota1][kota2] = jarak
                graph[kota2][kota1] = jarak
    except FileNotFoundError:
        print(f"File '{filepath}' tidak ketemu.")
        return None
    return graph

def hitung_jarak(graph, jalur):
    """Jumlahkan jarak sepanjang jalur kota."""
    total = 0
    for i in range(len(jalur) - 1):
        total += graph[jalur[i]][jalur[i+1]]
    return total

def greedy_bfs(graph, start, goal, h):
    """
    Cari rute dari start ke goal dengan GBFS.
    Prioritas hanya berdasarkan nilai heuristik terkecil.
    """
    visited = set()

    pq = [(h[start], start, [start])]

    while pq:
        _, node, jalur = heapq.heappop(pq)

        if node in visited:
            continue
        visited.add(node)

        if node == goal:
            return jalur, hitung_jarak(graph, jalur)

        for tetangga in sorted(graph.get(node, {})):
            if tetangga not in visited:
                if tetangga not in h:
                    print(f"Warning: '{tetangga}' tidak ada di heuristik, dilewati.")
                    continue
                heapq.heappush(pq, (h[tetangga], tetangga, jalur + [tetangga]))

    return None, float("inf")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    heur_file = os.path.join(base_dir, "data", "data1.csv")   
    graph_file = os.path.join(base_dir, "data", "data2.csv")

    heuristik = load_heuristic(heur_file)
    peta = load_graph(graph_file)

    if heuristik and peta:
        asal = "Cilegon"
        tujuan = "Banyuwangi"

        rute, jarak = greedy_bfs(peta, asal, tujuan, heuristik)

        print("\n=== Hasil Greedy Best-First Search ===")
        if rute:
            print("Rute:", " -> ".join(rute))
            print("Total jarak:", jarak, "km")
        else:
            print(f"Tidak ada rute dari {asal} ke {tujuan}.")
