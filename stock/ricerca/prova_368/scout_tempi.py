"""Tempi dei modelli su numeri finti (nessun prezzo letto), con 2 processori: 400.000 righe x 480 misure."""
import os
os.environ["OMP_NUM_THREADS"] = "2"
os.environ["OPENBLAS_NUM_THREADS"] = "2"
os.environ["MKL_NUM_THREADS"] = "2"
import resource, time, warnings
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.neural_network import MLPRegressor

warnings.filterwarnings("ignore")
g = np.random.default_rng(1)
n, p = 400_000, 480
X = (g.random((n, p), dtype=np.float32) - 0.5)
y = (g.random(n, dtype=np.float32) - 0.5)

t = time.time()
HistGradientBoostingRegressor(max_iter=20, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=1000, l2_regularization=1.0, max_features=0.5, early_stopping=False, random_state=1).fit(X, y)
a = time.time() - t
t = time.time()
HistGradientBoostingRegressor(max_iter=60, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=1000, l2_regularization=1.0, max_features=0.5, early_stopping=False, random_state=1).fit(X, y)
b = time.time() - t
print("alberi: 20 giri", round(a), "s; 60 giri", round(b), "s; stima 200 giri", round(a + (b - a) / 40 * 180), "s")

t = time.time()
MLPRegressor(hidden_layer_sizes=(64, 32, 16), alpha=1e-3, batch_size=2048, learning_rate_init=1e-3, max_iter=2, early_stopping=False, random_state=1).fit(X, y)
a = time.time() - t
print("rete: 2 passate", round(a), "s; stima 15 passate", round(a / 2 * 15), "s")

t = time.time()
W = (g.standard_normal((p, 1000)) * np.sqrt(12 / p)).astype(np.float32)
c = g.standard_normal(1000).astype(np.float32)
m = p + 1000
S = np.zeros((m, m), np.float64)
q = np.zeros(m)
for i in range(0, n, 20000):
    Z = np.concatenate([X[i:i + 20000], np.maximum(X[i:i + 20000] @ W + c, 0)], axis=1)
    S += Z.T @ Z
    q += Z.T @ y[i:i + 20000]
np.linalg.solve(S / n + 1e-3 * np.eye(m), q / n)
print("rette su trasformazioni casuali:", round(time.time() - t), "s; memoria massima GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 1))

# rete di correlazioni di 1.000 titoli su 250 sedute, coppie con ritardo 1..5, gruppi
from sklearn.cluster import KMeans
t = time.time()
R = g.standard_normal((250, 1000))
R = (R - R.mean(0)) / R.std(0)
C = R.T @ R / 250
for k in range(1, 6):
    L = R[:-k].T @ R[k:] / (250 - k)
ev, V = np.linalg.eigh(C)
for K in (10, 50):
    KMeans(K, n_init=5, random_state=1).fit(V[:, -20:])
np.linalg.eigh(1j * (L - L.T))
print("una ricostruzione della rete:", round(time.time() - t, 1), "s")
