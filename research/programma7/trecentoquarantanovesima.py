"""Prova 349 (TRECENTOQUARANTANOVESIMA.md, con le scelte chiuse prima del calcolo). Solo 2021-2024."""
import sys, json, datetime as dt
from pathlib import Path
REPO = "/home/user/agentic_trading_system"
sys.path.insert(0, REPO)
import numpy as np, pandas as pd
from research.src import lettori

QUI = Path(__file__).resolve().parent
OUT = QUI / "risultati_trecentoquarantanovesima"
E = dt.date(1970, 1, 1)
def D(a, m, g): return (dt.date(a, m, g) - E).days
def data(d): return E + dt.timedelta(int(d))
PRIMO, ULTIMO = D(2021, 1, 1), D(2024, 12, 31)
FUORI = set("BTC ETH BCH BNB DOT FIL TRX ARB SLP REEF AXS LOOM USDC USDT PAXG XRP".split())
V = {"A": dict(n=7, passo=7), "B": dict(n=1, passo=1), "C": dict(n=7, passo=7, solo="short", copertura=True)}

p = lettori.giornaliere(); s = lettori.saldi_ethereum()
S = list(p["simboli"]); t0 = int(p["t0"])
base = [x.partition("_prima_del_")[0] for x in S]
col = {}
for g in s.columns:
    c = [(j, m) for pre, m in (("", 1), ("1000", 1000), ("1000000", 10**6)) for j in range(len(S)) if base[j] == pre + g + "USDT"]
    if c: col[g] = c
Cg, Vg = p["close"], p["quote_volume"]
sd = {(dt.date.fromisoformat(x) - E).days: r for x, r in zip(s.index, s.to_numpy())}
G = list(s.columns)

def segnali(d, n):
    """(colonna, flusso) delle ammesse alla decisione del giorno d: solo dati fino alle 00:00 di d."""
    r = d - t0
    w = Vg[r-30:r]
    idx = np.flatnonzero(np.all((w > 0) & np.isfinite(Cg[r-30:r]), axis=0))
    med = dict(zip(idx, np.median(w[:, idx], axis=0)))
    top = set(sorted(idx, key=lambda j: (-med[j], S[j]))[:100])
    out = []
    for k, g in enumerate(G):
        if g in FUORI or g not in col: continue
        c = [x for x in col[g] if x[0] in top]
        if not c: continue
        j, m = c[0]
        a, b = sd[d][k], sd[d-n][k]
        if a > 0 and b > 0:
            out.append((int(j), round(float((a - b) * Cg[r-1, j] / m / med[j]), 12)))
    return out

def decisioni(v):
    n, passo = v["n"], v["passo"]
    giorni = range(D(2021, 1, 4), D(2024, 12, 30), 7) if passo == 7 else range(PRIMO, ULTIMO + 1)
    return {d: segnali(d, n) for d in giorni}

# ---- prezzi: solo le colonne che possono servire, più Bitcoin
usate = sorted({j for c in col.values() for j, _ in c} | {S.index("BTCUSDT")})
J = len(usate); pos = {j: i for i, j in enumerate(usate)}; BTC = pos[S.index("BTCUSDT")]
nomi = [S[j] for j in usate]
T = ULTIMO - PRIMO + 1
rr = np.arange(PRIMO, ULTIMO + 1) - t0
vol = np.nan_to_num(Vg[rr][:, usate])
def ff(a): return pd.DataFrame(a).ffill().to_numpy()
cl_all = np.where(Vg[:, usate] > 0, p["close"][:, usate], np.nan)
CL = ff(cl_all)[rr]; CLP = ff(cl_all)[rr - 1]
HI = p["high"][rr][:, usate]; LO = p["low"][rr][:, usate]
stim = np.nan_to_num(p["funding_stimato"][rr][:, usate].astype(float)) > 0
ultimo_vivo = np.array([np.flatnonzero(Vg[:, j] > 0)[-1] + t0 if (Vg[:, j] > 0).any() else 0 for j in usate])
MIN = json.load(open(REPO + "/research/src/minimi_binance.json"))["filtri"]
passo_q = np.array([MIN.get(n.partition("_prima_del_")[0], {}).get("passo", 0.0) for n in nomi])
minimo = np.array([MIN.get(n.partition("_prima_del_")[0], {}).get("valore_minimo", 5.0) for n in nomi])
passo_q[BTC], minimo[BTC] = 0.001, 50.0
costo = np.full(J, 0.0007); costo[BTC] = 0.0006
for i, n in enumerate(nomi):
    if n in ("BTCUSDT", "ETHUSDT", "SOLUSDT"): costo[i] = 0.0006

OH, PX, FE, FL = {}, {}, {}, {}
for H in (1, 2):
    OH[H] = np.full((T, J), np.nan); PX[H] = np.full((T, J), np.nan); FE[H] = np.zeros((T, J)); FL[H] = np.zeros((T, J))
manca = []
for i, n in enumerate(nomi):
    try:
        o = lettori.ore(n)
    except lettori.DatoMancante:
        manca.append("ore " + n); continue
    h = o.index.to_numpy(); op = o["open"].to_numpy()
    dd = h // 24 - PRIMO; hh = h % 24
    dentro = (dd >= 0) & (dd < T)
    for H in (1, 2):
        m = dentro & (hh == H); OH[H][dd[m], i] = op[m]
        m = dentro & (hh >= H)
        u, k = np.unique(dd[m], return_index=True); PX[H][u, i] = op[m][k]
        PX[H][:, i] = np.where(vol[:, i] > 0, PX[H][:, i], np.nan)
        OH[H][:, i] = np.where(vol[:, i] > 0, OH[H][:, i], np.nan)
    try:
        f = lettori.funding(n)
    except lettori.DatoMancante:
        manca.append("funding " + n); continue
    ts = np.round(f["ts"].to_numpy() / 60000).astype(np.int64)  # minuti
    rate = f.iloc[:, 1].to_numpy(float)
    ora = ts // 60
    k = np.searchsorted(h, ora, side="right") - 1
    ok = k >= 0
    prezzo = np.where(h[np.clip(k, 0, None)] == ora, op[np.clip(k, 0, None)], o["close"].to_numpy()[np.clip(k, 0, None)])
    gd = (ts - 1) // 1440 - PRIMO            # il regolamento delle 00:00 chiude il giorno prima
    mm = (ts - 1) % 1440 + 1                  # minuti dopo le 00:00, 1..1440
    ok &= (gd >= 0) & (gd < T) & (ts < (ULTIMO + 1) * 1440)  # escluso il 1/1/2025 00:00
    for H in (1, 2):
        m = ok & (mm <= H * 60); np.add.at(FE[H][:, i], gd[m], (rate * prezzo)[m])
        m = ok & (mm > H * 60); np.add.at(FL[H][:, i], gd[m], (rate * prezzo)[m])

def griglia(q):
    out = np.where(passo_q > 0, np.sign(q) * np.floor(np.abs(q) / np.where(passo_q > 0, passo_q, 1) + 1e-9) * passo_q, q)
    return np.where(np.abs(out) < 1e-9, 0.0, out)

def simula(v, dec, H=1, lato=None, copertura=None, mescola=None, dettagli=False, severo=False):
    lato = lato or v.get("solo", "entrambi"); cop = v.get("copertura", False) if copertura is None else copertura
    q = np.zeros(J); bersaglio = np.full(J, np.nan); flag = np.zeros(J, bool)
    eq = 1000.0; cst = costo
    serie = np.zeros(T); senza_f = np.zeros(T); peggio = np.zeros(T)
    tot = dict(lordo=0.0, spese=0.0, funding=0.0, scambiato=0.0, sotto_minimo=0, rinviate=0, saltate_no_candela=0, stimati=0, ordini=0, scoperto=0.0)
    op = {}; chiuse = []; coin = np.zeros(J); lati = []
    def reg(i, g, sp, fu):                    # contabilità dell'operazione aperta sulla colonna i
        o = op.get(i)
        if o is not None:
            o[0] += g; o[1] += sp; o[2] += fu
    def scambia(i, nuovo, prezzo, t, tipo):
        nonlocal eq
        delta = nuovo - q[i]
        if delta == 0: return 0.0
        val = abs(delta) * prezzo; fee = val * cst[i]
        eq -= fee; tot["spese"] += fee; tot["scambiato"] += val; tot["ordini"] += 1
        if i != BTC: coin[i] -= fee
        if dettagli and i != BTC:
            if q[i] == 0:
                op[i] = [0.0, fee, 0.0, t, int(np.sign(nuovo)), val]
            else:
                reg(i, 0.0, fee, 0.0)
                if nuovo == 0:
                    o = op.pop(i); chiuse.append((i, o[4], o[3] + PRIMO, t + PRIMO, o[0], o[1], o[2], o[5], tipo))
        q[i] = nuovo
        return fee
    for t in range(T):
        d = PRIMO + t; eq0 = eq; fl_flag = 0.0
        p0 = np.nan_to_num(CLP[t]); p1 = np.where(np.isfinite(OH[H][t]), OH[H][t], p0); p1 = np.where(np.isfinite(p1), p1, 0.0); p2 = np.nan_to_num(CL[t])
        pH_fund = p1
        hq = q[BTC]
        def segmento(prima, dopo, F):
            nonlocal eq, fl_flag
            g = q * (dopo - prima); f = q * F[t]
            if stim[t].any():
                extra = np.where(stim[t], np.abs(q) * dopo * 0.00075, 0.0); f = f + extra; tot["stimati"] += int((extra > 0).sum())
            eq += g.sum() - f.sum(); tot["lordo"] += g.sum(); tot["funding"] += f.sum()
            netto = g - f
            coin[:] += netto
            if cop and q[BTC] != 0:
                w = np.abs(q * dopo); w[BTC] = 0.0
                if w.sum() > 0:
                    w /= w.sum(); coin[:] += w * netto[BTC]; coin[BTC] -= netto[BTC]
                    fl_flag += netto[BTC] * w[flag].sum()
                    for i in list(op):
                        reg(i, g[BTC] * w[i], 0.0, f[BTC] * w[i])
            fl_flag += netto[flag].sum()
            for i in list(op):
                reg(i, g[i], 0.0, f[i])
        segmento(p0, p1, FE[H])
        fine_settimanale = v["passo"] == 7 and d == D(2024, 12, 30)
        decide = d in dec or fine_settimanale
        if decide:
            righe = dec.get(d, [])
            if mescola is not None and righe:
                val = mescola.permutation([x for _, x in righe]); righe = [(j, float(x)) for (j, _), x in zip(righe, val)]
            k = len(righe) // 5
            bersaglio = np.zeros(J); nuovoflag = np.zeros(J, bool)
            if k >= 5:
                ordine = sorted(righe, key=lambda r: (r[1], S[r[0]]))
                scelte = []
                if lato in ("entrambi", "long"): scelte += [(j, x, 1) for j, x in ordine[:k]]
                if lato in ("entrambi", "short"):
                    scelte += [(j, x, -1) for j, x in sorted(righe, key=lambda r: (-r[1], S[r[0]]))[:k]]
                for j, x, segno in scelte:
                    bersaglio[pos[j]] = segno * 0.5 / k; nuovoflag[pos[j]] = abs(x) > 1
                lati.append((d, len(righe), k))
            elif dettagli: lati.append((d, len(righe), 0))
        # ordini: alla decisione tutti; negli altri giorni solo le uscite rimaste in sospeso
        pend = np.isfinite(bersaglio) & (bersaglio == 0) & (q != 0)
        pend[BTC] = False
        if decide or pend.any():
            eqH = eq
            possibili = np.flatnonzero((q != 0) | (np.nan_to_num(bersaglio) != 0)) if decide else np.flatnonzero(pend)
            possibili = [int(i) for i in possibili if i != BTC]
            # prima uscite e riduzioni
            for i in possibili:
                w = bersaglio[i]
                if q[i] != 0 and (w == 0 or np.sign(w) != np.sign(q[i])):
                    px = PX[H][t, i]
                    if not np.isfinite(px):
                        tot["rinviate"] += 1; continue
                    if px != p1[i]:          # ora mancante: esce alla prima candela dopo
                        corr = q[i] * (px - p1[i]); eq += corr; tot["lordo"] += corr; coin[i] += corr; reg(i, corr, 0, 0); p1[i] = px
                    fee = scambia(i, 0.0, px, t, "cambio lato" if w != 0 else ("fine" if fine_settimanale else "fuori classifica"))
                    if flag[i]: fl_flag -= fee
            if decide:
                flag = nuovoflag
                cand = []
                for i in possibili:
                    w = bersaglio[i]
                    if w == 0: continue
                    px = OH[H][t, i]
                    if not np.isfinite(px):
                        tot["saltate_no_candela"] += 1; continue
                    if q[i] != 0 and np.sign(w) != np.sign(q[i]): continue  # chiusura in sospeso
                    nq = float(np.where(passo_q[i] > 0, np.sign(w) * np.floor(abs(w) * eqH / px / (passo_q[i] or 1) + 1e-9) * passo_q[i], w * eqH / px))
                    cand.append((abs(nq) > abs(q[i]), i, nq, px))
                for _, i, nq, px in sorted(cand, key=lambda c: c[0]):
                    if nq != q[i] and abs(nq - q[i]) * px < minimo[i] and nq != 0:
                        tot["sotto_minimo"] += 1; continue
                    fee = scambia(i, nq, px, t, "fuori classifica")
                    if flag[i]: fl_flag -= fee
            if cop:
                px = OH[H][t, BTC]
                if np.isfinite(px):
                    w = q * p1; w[BTC] = 0.0
                    val = -w.sum()
                    nq = float(np.floor(max(val, 0) / px / 0.001 + 1e-9) * 0.001)
                    if nq == 0 or abs(nq - q[BTC]) * px >= minimo[BTC]:
                        agg = np.abs(w); tot_w = agg.sum()
                        fee = scambia(BTC, nq, px, t, "")
                        if tot_w > 0:
                            coin[:] -= fee * agg / tot_w; fl_flag -= fee * agg[flag].sum() / tot_w
                            for i in list(op):
                                reg(i, 0.0, fee * agg[i] / tot_w, 0.0)
                    else:
                        tot["sotto_minimo"] += 1
                    tot["scoperto"] += max(val - q[BTC] * px, 0) / max(eq, 1)
        if dettagli:
            lp = np.where(q > 0, LO[t], HI[t]); lp = np.where(np.isfinite(lp), lp, p1)
        segmento(p1, p2, FL[H])
        if dettagli:
            peggio[t] = eq + (q * (lp - p2)).sum()
            n_l = int((np.delete(q, BTC) > 0).sum()); n_s = int((np.delete(q, BTC) < 0).sum())
            ex = np.abs(q * p2); exb = np.delete(ex, BTC)
            tot.setdefault("giorni_pos", []).append((n_l, n_s, float(exb.max() / eq), float(ex.sum() / eq), float((q * p2).sum() / eq)))
        # moneta sparita: ultima chiusura con scambi
        for i in np.flatnonzero((q != 0) & (ultimo_vivo == d) & (d < ULTIMO)):
            fee = scambia(int(i), 0.0, p2[i], t, "sparita"); bersaglio[i] = 0.0
            if flag[i]: fl_flag -= fee
        if d == ULTIMO:
            agg = np.abs(q * p2); agg[BTC] = 0.0; tw = agg.sum()
            if q[BTC] != 0:
                fee = scambia(BTC, 0.0, p2[BTC], t, "")
                if tw > 0:
                    coin[:] -= fee * agg / tw; fl_flag -= fee * agg[flag].sum() / tw
                    for i in list(op):
                        reg(i, 0.0, fee * agg[i] / tw, 0.0)
            for i in np.flatnonzero(q != 0):
                fee = scambia(int(i), 0.0, p2[i], t, "fine")
                if flag[i]: fl_flag -= fee
        serie[t] = eq / eq0 - 1
        senza_f[t] = (eq - eq0 - fl_flag) / eq0
        if eq <= 0:
            tot["zero"] = str(data(d)); break
    return dict(serie=serie, senza_flussi=senza_f, peggio=peggio, finale=eq, tot=tot, chiuse=chiuse, coin=coin, lati=lati)

LUN = np.arange(D(2021, 1, 4), D(2024, 12, 29), 7)
def settimane(x):
    return pd.Series([np.prod(1 + x[w - PRIMO: w - PRIMO + 7]) - 1 for w in LUN], index=LUN)
def misure(x):
    c = np.cumprod(1 + x); w = settimane(x)
    picco = np.maximum.accumulate(np.r_[1.0, c])[1:]
    return dict(netto=float(c[-1] - 1), discesa=float((c / picco - 1).min()), sh_giorni=float(x.mean() / x.std(ddof=1) * 365**0.5) if x.std() else 0.0,
                sh_settimane=float(w.mean() / w.std(ddof=1) * 52**0.5) if w.std() else 0.0, somma_settimane=float(w.sum()))
def anni(x):
    g = np.array([data(PRIMO + t).year for t in range(T)])
    return {a: float(np.prod(1 + x[g == a]) - 1) for a in (2021, 2022, 2023, 2024)}
