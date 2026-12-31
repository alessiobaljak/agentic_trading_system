"""Domanda 6: quanto sposta, nel 2025-2026, ogni differenza fra il calcolo della 224 e le righe che il paper ha gia' (stessi pezzi, altre scelte). In memoria, nessun file scritto."""
import io, subprocess, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova224_apertura")
import numpy as np, pandas as pd, conto_mio as M
D = M.dati(); P, info = M.posizioni(D); cal = D["cal"]; c = D["c"]
per = (cal >= M.INI) & (cal <= M.FIN)
def due(nome, PP=P, DD=D, **kw):
    o = []
    for n, q in (("A", M.Q_A), ("U", M.Q_U)):
        W = M.unisci(PP, q); x, _ = M.conto(DD, W, M.moltiplicatore(DD, W), **kw); k = M.mis(x, c); o.append(k)
    a, u = o; print(f"{nome:<66} A {a['annuo']*100:5.2f}% {a['discesa']*100:6.2f}% {a['sharpe']:.2f} | U {u['annuo']*100:5.2f}% {u['discesa']*100:6.2f}% | A-U {(a['annuo']-u['annuo'])*100:+.2f}")
due("come la prova")
P1 = dict(P); P1["153"] = {s: v * (0.95 if s == "IEF" else 1) for s, v in P["153"].items()}
due("153 con l'IEF al 95% (come il paper)", P1)
due("153 al 95% e interessi dal regolamento", P1, regolamento=True)
# VIX e VIX9D del Cboe di oggi (la fonte del paper per la 50) contro Yahoo
def cboe(s):
    t = subprocess.run(["curl", "-s", "-m", "60", f"https://cdn-api.cboe.com/api/global/us_indices/daily_prices/{s}_History.csv"], capture_output=True, text=True).stdout
    d = pd.read_csv(io.StringIO(t)); d.columns = [k.strip().upper() for k in d.columns]
    d.index = pd.to_datetime(d["DATE"]); k = "CLOSE" if "CLOSE" in d else d.columns[-1]
    return pd.to_numeric(d[k], errors="coerce").dropna().sort_index()
try:
    vx, v9 = cboe("VIX"), cboe("VIX9D")
    C = cal[per]
    print("VIX Cboe contro Yahoo nel 2025-2026: giorni oltre 0,05:", int(((vx.reindex(C) - D['vix'].reindex(C)).abs() > 0.05).sum()), " vuoti Cboe", int(vx.reindex(C).isna().sum()),
          " vuoti Yahoo", int(D['vix'].reindex(C).isna().sum()), " VIX9D diversi", int(((v9.reindex(C) - D['vix9d'].reindex(C)).abs() > 0.005).sum()))
    D2 = dict(D); D2["vix"], D2["vix9d"] = vx, v9
    P2, _ = M.posizioni(D2)
    print("  giorni di posizione diversi: 50", int((P2['50']['SPY'][1][per] != P['50']['SPY'][1][per]).sum()), " VIX", int((P2['VIX']['SPY'][1][per] != P['VIX']['SPY'][1][per]).sum()))
    due("VIX e VIX9D del Cboe", P2)
except Exception as e:
    print("Cboe non arrivato:", repr(e)[:200])
# 60 e 61 che partono da zero a una data qualunque (come ha fatto il paper il 15/12/2026) invece che dalla storia della prova: la banda e la soglia ricordano il passato
def da_zero(D, inizio):
    r = D["ch"]["SPY"].pct_change(); vol = (r.rolling(21).std() * 252 ** .5).to_numpy(); n = len(cal); i0 = int(np.flatnonzero(cal >= inizio)[0])
    w = P["60"]["SPY"][1].copy(); sett = cal.isocalendar().week.to_numpy(); att = min(max(0.15 / vol[i0], 0.25), 1.5); w[i0 + 1:] = att
    for t in range(i0 + 1, n - 1):
        if sett[t] != sett[t + 1]:
            nv = min(max(0.15 / vol[t], 0.25), 1.5)
            if abs(nv - att) >= 0.10 - 1e-12: att = nv
            w[t + 1:] = att
    cl = ["TLT", "GLD", "DBC", "UUP"]; A = D["ch"][cl]; sg = A.pct_change(fill_method=None).rolling(63).std() * 252 ** .5; mo = A / A.shift(252) - 1
    lim = lambda p: p * min(1.0, 1.5 / max(np.abs(p).sum(), 1e-12)); cur = np.zeros(4); G = {s: P["61"][s][1].copy() for s in cl}
    for t in [i0] + [t for t in range(i0 + 1, n - 1) if cal[t].month != cal[t + 1].month]:
        ob = lim(np.where(mo.iloc[t] > 0, 1.0, -1.0) * np.minimum(0.04 / sg.iloc[t].to_numpy(), 0.5))
        cur = lim(np.where((np.sign(ob) != np.sign(cur)) | (np.abs(ob - cur) >= 0.10 - 1e-12), ob, cur))
        for j, s in enumerate(cl): G[s][t + 1:] = cur[j]
    PP = dict(P)
    def ap(w): return np.vstack([np.r_[0, w[:-1]], w])
    PP["60"] = {s: (ap(w) if s == "SPY" else v) for s, v in P["60"].items()}
    PP["61"] = {s: (ap(G[s]) if s in cl else v) for s, v in P["61"].items()}
    return PP
E_ = []
for g in pd.date_range("2024-01-15", "2024-12-15", freq="MS") + pd.Timedelta(days=14):
    PP = da_zero(D, g); dif60 = np.abs(PP["60"]["SPY"][1] - P["60"]["SPY"][1])[per]; dif61 = sum(np.abs(PP["61"][s][1] - P["61"][s][1]) for s in ("TLT", "GLD", "DBC", "UUP"))[per]
    W = M.unisci(PP, M.Q_A); x, _ = M.conto(D, W, M.moltiplicatore(D, W)); E_.append((g.date(), round(M.mis(x, c)["annuo"] * 100, 2), int((dif60 > 1e-6).sum()), round(dif60.max(), 2), int((dif61 > 1e-6).sum()), round(dif61.max(), 2)))
print("60 e 61 fatte partire da zero a meta' di ogni mese del 2024 (data, annuo di A, giorni diversi 60, scarto max, giorni diversi 61, scarto max):")
for e in E_: print("  ", *e)
# il conto che riparte un altro giorno (capitale e quote intere)
for g in ("2025-01-02", "2025-01-15", "2025-02-03"):
    W = M.unisci(P, M.Q_A); x, _ = M.conto(D, W, M.moltiplicatore(D, W), ini=pd.Timestamp(g)); y = M.spy_tenuto(D, ini=pd.Timestamp(g)); W = M.unisci(P, M.Q_U); u, _ = M.conto(D, W, M.moltiplicatore(D, W), ini=pd.Timestamp(g))
    print(f"partenza {g}: A {M.mis(x, c)['annuo']*100:.2f}%  U {M.mis(u, c)['annuo']*100:.2f}%  SPY {M.mis(y, c)['annuo']*100:.2f}%")
# valore del conto noto alla decisione: quote calcolate con la chiusura prima (chi manda ordini in quote non conosce il prezzo d'esecuzione)
q = M.unisci(P, M.Q_A) * M.moltiplicatore(D, M.unisci(P, M.Q_A))[None, :, None]
print("posizioni di A a fine dati (11/12/2026), quota del conto dopo il moltiplicatore:", {s: round(float(q[1][-1][j]), 3) for j, s in enumerate(M.ST)}, " m", round(float(M.moltiplicatore(D, M.unisci(P, M.Q_A))[-1]), 3))
print("60 alla fine", round(P["60"]["SPY"][1][-1], 4), " 61 alla fine", {s: round(P["61"][s][1][-1], 4) for s in ("TLT", "GLD", "DBC", "UUP")}, " 96", P["96"]["SPY"][1][-1], " 116", P["116"]["SPY"][1][-1], " 56", P["56"]["SPY"][1][-1])
