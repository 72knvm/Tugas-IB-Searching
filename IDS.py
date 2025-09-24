import csv
import os   # supaya path file tetap aman di berbagai sistem

def load_map(filename):
    """
    Baca file CSV jarak antar kota lalu bentuk graph (dictionary).
    """
    graph = {}
    try:
        with open(filename, "r", encoding="utf-8") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader)  # lewati baris header
            for row in reader:
                kota1, kota2, jarak = row
                jarak = int(jarak)

                if kota1 not in graph:
                    graph[kota1] = {}
                if kota2 not in graph:
                    graph[kota2] = {}

                # hubungan dua arah
                graph[kota1][kota2] = jarak
                graph[kota2][kota1] = jarak
    except FileNotFoundError:
        print(f"File '{filename}' tidak ada, pastikan folder 'data' sudah benar.")
        return None
    return graph

def hitung_biaya(graph, jalur):
    """Jumlahkan bobot jarak sepanjang jalur yang dilewati."""
    total = 0
    for i in range(len(jalur) - 1):
        total += graph[jalur[i]][jalur[i+1]]
    return total

# -------- Implementasi Iterative Deepening Search (IDS) --------
def depth_limited(graph, sekarang, goal, batas, jalur):
    """
    DFS dengan kedalaman terbatas.
    """
    if sekarang == goal:
        return jalur
    if batas == 0:
        return None

    for tetangga in graph.get(sekarang, {}):
        if tetangga not in jalur:
            hasil = depth_limited(graph, tetangga, goal, batas - 1, jalur + [tetangga])
            if hasil is not None:
                return hasil
    return None

def iterative_deepening(graph, start, goal):
    """
    Jalankan DLS berulang dengan batas yang makin dalam sampai goal ketemu.
    """
    depth = 0
    while True:
        jalur = depth_limited(graph, start, goal, depth, [start])
        if jalur is not None:
            return jalur, hitung_biaya(graph, jalur)
        depth += 1

# -------- Main program --------
if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "data", "data2.csv")

    peta = load_map(file_path)

    if peta:
        asal = "Cilegon"
        tujuan = "Banyuwangi"

        rute, jarak_total = iterative_deepening(peta, asal, tujuan)

        print("\n=== Hasil Iterative Deepening Search ===")
        if rute:
            print("Rute:", " -> ".join(rute))
            print("Total jarak:", jarak_total, "km")
        else:
            print(f"Tidak ditemukan jalur dari {asal} ke {tujuan}.")
