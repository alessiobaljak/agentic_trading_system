"""Prova 305 (TRECENTOCINQUESIMA.md con la sezione «Chiuso prima del calcolo», commit 707a7e9; le 18 chiusure per intero in
verifica_trecentocinquesima.md): ordini d'acquisto in attesa molto sotto il prezzo sulle 100 monete di F5. OA-A (5 scarti, 4 ore), OA-B
(8 scarti, 4 ore), OA-C (5 scarti, 24 ore). Dati solo con research/src/vault.py (fino al 31 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentocinquesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import duecentonovantacinquesima as d295, prima as pr
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import anni_neg, comp, disc, riferimento_g1, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentocinquesima"
ID = "trecentocinquesima"
SEME, GIRI, ESTRAZIONI = 305, 200, 1000
MAKER, TAKER, SCARTO_LARGO, QUOTA, MARGINE, CODA = 0.0002, 0.0005, 0.0015, 0.02, 0.999, 0.995
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)
LUNEDI = d295.LUNEDI
H0 = sc.giorno(2020, 11, 1) * 24
IDX = np.arange(H0, (vault.GIORNO_FINE + 1) * 24)
N = len(IDX)
A0, B0 = PRIMO * 24 - H0, (ULTIMO + 1) * 24 - H0          # [A0, B0) = le ore del periodo
ANNO = pd.to_datetime(IDX * 3600, unit="s").year.to_numpy()
ANNI = (2021, 2022, 2023, 2024)
VARIANTI = {"OA-A": (5, 4), "OA-B": (8, 4), "OA-C": (5, 24)}
DODICI = [x + "USDT" for x in "ADA AVAX BNB BTC DOGE DOT ETH LINK LTC SOL TRX XRP".split()]
SCALA = "ordini limite su candele a 1 ora (4 o 24 ore dentro)"


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        Ud = pr.universo_del_giorno(np.arange(PRIMO, ULTIMO + 1), ps["lunedi"], ps["U"])
        cols = np.flatnonzero(Ud.any(axis=0))
        self.nomi = [self.sim[j] for j in cols]
        M = len(cols)
        self.uni = np.zeros((N, M), bool)
        self.uni[A0:B0] = np.repeat(Ud[:, cols], 24, axis=0)
        vuoto = lambda: np.full((N, M), np.nan)
        self.O, self.LOW, self.C, self.CF, sig = vuoto(), vuoto(), vuoto(), vuoto(), vuoto()
        self.scarto = np.zeros(M)
        self.F = []
        for k, s in enumerate(self.nomi):
            o = vault.ore_sviluppo(s)
            a = o[["open", "low", "close"]].reindex(IDX).to_numpy(float) if len(o) else np.full((N, 3), np.nan)
            base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
            if dal is not None:
                a[IDX < dal * 24] = np.nan                       # chiusura 3: niente ore di prima del rilancio
            self.O[:, k], self.LOW[:, k], self.C[:, k] = a.T
            self.CF[:, k] = pd.Series(a[:, 2]).ffill().to_numpy()
            sig[:, k] = np.log(pd.Series(a[:, 2])).diff().rolling(720, min_periods=500).std().to_numpy()
            self.scarto[k] = float(sc.m5.scarto(s))
            f = sc._regolamenti(base, False)[0]
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            ok = m < (vault.GIORNO_FINE + 1) * 1440
            if dal is not None:
                ok &= m >= dal * 1440
            if al is not None:
                ok &= m < al * 1440
            ordine = np.argsort(m[ok], kind="stable")
            m, tasso = m[ok][ordine], f["tasso"].to_numpy(float)[ok][ordine]
            # prezzo al pagamento: apertura dell'ora; se manca, l'ultima chiusura prima
            h = np.clip(m // 60 - H0, 0, N - 1)
            p = np.where(np.isfinite(self.O[h, k]), self.O[h, k], self.CF[np.maximum(h - 1, 0), k])
            val = np.where((m // 60 >= H0) & (m // 60 - H0 < N), tasso * p, 0.0)
            self.F.append((m, np.nan_to_num(val), np.concatenate([[0.0], np.cumsum(np.nan_to_num(val))])))
        self.CPREV = np.vstack([np.full((1, M), np.nan), self.C[:-1]])
        self.S1 = np.vstack([np.full((1, M), np.nan), sig[:-1]])


def eseguiti(d: Dati, k: float, H: int, soglia: float = MARGINE, uni: np.ndarray | None = None) -> list:
    """[(t, moneta, L)] in ordine di ora."""
    uni = d.uni if uni is None else uni
    L = d.CPREV * np.exp(-k * d.S1)
    with np.errstate(invalid="ignore"):
        cond = uni & (d.LOW <= L * soglia)
    cond[:A0] = False
    cond[B0 - H:] = False
    libero = np.zeros(cond.shape[1], int)
    out = []
    for t, j in zip(*np.nonzero(cond)):
        if t >= libero[j]:
            out.append((int(t), int(j), float(L[t, j])))
            libero[j] = t + H + 1
    return out


def operazione(d: Dati, t: int, j: int, L: float, H: int, largo: bool = False, mercato: bool = False) -> dict:
    """Una posizione di valore d'acquisto 1. ``mercato``: stesso acquisto a mercato alla chiusura dell'ora t."""
    s = float(d.scarto[j])
    p_in = float(d.C[t, j]) if mercato else L
    c_in = TAKER + s if mercato else MAKER
    c_out = TAKER + (SCARTO_LARGO if largo else s)
    v = d.CF[t:t + H + 1, j] / p_in - 1
    m, val, _ = d.F[j]
    a = np.searchsorted(m, (int(IDX[t]) + 1) * 60, "right" if mercato else "left")
    b = np.searchsorted(m, (int(IDX[t]) + H + 1) * 60, "right")
    fh = np.zeros(H + 1)
    for q in range(a, b):
        pos = max(0, int(-(-m[q] // 60)) - 1 - int(IDX[t]))          # l'ora alla cui chiusura è già pagato
        fh[pos:] += val[q] / p_in
    lordo = float(v[-1])
    uscita = c_out * (1 + lordo)
    netto = lordo - c_in - uscita - float(fh[-1])
    valore = v - c_in - fh
    valore[-1] -= uscita
    low = d.LOW[t:t + H + 1, j].copy()
    low = np.where(np.isfinite(low), low, d.CF[t:t + H + 1, j])
    if not mercato:
        low[0] = min(low[0], L)
    basso = low / p_in - 1 - c_in - fh
    return {"t": t, "j": j, "L": p_in, "lordo": lordo, "spese": c_in + uscita, "funding": float(fh[-1]), "netto": netto,
            "valore": valore, "basso": basso}


def conto(ops: list, H: int) -> dict:
    """Conto composto ora per ora: ogni ordine vale il 2% del conto alla chiusura di t-1."""
    per_ora = {}
    for o in ops:
        per_ora.setdefault(o["t"], []).append(o)
    pieno = np.zeros(N + H + 2)            # guadagno realizzato che compare dall'ora indicata
    aperto, sotto, posti, nozionale = (np.zeros(N + H + 2) for _ in range(4))
    E = np.ones(N)
    reale, prima, n_ap = 0.0, 1.0, np.zeros(N)
    for t in range(A0, B0):
        reale += pieno[t]
        for o in per_ora.get(t, ()):
            x = QUOTA * prima
            aperto[t:t + H + 1] += x * o["valore"]
            sotto[t:t + H + 1] += x * (o["basso"] - o["valore"])
            posti[t:t + H + 1] += 1
            nozionale[t:t + H + 1] += x
            pieno[t + H + 1] += x * o["valore"][-1]
        E[t] = 1 + reale + aperto[t]
        prima = E[t]
    assert np.isfinite(E).all()
    E = E[A0:B0]
    basso = np.minimum(E, E + sotto[A0:B0])
    Ev = np.concatenate([[1.0], E])
    picco = np.maximum.accumulate(Ev)
    eg = E[23::24]
    r = eg / np.concatenate([[1.0], eg[:-1]]) - 1
    giorni = pd.Series(r, index=np.arange(PRIMO, ULTIMO + 1))
    w = ((1 + giorni).groupby(ast._lunedi(giorni.index)).prod() - 1).reindex(LUNEDI)
    assert abs(comp(w) - (E[-1] - 1)) < 1e-9
    esp = posti[A0:B0] * QUOTA
    lordo = nozionale[A0:B0] / E
    per_anno_dd = {}
    for a in ANNI:
        m = ANNO[A0:B0] == a
        x = np.concatenate([[Ev[:-1][m][0]], E[m]])
        per_anno_dd[a] = float((x / np.maximum.accumulate(x) - 1).min())
    return {"giorni": giorni, "w": w, "E": E, "finale": float(E[-1] - 1), "discesa_oraria": float((Ev / picco - 1).min()),
            "discesa_pessimistica": float((basso / picco[:-1] - 1).min()), "discesa_oraria_per_anno": per_anno_dd,
            "minimo_conto_su_nozionale": float(np.min(np.where(nozionale[A0:B0] > 0, basso / np.maximum(nozionale[A0:B0], 1e-12), np.inf))),
            "esposizione_max": float(esp.max()), "esposizione_media": float(esp.mean()),
            "esposizione_media_quando_dentro": float(esp[esp > 0].mean()), "quota_tempo_dentro": float((esp > 0).mean()),
            "esposizione_sul_conto_max": float(lordo.max())}


def tabella(d: Dati, ops: list) -> pd.DataFrame:
    df = pd.DataFrame({k: [o[k] for o in ops] for k in ("t", "j", "L", "lordo", "spese", "funding", "netto")})
    df["ora"] = IDX[df["t"].to_numpy()]
    df["giorno"] = df["ora"] // 24
    df["anno"] = ANNO[df["t"].to_numpy()]
    df["moneta"] = [d.nomi[j] for j in df["j"]]
    df["nella_stessa_ora"] = df.groupby("t")["t"].transform("size")
    return df


def misure_op(df: pd.DataFrame) -> dict:
    x = df["netto"]
    return {"eseguiti": int(len(df)), "ore": int(df["t"].nunique()), "giorni": int(df["giorno"].nunique()),
            "media_lorda": float(df["lordo"].mean()), "media_netta": float(x.mean()), "mediana_netta": float(x.median()),
            "quota_in_guadagno": float((x > 0).mean()), "somma_netta": float(x.sum()), "media_spese": float(df["spese"].mean()),
            "media_funding": float(df["funding"].mean())}


def descrivi(d: Dati, ops: list, H: int) -> tuple:
    df = tabella(d, ops)
    c = conto(ops, H)
    r = misure_op(df)
    comp_anno = {a: float(v) for a, v in ast.per_anno_composto(c["w"]).items()}
    r["per_anno"] = {a: misure_op(df[df["anno"] == a]) | {"composto": comp_anno[a], "discesa_oraria": c["discesa_oraria_per_anno"][a]} for a in ANNI}
    r |= {"composto": c["finale"], "discesa_settimanale": disc(c["w"]), "sharpe_52": sharpe(c["w"]), "anni_negativi": anni_neg(c["w"])}
    r |= {k: c[k] for k in ("discesa_oraria", "discesa_pessimistica", "esposizione_max", "esposizione_media", "esposizione_media_quando_dentro",
                            "quota_tempo_dentro", "esposizione_sul_conto_max", "minimo_conto_su_nozionale")}
    g = df.groupby("giorno")["netto"].agg(["sum", "size"]).sort_values("sum", ascending=False, kind="stable")
    elenco = lambda x: [{"data": sc.data(int(i)), "somma_netta": float(v["sum"]), "eseguiti": int(v["size"])} for i, v in x.iterrows()]
    r["cinque_giorni_migliori"], r["cinque_giorni_peggiori"] = elenco(g.head(5)), elenco(g.tail(5).iloc[::-1])
    via = set(g.index[:5])
    resto = [o for o in ops if int(IDX[o["t"]] // 24) not in via]
    cs = conto(resto, H)
    r["senza_5_giorni_migliori"] = misure_op(tabella(d, resto)) | {"composto": cs["finale"], "sharpe_52": sharpe(cs["w"]),
                                   "discesa_oraria": cs["discesa_oraria"], "per_anno_composto": ast.per_anno_composto(cs["w"])}
    r["ore_con_piu_di_20"] = misure_op(df[df["nella_stessa_ora"] > 20])
    r["altre_ore"] = misure_op(df[df["nella_stessa_ora"] <= 20])
    return r, c, df


def a_caso(d: Dati, df: pd.DataFrame, H: int) -> dict:
    """Per ogni ora con eseguiti un'ora a caso dello stesso anno, stesse monete; acquisto a mercato all'apertura, uscita alla chiusura di t'+H."""
    M = d.O.shape[1]
    NET = np.full((N, M), np.nan, np.float64)
    ora = IDX.astype(np.int64)
    for j in range(M):
        p0 = d.O[:, j]
        px = np.r_[d.CF[H:, j], np.full(H, np.nan)]
        m, _, S = d.F[j]
        fund = (S[np.searchsorted(m, (ora + H + 1) * 60, "right")] - S[np.searchsorted(m, ora * 60, "right")]) / p0
        c = TAKER + d.scarto[j]
        NET[:, j] = px / p0 - 1 - c * (1 + px / p0) - fund
    ok = np.zeros(N, bool)
    ok[A0:B0 - H] = True
    amm = {a: np.flatnonzero(ok & (ANNO == a)) for a in ANNI}
    rng = np.random.default_rng(SEME)
    somma, conta = np.zeros(ESTRAZIONI), np.zeros(ESTRAZIONI)
    for t, gruppo in df.groupby("t", sort=True):
        ore = amm[ANNO[t]]
        scelte = ore[rng.integers(0, len(ore), ESTRAZIONI)]
        v = NET[np.ix_(scelte, gruppo["j"].to_numpy())]
        somma += np.nansum(v, axis=1)
        conta += np.isfinite(v).sum(axis=1)
    medie = somma / conta
    vero = float(df["netto"].mean())
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95)),
            "operazioni_valide_medie_per_estrazione": float(conta.mean())}


def compagna(c: pd.Series, b: pd.Series, q: pd.Series) -> dict:
    """I criteri (a)-(e), come nella prova 304 con seme 305 e senza limite di correlazione."""
    assert not b.isna().any() and not c.isna().any()
    rif = riferimento_g1(b, q)
    m = 0.8 * b + 0.2 * c
    sb, sm, sr = sharpe(b), sharpe(m), sharpe(rif)
    rng = np.random.default_rng(SEME)
    gains = np.array([sharpe(0.8 * b.to_numpy() + 0.2 * rng.permutation(c.to_numpy())) - sb for _ in range(GIRI)])
    p95 = float(np.percentile(gains, 95))
    mis = lambda s: {"sharpe": sharpe(s), "discesa": disc(s), "composto": comp(s), "anni_negativi": anni_neg(s),
                     "per_anno": ast.per_anno_composto(s)}
    r = {"base": mis(b), "base_piu_btc": mis(rif), "miscela": mis(m), "miscela_70_30": mis(0.7 * b + 0.3 * c), "guadagno_sharpe": sm - sb,
         "p95_caso": p95, "percentile_del_guadagno": float((gains < sm - sb).mean() * 100),
         "a_sharpe_piu_0_10": bool(sm - sb >= 0.10), "b_discesa": bool(disc(m) >= disc(b)), "c_anni_negativi": bool(anni_neg(m) <= anni_neg(b)),
         "d_meglio_base_piu_btc": bool(sm > sr and disc(m) >= disc(rif)), "e_contro_il_caso": bool(sm - sb > p95)}
    r["passa"] = bool(all(r[x] for x in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")))
    return r


def parita(d: Dati) -> dict:
    """Sugli eseguiti comuni con I-016 (12 monete, 2021-2022): lordo orario a chiusura di t+4 contro lordo al minuto. Non è una variante."""
    uni = np.zeros_like(d.uni)
    uni[A0:sc.giorno(2023, 1, 1) * 24 - H0] = True
    uni &= np.array([s in DODICI for s in d.nomi])
    out = {}
    for f, k in (("a", 6), ("b", 4)):
        mie = {(d.nomi[j], int(IDX[t])): float(d.CF[t + 4, j] / L - 1) for t, j, L in eseguiti(d, k, 4, uni=uni)}
        y = pd.read_csv(QUI.parent / "programma5" / "idee" / "I-016" / f"trade_C_I-016{f}.csv.gz", usecols=["simbolo", "minuto", "lordo"])
        y = y[(y.minuto // 60 >= PRIMO * 24) & (y.minuto // 60 < sc.giorno(2023, 1, 1) * 24)]
        x = pd.DataFrame([{"anno": pd.Timestamp(int(m) * 60, unit="s").year, "orario": mie[(s, int(m) // 60)], "minuto": v}
                          for s, m, v in zip(y.simbolo, y.minuto, y.lordo) if (s, int(m) // 60) in mie])
        x["differenza"] = x["orario"] - x["minuto"]
        q = lambda z: {"comuni": int(len(z)), "lordo_orario_medio": float(z.orario.mean()), "lordo_minuto_medio": float(z.minuto.mean()),
                       "lordo_orario_mediano": float(z.orario.median()), "lordo_minuto_mediano": float(z.minuto.median()),
                       "differenza_media": float(z.differenza.mean()), "differenza_mediana": float(z.differenza.median()),
                       "differenza_quantili_5_25_75_95": [float(z.differenza.quantile(p)) for p in (0.05, 0.25, 0.75, 0.95)],
                       "correlazione": float(np.corrcoef(z.orario, z.minuto)[0, 1])}
        out[f"I-016{f}"] = {"k": k, "ricostruiti": len(mie), "di_I016": int(len(y)), "tutti": q(x)} | {str(a): q(x[x.anno == a]) for a in (2021, 2022)}
    return out


def main() -> int:
    t_inizio = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    basi_giorni = pd.read_csv(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz").set_index("giorno")["rendimento"]
    vault.controlla_serie(basi_giorni)
    basi = {"F5": d295.base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": d295.base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    jb = d.sim.index("BTCUSDT")
    btc = pd.Series([d.pan["open"][x + 7 - d.t0, jb] / d.pan["open"][x - d.t0, jb] - 1 for x in LUNEDI], index=LUNEDI)
    ris, serie = {}, {}
    for v, (k, H) in VARIANTI.items():
        lista = eseguiti(d, k, H)
        ops = [operazione(d, t, j, L, H) for t, j, L in lista]
        r, c, df = descrivi(d, ops, H)
        w = c["w"]
        serie[f"305 {v}"] = w
        vault.controlla_serie(c["giorni"])
        vault.controlla_serie(w, "settimane")
        pd.DataFrame({"giorno": c["giorni"].index, "netto": c["giorni"].to_numpy()}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        w.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        out = df[["moneta", "L", "lordo", "spese", "funding", "netto", "nella_stessa_ora"]].copy()
        out.insert(0, "ora", pd.to_datetime(df["ora"] * 3600, unit="s").astype(str))
        out.to_csv(RIS / f"elenco_eseguiti_{v}.csv.gz", index=False, float_format="%.10g")
        r["ore_a_caso"] = a_caso(d, df, H)
        fc = [operazione(d, t, j, L, H) for t, j, L in eseguiti(d, k, H, CODA)]
        cc = conto(fc, H)
        dfc = tabella(d, fc)
        r["coda_del_libro"] = misure_op(dfc) | {"composto": cc["finale"], "sharpe_52": sharpe(cc["w"]), "discesa_oraria": cc["discesa_oraria"],
                               "per_anno_media_netta": {a: float(dfc[dfc.anno == a].netto.mean()) for a in ANNI},
                               "passa": bool(dfc.netto.mean() > 0)}
        largo = [operazione(d, t, j, L, H, largo=True) for t, j, L in lista]
        cl = conto(largo, H)
        ml = float(np.mean([o["netto"] for o in largo]))
        r["scarto_largo"] = {"media_netta": ml, "composto": cl["finale"], "sharpe_52": sharpe(cl["w"]), "discesa_oraria": cl["discesa_oraria"],
                             "per_anno_composto": ast.per_anno_composto(cl["w"]), "passa": bool(ml > 0)}
        merc = [operazione(d, t, j, L, H, mercato=True) for t, j, L in lista]
        cm_ = conto(merc, H)
        dfm = tabella(d, merc)
        r["a_mercato_alla_chiusura"] = misure_op(dfm) | {"composto": cm_["finale"], "sharpe_52": sharpe(cm_["w"]),
                                        "discesa_oraria": cm_["discesa_oraria"], "per_anno_composto": ast.per_anno_composto(cm_["w"]),
                                        "ore_con_piu_di_20": misure_op(dfm[dfm.nella_stessa_ora > 20]),
                                        "altre_ore": misure_op(dfm[dfm.nella_stessa_ora <= 20])}
        r["compagne"] = {nb: compagna(w, b, q) for nb, b in basi.items()}
        tot_g = basi_giorni.reindex(c["giorni"].index) + c["giorni"]
        assert not tot_g.isna().any()
        tot_w = (1 + tot_g).groupby(ast._lunedi(tot_g.index)).prod() - 1
        r["F5_intera_piu_variante"] = {"composto": comp(tot_g), "discesa_giornaliera": disc(tot_g), "sharpe_52": sharpe(tot_w),
                                       "per_anno": ast.per_anno_composto(tot_w), "F5_composto": comp(basi_giorni.reindex(c["giorni"].index)),
                                       "F5_discesa_giornaliera": disc(basi_giorni.reindex(c["giorni"].index)), "F5_sharpe_52": sharpe(basi["F5"])}
        su, giu = btc > 0.05, btc < -0.05
        r["settimane_btc"] = {n: {"settimane": int(s.sum()), "variante": float(w[s].mean()), "variante_con_eseguiti": int((w[s] != 0).sum()),
                                  "F5": float(basi["F5"][s].mean()), "miscela": float((0.8 * basi["F5"] + 0.2 * w)[s].mean()),
                                  "Bitcoin": float(btc[s].mean())} for n, s in (("sopra_+5%", su), ("sotto_-5%", giu))}
        r["correlazioni"] = {n: float(np.corrcoef(w, x)[0, 1]) for n, x in
                             (("F5", basi["F5"]), ("F5T", basi["F5T"]), ("Bitcoin", btc), ("F5_piu_btc", riferimento_g1(basi["F5"], q)))}
        ris[v] = r
        print(f"[{v}] {time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    par = parita(d)
    ex = ast.esame(serie, list(serie))
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    puro = lambda o: json.loads(json.dumps(o, default=dj))
    for v in VARIANTI:
        x = ris[v]
        cand = ex["candidate"][f"305 {v}"]
        e = cand["in_vigore"]
        x["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "settimane_usate", "per_anno", "ogni_anno_positivo")}
        x["esame"] |= {"famiglia": cand["gruppo"], "misure": cand["misure"], "non_ufficiali": cand["non_ufficiali"]}
        controlli = x["ore_a_caso"]["passa"] and x["coda_del_libro"]["passa"] and x["scarto_largo"]["passa"]
        sola, comp_si = e["esito"] == "PROMETTENTE", x["compagne"]["F5"]["passa"]
        x["esito"] = "PROMETTENTE" if controlli and (sola or comp_si) else "non passa"
        x["punti"] = {"controlli": controlli, "da_sola": sola, "compagna_F5": comp_si}
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "varianti": ris, "parita_I016": par}), indent=1))
    for v, (k, H) in VARIANTI.items():
        x = ris[v]
        parametri = {"variante": v, "scarti": k, "ore": H, "margine": MARGINE, "quota_ordine": QUOTA, "periodo": "2021-01-04..2024-12-29"}
        prove.registra(ID, v, parametri, SCALA, x["eseguiti"],
                       puro({y: x[y] for y in ("media_netta", "mediana_netta", "composto", "sharpe_52", "discesa_oraria", "discesa_pessimistica", "punti")} |
                            {"probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"], "caso_percentile": x["ore_a_caso"]["percentile_del_vero"],
                             "coda_media_netta": x["coda_del_libro"]["media_netta"], "scarto_largo_media_netta": x["scarto_largo"]["media_netta"]}),
                       x["esito"], note="commit = regole chiuse; codice non ancora committato", seme=SEME, commit=cm)
        s = x["a_mercato_alla_chiusura"]
        prove.registra(ID, f"descrittiva_mercato_{v}", parametri | {"entrata": "mercato alla chiusura di t"}, SCALA, s["eseguiti"],
                       puro({y: s[y] for y in ("media_netta", "composto", "sharpe_52", "discesa_oraria")}), "descrittiva, senza verdetto",
                       note="non è una variante: da non adottare", seme=SEME, commit=cm)
    for n, p in par.items():
        prove.registra(ID, f"descrittiva_parita_{n}", {"monete": 12, "scarti": p["k"], "ore": 4, "periodo": "2021-2022"}, SCALA, p["tutti"]["comuni"],
                       puro({y: p["tutti"][y] for y in ("lordo_orario_medio", "lordo_minuto_medio", "differenza_media")}),
                       "descrittiva, senza verdetto", note="parità con I-016, non è una variante", seme=SEME, commit=cm)
    for v in VARIANTI:
        x = ris[v]
        f = x["compagne"]["F5"]
        print(f"{v}: n {x['eseguiti']} netta {100 * x['media_netta']:+.2f}% med {100 * x['mediana_netta']:+.2f}% comp {100 * x['composto']:+.1f}% "
              f"disc {100 * x['discesa_oraria']:.1f}/{100 * x['discesa_pessimistica']:.1f}% caso {x['ore_a_caso']['percentile_del_vero']:.1f} "
              f"coda {100 * x['coda_del_libro']['media_netta']:+.2f}% largo {100 * x['scarto_largo']['media_netta']:+.2f}% p {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f}")
        print(f"   compagna F5: sharpe {f['base']['sharpe']:.3f}/{f['base_piu_btc']['sharpe']:.3f}/{f['miscela']['sharpe']:.3f} "
              + " ".join(f"{y[0]}={int(f[y])}" for y in f if y[1] == "_") + f" -> {x['esito']}")
    print(f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
