import math
import random
import time
from typing import Dict, List, Optional, Tuple

try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

INF = float("inf")


class MinHeap:
    """
    Hazır öncelik kuyruğu kullanılmadan sıfırdan yazılmış ikili min-heap.
    Her eleman (mesafe, düğüm) şeklindedir ve pos[node] ile düğümün
    yığın içindeki güncel indeksi O(1) sürede takip edilir.
    """

    def __init__(self, num_vertices: int) -> None:
        self.heap: List[Tuple[float, int]] = []
        self.pos: List[int] = [-1] * num_vertices

    def is_empty(self) -> bool:
        return len(self.heap) == 0

    def contains(self, node: int) -> bool:
        return self.pos[node] != -1

    def _swap(self, i: int, j: int) -> None:
        node_i = self.heap[i][1]
        node_j = self.heap[j][1]
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.pos[node_i] = j
        self.pos[node_j] = i

    def _sift_up(self, idx: int) -> None:
        while idx > 0:
            parent = (idx - 1) // 2
            if self.heap[idx][0] < self.heap[parent][0]:
                self._swap(idx, parent)
                idx = parent
            else:
                break

    def _sift_down(self, idx: int) -> None:
        n = len(self.heap)
        while True:
            smallest = idx
            left = 2 * idx + 1
            right = 2 * idx + 2

            if left < n and self.heap[left][0] < self.heap[smallest][0]:
                smallest = left
            if right < n and self.heap[right][0] < self.heap[smallest][0]:
                smallest = right

            if smallest != idx:
                self._swap(idx, smallest)
                idx = smallest
            else:
                break

    def push(self, dist: float, node: int) -> None:
        idx = len(self.heap)
        self.heap.append((dist, node))
        self.pos[node] = idx
        self._sift_up(idx)

    def pop_min(self) -> Optional[Tuple[float, int]]:
        if not self.heap:
            return None
        root = self.heap[0]
        last = self.heap.pop()
        self.pos[root[1]] = -1

        if self.heap:
            self.heap[0] = last
            self.pos[last[1]] = 0
            self._sift_down(0)

        return root

    def decrease_key(self, node: int, new_dist: float) -> None:
        idx = self.pos[node]
        if idx == -1:
            return
        if new_dist < self.heap[idx][0]:
            self.heap[idx] = (new_dist, node)
            self._sift_up(idx)


def dijkstra_array(adj: List[List[Tuple[int, int]]], src: int) -> List[float]:
    """Dizi tabanlı Dijkstra algoritması - O(V^2)."""
    n = len(adj)
    dist = [INF] * n
    visited = [False] * n
    dist[src] = 0.0

    for _ in range(n):
        min_d = INF
        u = -1
        for v in range(n):
            if not visited[v] and dist[v] < min_d:
                min_d = dist[v]
                u = v

        if u == -1 or min_d == INF:
            break

        visited[u] = True
        du = dist[u]
        for v, w in adj[u]:
            if not visited[v]:
                nd = du + w
                if nd < dist[v]:
                    dist[v] = nd

    return dist


def dijkstra_min_heap(adj: List[List[Tuple[int, int]]], src: int) -> List[float]:
    """İkili yığın (min-heap) tabanlı Dijkstra algoritması - O((V + E) log V)."""
    n = len(adj)
    dist = [INF] * n
    dist[src] = 0.0

    heap = MinHeap(n)
    for v in range(n):
        heap.push(dist[v], v)

    while not heap.is_empty():
        popped = heap.pop_min()
        if popped is None:
            break
        du, u = popped
        if du == INF:
            break

        for v, w in adj[u]:
            if heap.contains(v):
                nd = du + w
                if nd < dist[v]:
                    dist[v] = nd
                    heap.decrease_key(v, nd)

    return dist


def bellman_ford(
    adj: List[List[Tuple[int, int]]], src: int
) -> Tuple[Optional[List[float]], bool]:
    """
    Bellman-Ford algoritması - O(VE).
    Dönüş: (uzaklik_listesi, negatif_cevrim_var_mi)
    """
    n = len(adj)
    dist = [INF] * n
    dist[src] = 0.0

    edges: List[Tuple[int, int, int]] = []
    for u in range(n):
        for v, w in adj[u]:
            edges.append((u, v, w))

    for _ in range(n - 1):
        updated = False
        for u, v, w in edges:
            if dist[u] != INF and dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                updated = True
        if not updated:
            break

    has_negative_cycle = False
    for u, v, w in edges:
        if dist[u] != INF and dist[u] + w < dist[v]:
            has_negative_cycle = True
            break

    if has_negative_cycle:
        return None, True

    return dist, False


def generate_random_graph(
    num_vertices: int,
    graph_type: str,
    seed: Optional[int] = None,
    min_w: int = 1,
    max_w: int = 100,
) -> List[List[Tuple[int, int]]]:
    """
    Seyrek (E ~= 4V) veya yoğun (E ~= V^2 / 4) negatif olmayan tamsayı
    ağırlıklı yönlü çizge üretir.
    """
    rng = random.Random(seed)
    adj: List[List[Tuple[int, int]]] = [[] for _ in range(num_vertices)]
    edge_set = set()

    if graph_type == "sparse":
        target_edges = min(num_vertices * (num_vertices - 1), 4 * num_vertices)
    elif graph_type == "dense":
        target_edges = min(num_vertices * (num_vertices - 1), (num_vertices * num_vertices) // 4)
    else:
        raise ValueError("graph_type 'sparse' veya 'dense' olmalıdır.")

    # Kaynaktan (0) diğer düğümlere temel erişilebilirlik omurgası
    for v in range(1, num_vertices):
        u = rng.randrange(0, v)
        w = rng.randint(min_w, max_w)
        adj[u].append((v, w))
        edge_set.add((u, v))

    while len(edge_set) < target_edges and len(edge_set) < num_vertices * (num_vertices - 1):
        u = rng.randrange(0, num_vertices)
        v = rng.randrange(0, num_vertices)
        if u != v and (u, v) not in edge_set:
            w = rng.randint(min_w, max_w)
            adj[u].append((v, w))
            edge_set.add((u, v))

    return adj


def demo_negative_edge_and_cycle() -> None:
    """5 düğümlü negatif kenar ve negatif çevrim demonstrasyonu."""
    print("\n--- 5 DÜĞÜMLÜ NEGATİF KENAR VE NEGATİF ÇEVRİM ÖRNEĞİ ---")
    # Düğümler: 0, 1, 2, 3, 4; kaynak: 0
    # 0 -> 2 (w=2), 2 -> 1 (w=-5), 1 -> 3 (w=2), 3 -> 4 (w=3), 0 -> 1 (w=4)
    adj_neg: List[List[Tuple[int, int]]] = [[] for _ in range(5)]
    for u, v, w in [(0, 1, 4), (0, 2, 2), (2, 1, -5), (1, 3, 2), (3, 4, 3)]:
        adj_neg[u].append((v, w))

    bf_dist, neg_cyc = bellman_ford(adj_neg, 0)
    print("Negatif kenarlı çizgede Bellman-Ford (s=0):", bf_dist, "Negatif çevrim:", neg_cyc)

    # Negatif çevrim eklendiğinde (1 -> 2 w=1, 2 -> 1 w=-3 => çevrim toplamı -2)
    adj_cyc: List[List[Tuple[int, int]]] = [list(lst) for lst in adj_neg]
    adj_cyc[1].append((2, 1))
    adj_cyc[2].append((1, -3))
    bf_cyc_dist, has_cyc = bellman_ford(adj_cyc, 0)
    print("Negatif çevrimli çizgede Bellman-Ford (s=0): dist =", bf_cyc_dist, "| Negatif çevrim var mı?:", has_cyc)


def run_automated_correctness_tests(num_trials: int = 55) -> None:
    """En az 50 rastgele çizgede üç algoritmanın uzaklıklarını karşılaştırır."""
    print(f"\n--- OTOMATİK DOĞRULUK TESTİ ({num_trials} RASTGELE ÇİZGE) ---")
    test_configs = [
        ("sparse", 20),
        ("sparse", 50),
        ("sparse", 120),
        ("sparse", 250),
        ("dense", 20),
        ("dense", 60),
        ("dense", 120),
    ]

    passed = 0
    for t in range(num_trials):
        gtype, v_count = test_configs[t % len(test_configs)]
        adj = generate_random_graph(v_count, gtype, seed=1000 + t)
        src = t % v_count

        d_arr = dijkstra_array(adj, src)
        d_heap = dijkstra_min_heap(adj, src)
        d_bf, neg_cyc = bellman_ford(adj, src)

        assert not neg_cyc, "Negatif olmayan çizgede negatif çevrim çıkmamalı."
        assert d_bf is not None
        assert d_arr == d_heap, f"Uyuşmazlık (dizi vs yığın) trial={t}"
        assert d_arr == d_bf, f"Uyuşmazlık (dizi vs bellman-ford) trial={t}"
        passed += 1

    print(f"Başarılı test sayısı: {passed}/{num_trials} (%100 uyum).")


def benchmark_experiments(repeats: int = 5) -> None:
    """
    Her (algoritma, girdi türü, V) üçlüsü için en az `repeats` tekrar ile
    süre ölçer, süre-V grafiğini çizer ve oran tablosunu yazdırır.
    """
    print(f"\n--- DENEYSEL SÜRE ÖLÇÜMÜ (HER ÜÇLÜ İÇİN {repeats} TEKRAR) ---")
    sparse_v = [100, 500, 1000, 2000, 5000, 10000]
    dense_v = [100, 500, 1000, 2000]
    bf_sparse_limit = 5000
    bf_dense_limit = 1000

    results: List[Dict[str, object]] = []

    for gtype, v_list in [("sparse", sparse_v), ("dense", dense_v)]:
        for v in v_list:
            adj = generate_random_graph(v, gtype, seed=5000 + v)
            e_count = sum(len(lst) for lst in adj)

            # 1. Dizi tabanlı Dijkstra
            t_arr_samples = []
            for _ in range(repeats):
                t0 = time.perf_counter()
                dijkstra_array(adj, 0)
                t_arr_samples.append(time.perf_counter() - t0)
            t_arr = sum(t_arr_samples) / repeats
            results.append({"algo": "Dijkstra_Dizi", "type": gtype, "V": v, "E": e_count, "T": t_arr})

            # 2. Min-heap tabanlı Dijkstra
            t_heap_samples = []
            for _ in range(repeats):
                t0 = time.perf_counter()
                dijkstra_min_heap(adj, 0)
                t_heap_samples.append(time.perf_counter() - t0)
            t_heap = sum(t_heap_samples) / repeats
            results.append({"algo": "Dijkstra_Heap", "type": gtype, "V": v, "E": e_count, "T": t_heap})

            # 3. Bellman-Ford (üst sınır dahilinde)
            bf_limit = bf_sparse_limit if gtype == "sparse" else bf_dense_limit
            if v <= bf_limit:
                t_bf_samples = []
                for _ in range(repeats):
                    t0 = time.perf_counter()
                    bellman_ford(adj, 0)
                    t_bf_samples.append(time.perf_counter() - t0)
                t_bf = sum(t_bf_samples) / repeats
                results.append({"algo": "Bellman_Ford", "type": gtype, "V": v, "E": e_count, "T": t_bf})

    print(
        f"{'Algoritma':<15} | {'Tür':<6} | {'V':>6} | {'E':>8} | {'T_ort (s)':>12} | "
        f"{'T/V^2':>13} | {'T/((V+E)logV)':>15} | {'T/(V*E)':>14}"
    )
    print("-" * 112)

    for row in results:
        v_val = int(row["V"])
        e_val = int(row["E"])
        t_val = float(row["T"])
        denom_v2 = float(v_val * v_val)
        denom_vlog = float((v_val + e_val) * max(1.0, math.log2(max(2, v_val))))
        denom_ve = float(max(1, v_val * e_val))

        print(
            f"{str(row['algo']):<15} | {str(row['type']):<6} | {v_val:>6} | {e_val:>8} | "
            f"{t_val:>12.6e} | {t_val / denom_v2:>13.3e} | {t_val / denom_vlog:>15.3e} | "
            f"{t_val / denom_ve:>14.3e}"
        )

    if HAS_MATPLOTLIB:
        for gtype, title_tr, fname in [
            ("sparse", "Seyrek Çizgelerde (E ≈ 4V) Süre–V Grafiği", "runtime_sparse.png"),
            ("dense", "Yoğun Çizgelerde (E ≈ V^2/4) Süre–V Grafiği", "runtime_dense.png"),
        ]:
            plt.figure(figsize=(8, 5))
            for algo_name, label_tr in [
                ("Dijkstra_Dizi", "Dizi Tabanlı Dijkstra O(V^2)"),
                ("Dijkstra_Heap", "İkili Yığın Dijkstra O((V+E) log V)"),
                ("Bellman_Ford", "Bellman-Ford O(VE)"),
            ]:
                sub = [r for r in results if r["type"] == gtype and r["algo"] == algo_name]
                if sub:
                    xs = [int(r["V"]) for r in sub]
                    ys = [float(r["T"]) for r in sub]
                    plt.plot(xs, ys, marker="o", label=label_tr)
            plt.title(title_tr)
            plt.xlabel("Düğüm Sayısı (V)")
            plt.ylabel("Ortalama Çalışma Süresi (saniye)")
            plt.grid(True, linestyle="--", alpha=0.6)
            plt.legend()
            plt.tight_layout()
            plt.savefig(fname, dpi=150)
            plt.close()
        print("\nGrafikler kaydedildi: runtime_sparse.png ve runtime_dense.png")
    else:
        print("\nNot: Grafik çizimi için 'matplotlib' kurulu değil; tablo değerleri üretildi.")


def run_campus_district_application() -> None:
    """22 düğüm ve 44 kenar içeren kampüs/ilçe yol ağı uygulaması."""
    print("\n--- KAMPÜS / İLÇE YOL AĞI UYGULAMASI (22 DÜĞÜM, 44 KENAR) ---")
    nodes = [
        "00_Ana_Kapi", "01_Guvenlik_Noktasi", "02_Muhendislik_Fak", "03_Ogrenci_Yurtlari",
        "04_Yemekhane", "05_Sosyal_Merkez", "06_Fen_Edebiyat", "07_Merkez_Kutuphane",
        "08_Stadyum", "09_Saglik_Merkezi", "10_Arastirma_Lab", "11_Bilgisayar_Merk",
        "12_Egitim_Fak", "13_Kultur_Kongre", "14_Hastane_Kavsagı", "15_Botanik_Park",
        "16_Lojmanlar", "17_Sanayi_Cikisi", "18_Hukuk_Fak", "19_Teknopark",
        "20_Batı_Kapi", "21_Otogar_Baglantisi",
    ]
    n = len(nodes)
    adj: List[List[Tuple[int, int]]] = [[] for _ in range(n)]

    # 44 yönlü yol kenarı: (u, v, sure_dk)
    roads = [
        (0, 1, 2), (0, 2, 5), (0, 3, 6), (1, 2, 3), (1, 4, 4),
        (2, 5, 4), (2, 6, 3), (3, 4, 2), (3, 8, 5), (4, 5, 3),
        (4, 7, 5), (5, 7, 2), (5, 11, 4), (6, 7, 3), (6, 10, 4),
        (7, 11, 2), (7, 12, 4), (8, 9, 4), (8, 15, 3), (9, 14, 3),
        (10, 11, 2), (10, 19, 5), (11, 13, 3), (11, 19, 6), (12, 13, 2),
        (12, 18, 4), (13, 14, 4), (13, 17, 5), (14, 17, 3), (14, 21, 6),
        (15, 16, 3), (15, 20, 4), (16, 14, 5), (16, 20, 2), (17, 19, 3),
        (17, 21, 4), (18, 13, 3), (18, 21, 5), (19, 21, 4), (20, 14, 4),
        (20, 21, 7), (1, 6, 6), (9, 12, 5), (15, 9, 2),
    ]
    assert len(roads) == 44

    for u, v, w in roads:
        adj[u].append((v, w))

    pairs = [
        (0, 14),   # Ana Kapı -> Hastane Kavşağı
        (3, 19),   # Öğrenci Yurtları -> Teknopark
        (7, 21),   # Merkez Kütüphane -> Otogar Bağlantısı
    ]

    for s, t in pairs:
        d_arr = dijkstra_array(adj, s)
        d_heap = dijkstra_min_heap(adj, s)
        d_bf, _ = bellman_ford(adj, s)
        assert d_bf is not None
        assert d_arr[t] == d_heap[t] == d_bf[t]
        print(f"Güzergah {nodes[s]} -> {nodes[t]}: En kısa süre = {int(d_arr[t])} dk")


if __name__ == "__main__":
    demo_negative_edge_and_cycle()
    run_automated_correctness_tests(num_trials=55)
    benchmark_experiments(repeats=5)
    run_campus_district_application()
