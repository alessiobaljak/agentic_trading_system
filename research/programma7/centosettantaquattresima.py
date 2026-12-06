"""Prova 174 (CENTOSETTANTAQUATTRESIMA.md, regole dffc0757): F5 con la leva piu' alta (m = 1,5 e 2), con lo stop del conto vero.
E' la prova 158 (novantaseiesima.py) rifatta su F5: settimana intera (168 ore) invece del giorno, pesi fermi dal lunedi' al lunedi' dopo.

Uso (dalla radice del repo):  python3 -m research.programma7.centosettantaquattresima
Scrive in research/programma7/risultati_centosettantaquattresima/ e in research/trials/centosettantaquattresima.csv.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centosettantaquattresima"
PARITA_DIR = QUI.parent / "programma6" / "risultati_controllo_parita"
SEME = 174
ID = "centosettantaquattresima"
M = {"F5": 1.0, "A": 1.5, "B": 2.0}
MARGINE, MARGINE_ALTO = 0.01, 0.025
SOGLIA_STOP = 0.65
N_STOP = 2
H = 168
lun_ok = lambda x: x + ((-(x + 3)) % 7)           # primo lunedi' >= x (i giorni sono contati dall'epoca; il 1 gennaio 1970 e' giovedi')


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def contesto() -> dict:
    """Il pannello e le scelte di F5 (stesse di controllo_parita.py e f5_peso_massimo.py), una volta sola."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma6 import esecuzione as es
    pan = sc.pannello()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = es.ore_di(s)
        return cache[s]

    return {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
            "lunedi": ps["lunedi"], "ore": ore}


def conta(ctx: dict, m: float, fino: int | None = None) -> pd.DataFrame:
    """Conto di m x W5 (righe fino a `fino`, escluso): a mercato (te.conto) e a limite (cs.spese_a_limite). Indice = lunedi'."""
    from research.programma6 import cinquantaseiesima as cs, terza as te
    sl = slice(None, fino)
    W, R, F, lun = ctx["W5"][sl] * m, ctx["R"][sl], ctx["F"][sl], ctx["lunedi"][sl]
    d = te.conto(W, R, F, ctx["costo"])
    d.index = lun
    d["spese_mercato"] = d["spese"]
    d["netto_mercato"] = d["netto"]
    sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, lun, ctx["simboli"], ctx["costo"], ore_di=ctx["ore"])
    d["spese"] = sp
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d.attrs["ordini"] = [int(n_tot), int(n_lim), int(n_senza)]
    return d


def rapporti_orari(ctx: dict, righe: np.ndarray, lunedi_giorni: np.ndarray, anno: np.ndarray) -> tuple:
    """Per ogni settimana (riga di W5): (nz, C, Lo, Hi) di forma (168, k), rapporti all'apertura dell'ora 0 del lunedi'."""
    W5, R0, simboli = ctx["W5"], np.nan_to_num(ctx["R"]), ctx["simboli"]
    g0 = int(lunedi_giorni[0])
    nore = (int(lunedi_giorni[-1]) + 7 - g0) * 24
    oraidx = np.arange(g0 * 24, g0 * 24 + nore, dtype=np.int64)
    usate = np.flatnonzero((W5[righe] != 0).any(axis=0))
    OHLC = {}
    for j in usate:
        b = ctx["ore"](simboli[j])
        OHLC[j] = None if b.empty else b[["open", "high", "low", "close"]].reindex(oraidx).to_numpy(float)
    G = []
    st = {"coppie": 0, "totale": 0, "peso_senza": 0.0, "peso_tot": 0.0, "ore_mancanti_dentro": 0, "per_anno": {}}
    scarto = []
    for q_, k in enumerate(righe):
        nz = np.flatnonzero(W5[k])
        C = np.ones((H, len(nz)))
        Lo = np.ones((H, len(nz)))
        Hi = np.ones((H, len(nz)))
        a0 = (int(lunedi_giorni[q_]) - g0) * 24
        pa = st["per_anno"].setdefault(int(anno[q_]), [0, 0, 0.0, 0.0])
        for q, j in enumerate(nz):
            st["totale"] += 1
            st["peso_tot"] += abs(W5[k, j])
            pa[1] += 1
            pa[3] += abs(W5[k, j])
            a = OHLC.get(j)
            blocco = None if a is None else a[a0:a0 + H]
            o0 = np.nan if blocco is None else blocco[0, 0]
            if blocco is None or not np.isfinite(o0) or not np.isfinite(blocco[:, 3]).any():
                C[H - 1, q] = Lo[H - 1, q] = Hi[H - 1, q] = 1 + R0[k, j]
                st["coppie"] += 1
                st["peso_senza"] += abs(W5[k, j])
                pa[0] += 1
                pa[2] += abs(W5[k, j])
                continue
            c = pd.Series(blocco[:, 3]).ffill().fillna(o0).to_numpy()
            st["ore_mancanti_dentro"] += int((~np.isfinite(blocco[:, 3])).sum())
            h = np.where(np.isfinite(blocco[:, 1]), blocco[:, 1], c)
            l = np.where(np.isfinite(blocco[:, 2]), blocco[:, 2], c)
            C[:, q], Hi[:, q], Lo[:, q] = c / o0, h / o0, l / o0
            scarto.append(abs(C[H - 1, q] - (1 + R0[k, j])))
        G.append((nz, C, Lo, Hi))
    st["quota_peso_senza_candele"] = st["peso_senza"] / st["peso_tot"] if st["peso_tot"] else 0.0
    st["per_anno"] = {a: {"monete_settimana": v[0], "su": v[1], "quota_peso": (v[2] / v[3] if v[3] else 0.0)} for a, v in st["per_anno"].items()}
    st["differenza_chiusura_ora167_e_R_media"] = float(np.mean(scarto)) if scarto else 0.0
    st["differenza_chiusura_ora167_e_R_massima"] = float(np.max(scarto)) if scarto else 0.0
    return G, st


def simula(ctx: dict, righe: np.ndarray, lunedi_giorni: np.ndarray, G: list, d: pd.DataFrame, m: float, stop: bool = True,
           attesa: str = "lunedi", apertura=None) -> dict:
    """Il conto del conto vero, settimana per settimana, con il conto per ora dentro la settimana (CENTOSETTANTAQUATTRESIMA.md)."""
    from research.programma6 import seconda as sc
    W5, simboli, costo = ctx["W5"], ctx["simboli"], ctx["costo"]
    n = len(righe)
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    cap, massimo, cap_fase, fuori_fino = 1.0, 1.0, 1.0, -1
    capS, rit, spD, fuD = np.zeros(n + 1), np.zeros(n), np.zeros(n), np.zeros(n)
    X, Y = np.full((n, H + 1), np.nan), np.full((n, H + 1), np.nan)
    eventi, liq1, liq25, fuori = [], [], [], []
    gar = {"max": 0.0, "max_lunedi": None, "ore_sopra_100": 0, "prima_sopra_100": None, "esposizione_max": 0.0, "peso_moneta_max": 0.0,
           "settimane_peso_moneta_oltre_60": 0, "peso_moneta_max_lunedi": 0.0, "lunedi_oltre_60": 0}
    nuova = False
    for k in range(n):
        capS[k] = cap
        if k < fuori_fino:
            fuori.append(k)
            X[k, :] = cap
            Y[k, :] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, nuova = cap, cap, True
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        sp = apertura(k) if (nuova and k > 0) else sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        Pw = peg @ np.abs(w)
        l1 = np.flatnonzero(Vw <= MARGINE * Pw)
        l2 = np.flatnonzero(Vw <= MARGINE_ALTO * Pw)
        h_stop, run_max = None, massimo
        if stop:
            for h in range(H):
                v = cap * Vc[h]
                run_max = max(run_max, v)
                if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                    h_stop = h
                    break
        last = H - 1 if h_stop is None else h_stop
        data_l = sc.data(int(lunedi_giorni[k]))
        if len(l1) and l1[0] <= last:
            liq1.append((data_l, int(l1[0]), float(Vw[l1[0]]), float(Pw[l1[0]])))
        if len(l2) and l2[0] <= last:
            liq25.append((data_l, int(l2[0])))
        X[k, 0], Y[k, 0] = cap, cap
        X[k, 1:last + 2] = cap * Vc[:last + 1]
        Y[k, 1:last + 2] = cap * Vw[:last + 1]
        # garanzia usata (descrittiva), solo fino all'ultima ora tenuta
        aw = np.abs(w)
        val = C[:last + 1] * aw
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / 5 / Vc[:last + 1], np.inf)
            esp = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / Vc[:last + 1], np.inf)
            pm = np.where(Vc[:last + 1, None] > 0, val / Vc[:last + 1, None], np.inf).max(axis=1) if val.shape[1] else np.zeros(last + 1)
        gar["max"] = max(gar["max"], float(g.max()))
        gar["esposizione_max"] = max(gar["esposizione_max"], float(esp.max()))
        gar["peso_moneta_max"] = max(gar["peso_moneta_max"], float(pm.max()))
        gar["settimane_peso_moneta_oltre_60"] += int((pm > 0.60).any())
        pl = float(aw.max()) if len(aw) else 0.0
        gar["peso_moneta_max_lunedi"] = max(gar["peso_moneta_max_lunedi"], pl)
        gar["lunedi_oltre_60"] += int(pl > 0.60 + 1e-9)
        gar["max_lunedi"] = float(aw.sum() / 5)
        so = np.flatnonzero(g > 1.0)
        gar["ore_sopra_100"] += len(so)
        if len(so) and gar["prima_sopra_100"] is None:
            gar["prima_sopra_100"] = f"{data_l} ora {int(so[0])}"
        if h_stop is None:
            r = lordo[k] - sp - fund[k]
            spD[k], fuD[k] = sp, fund[k]
            rit[k] = r
            cap *= 1 + r
            massimo = max(run_max, cap)
        else:
            chius = float((aw * C[h_stop] * costo[nz]).sum())
            f = fund[k] * (h_stop + 1) / H
            r = (Vc[h_stop] - 1) - f - chius
            spD[k], fuD[k] = sp + chius, f
            rit[k] = r
            livello = max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase)
            valore_stop = cap * Vc[h_stop]
            cap *= 1 + r
            X[k, h_stop + 2:] = cap
            Y[k, h_stop + 2:] = cap
            D = int(lunedi_giorni[k]) + h_stop // 24
            if attesa == "lunedi":
                tgt = lun_ok(D + 3)
            elif attesa == "1":
                tgt = int(lunedi_giorni[k]) + 7
            elif attesa == "28":
                tgt = lun_ok(D + 28)
            else:
                tgt = 10 ** 9
            fuori_fino = int(np.searchsorted(lunedi_giorni, tgt, side="left"))
            eventi.append({"data": data_l, "ora": h_stop, "valore_conto_allo_stop_su_capitale_lunedi": float(Vc[h_stop]),
                           "livello": float(livello), "sotto_il_livello_di": float(livello - valore_stop),
                           "pavimento_superato": bool(valore_stop < SOGLIA_STOP * cap_fase),
                           "riparte": sc.data(int(lunedi_giorni[fuori_fino])) if fuori_fino < n else "dopo la fine",
                           "settimane_fuori": int(min(fuori_fino, n) - k - 1), "conto_dopo": float(cap)})
    capS[n] = cap
    return {"capitale": capS, "rit": rit, "spese": spD, "funding": fuD, "eventi": eventi, "liq1": liq1, "liq25": liq25,
            "fuori": np.array(fuori, dtype=int), "X": X, "Y": Y, "garanzia": gar}


def _dd(S: np.ndarray) -> tuple:
    picco = np.maximum.accumulate(S)
    dd = S / picco - 1
    i = int(np.argmin(dd))
    return float(dd[i]), i


def metriche(s: dict, lunedi_giorni: np.ndarray, anno: np.ndarray, d_senza_stop_netto: np.ndarray) -> dict:
    from research.programma6 import seconda as sc, terza as te
    cp, rit, X, Y = s["capitale"], s["rit"], s["X"], s["Y"]
    n = len(rit)
    ws = pd.Series(rit, index=lunedi_giorni)
    z = te.numeri_settimana(ws)
    z["t"] = z["sharpe"] * math.sqrt(z["settimane"] / 52)
    anni = n * 7 / 365.25
    per_anno = {int(a): float(np.prod(1 + rit[anno == a]) - 1) for a in sorted(set(anno))}
    dd_sett = float((cp / np.maximum.accumulate(cp) - 1).min())
    # ora per ora: serie piatta con l'inizio di ogni settimana, tempo = ora dall'epoca
    tempo = (lunedi_giorni[:, None] * 24 + np.arange(H + 1)[None, :]).ravel()
    Xf, Yf = X.ravel(), Y.ravel()
    dd_ch, i_ch = _dd(Xf)
    dd_pe, i_pe = _dd(Yf)
    # giorni: chiusura delle 23 (posizione 24, 48, ...) con l'inizio della settimana davanti
    pos = list(range(0, H + 1, 24))
    Xg = X[:, pos].ravel()
    dd_g, _ = _dd(Xg)
    gg = X[:, pos[1:]] / X[:, pos[:-1]] - 1
    ig = np.unravel_index(int(np.argmin(gg)), gg.shape)
    # una sola ora
    ore_ch = X[:, 1:] / X[:, :-1] - 1
    ore_pe = Y[:, 1:] / X[:, :-1] - 1
    ic = np.unravel_index(int(np.argmin(ore_ch)), ore_ch.shape)
    ip = np.unravel_index(int(np.argmin(ore_pe)), ore_pe.shape)
    ora = lambda t: pd.to_datetime(int(t) * 3600, unit="s").strftime("%Y-%m-%d %H:00 UTC")
    sett_p = int(np.argmin(rit))
    eq = cp[1:]
    fu = s["fuori"]
    out = {"rendimento_composto": float(cp[-1] - 1), "annuo_composto": float(cp[-1] ** (1 / anni) - 1), "per_anno_composto": per_anno,
           "settimanale_da_equity": z, "discesa_fine_settimana": dd_sett,
           "discesa_fine_giorno": dd_g, "discesa_dentro_chiusure_orarie": dd_ch, "discesa_dentro_caso_peggiore": dd_pe,
           "ora_punto_piu_basso_chiusure": ora(tempo[i_ch]), "ora_punto_piu_basso_caso_peggiore": ora(tempo[i_pe]),
           "perdita_una_ora_chiusure": float(ore_ch[ic]), "perdita_una_ora_chiusure_quando": ora(lunedi_giorni[ic[0]] * 24 + ic[1]),
           "perdita_una_ora_caso_peggiore": float(ore_pe[ip]), "perdita_una_ora_caso_peggiore_quando": ora(lunedi_giorni[ip[0]] * 24 + ip[1]),
           "giorno_peggiore": float(gg[ig]), "giorno_peggiore_data": sc.data(int(lunedi_giorni[ig[0]] + ig[1])),
           "settimana_peggiore": float(rit[sett_p]), "settimana_peggiore_data": sc.data(int(lunedi_giorni[sett_p])),
           "spese_annue_punti": float(s["spese"].mean() * 52), "funding_annuo_punti": float(s["funding"].mean() * 52),
           "stop_scatti": len(s["eventi"]), "stop_eventi": s["eventi"], "settimane_fuori": int(len(fu)),
           "rendimento_perso_settimane_fuori_senza_stop": float(d_senza_stop_netto[fu].sum()) if len(fu) else 0.0,
           "liquidazioni_1pc": len(s["liq1"]), "liquidazioni_2_5pc": len(s["liq25"]), "liquidazioni_1pc_elenco": s["liq1"][:20],
           "garanzia": s["garanzia"], "equity_finale": float(cp[-1]), "settimane_con_perdita_oltre_10pc": float((rit < -0.10).mean())}
    return out, ws


def main() -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import cinquantaseiesima as cs
    from research.programma7 import prima as pr
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda s: print(s, flush=True)
    ctx = contesto()
    ps, W5, R, simboli, costo = ctx["ps"], ctx["W5"], ctx["R"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all < pr.FINE))
    nrow = int(righe[-1]) + 1
    assert len(righe) == 300 and righe[0] + 299 == righe[-1], (len(righe))
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    R0 = np.nan_to_num(R)
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))}")

    # ---------- conti senza stop ----------
    full = {k: conta(ctx, m) for k, m in M.items()}
    tronc = {k: conta(ctx, m, nrow) for k, m in M.items()}
    sen = {}
    for k in M:                               # indice = lunedi', 300 righe
        sen[k] = tronc[k].iloc[righe[0]:nrow].copy()
        sen[k].attrs["ordini"] = tronc[k].attrs["ordini"]
    log(f"[conti] {time.time() - t0:.0f}s")

    # ---------- controllo di parita' ----------
    ult = sc.giorno(2026, 9, 21)
    par = {"settimane_periodo": len(righe), "periodo": [sc.data(int(lg[0])), sc.data(int(lg[-1]))], "commit": cm}
    f1 = sen["F5"]
    for nome_f, chiave in (("settimane_F5", "mercato"), ("settimane_F9", "limite")):
        rif = pd.read_csv(PARITA_DIR / f"{nome_f}.csv.gz", index_col=0)
        c = rif.index[(rif.index >= se.INIZIO) & (rif.index <= ult)].intersection(f1.index)
        cols = ("lordo", "funding", "giro", "monete") + (("spese", "netto") if chiave == "mercato" else ())
        mine = f1 if chiave == "limite" else f1.assign(spese=f1["spese_mercato"], netto=f1["netto_mercato"])
        blocco = {"lunedi_confrontati": int(len(c)), "differenza_massima": {}, "settimane_diverse": {}, "prime_diverse": {}}
        for col in cols + (("spese", "netto") if chiave == "limite" else ()):
            dif = (rif.loc[c, col] - mine.loc[c, col]).abs()
            blocco["differenza_massima"][col] = float(dif.max())
            bad = dif[dif > 1e-12]
            blocco["settimane_diverse"][col] = int(len(bad))
            blocco["prime_diverse"][col] = [(sc.data(int(i)), float(v)) for i, v in bad.head(3).items()]
        blocco["primo_controllo_regge"] = bool(all(blocco["differenza_massima"][col] < 1e-12 for col in ("lordo", "funding", "giro", "monete")))
        if chiave == "limite":
            dsp = (rif.loc[c, "spese"] - mine.loc[c, "spese"])
            blocco["spese_limite_differenza_per_anno"] = {int(a): float(dsp[pd.to_datetime(c * 86400, unit="s").year == a].sum()) for a in sorted(set(anno))}
            blocco["spese_limite_somma_oggi_e_riferimento"] = [float(mine.loc[c, "spese"].sum()), float(rif.loc[c, "spese"].sum())]
        par[chiave] = blocco
    par["ordini_per_m_[variazioni,limite,senza_candele]"] = {k: sen[k].attrs["ordini"] for k in M}
    par["coerenza"] = {k: {"lordo_meno_m_lordo1": float((sen[k]["lordo"] - M[k] * f1["lordo"]).abs().max()),
                           "funding_meno_m_funding1": float((sen[k]["funding"] - M[k] * f1["funding"]).abs().max()),
                           "spese_limite_rapporto_a_F5": float(sen[k]["spese"].sum() / f1["spese"].sum()),
                           "spese_mercato_rapporto_a_F5": float(sen[k]["spese_mercato"].sum() / f1["spese_mercato"].sum())} for k in ("A", "B")}
    # secondo controllo (paper.json, passato, F5): serve la serie piena fino all'ultima settimana completa
    pj = json.loads((QUI.parent / "programma6" / "paper" / "paper.json").read_text())
    x = full["F5"]["netto_mercato"]
    x = x[x.index >= se.INIZIO]
    v = 100 * (1 + x).cumprod()
    mesi = pd.Series(v.to_numpy(), index=pd.to_datetime(v.index.to_numpy() * 86400, unit="s")).resample("ME").last().dropna()
    mio = [[a.strftime("%Y-%m"), round(float(y), 2)] for a, y in mesi.items()]
    rf = pj["passato"]["F5"]
    dm = max(abs(a[1] - b[1]) for a, b in zip(mio, rf)) if len(mio) == len(rf) else float("inf")
    par["secondo_controllo"] = {"valori": [len(mio), len(rf)], "mesi_uguali": [a[0] for a in mio] == [b[0] for b in rf],
                                "differenza_massima": float(dm), "soglia": 0.011, "regge": bool(dm <= 0.011 and len(mio) == len(rf) == 71)}
    par["valido"] = bool(par["mercato"]["primo_controllo_regge"] or par["secondo_controllo"]["regge"])
    par["esito"] = ("primo controllo regge" if par["mercato"]["primo_controllo_regge"] else
                    ("primo controllo NON regge (tabelle di ottobre anteriori alle correzioni del 27 novembre), secondo controllo regge: valido"
                     if par["secondo_controllo"]["regge"] else "NESSUN controllo regge: fermarsi"))
    # esame accanto
    btc = pd.Series(R[:, simboli.index("BTCUSDT")], index=lun_all)
    def ses(df):
        df = df[df.index < pr.FINE]
        e = te.esame(df, btc, inizio=se.INIZIO)
        return {"sharpe": e["intero"]["sharpe"], "annuo": e["intero"]["annuo"], "discesa_max": e["intero"]["discesa_max"], "spese_annue": e["spese_annue"]}
    f9 = tronc["F5"].copy()
    f9["netto_doppio"] = f9["lordo"] - 2 * f9["spese"] - f9["funding"]
    fm = tronc["F5"].copy()
    fm["spese"], fm["netto"] = fm["spese_mercato"], fm["netto_mercato"]
    rf5 = pd.read_csv(PARITA_DIR / "settimane_F5.csv.gz", index_col=0)
    rf9 = pd.read_csv(PARITA_DIR / "settimane_F9.csv.gz", index_col=0)
    par["esame_accanto"] = {"F5_mercato_oggi": ses(fm), "F5_limite_oggi": ses(f9), "F5_mercato_tabella": ses(rf5), "F5_limite_tabella": ses(rf9)}
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=conv))
    log("[parita] " + par["esito"] + f" | secondo: differenza {dm:.4f}")
    prove.registra(ID, "parita", {"m": 1, "controllo": "lordo, funding, giro, monete entro 1e-12 fino al 21 settembre 2026; secondo controllo paper.json passato 71 valori entro 0,011"},
                   "settimanale", len(righe), {k: par[k] for k in ("mercato", "limite", "secondo_controllo", "valido")}, par["esito"],
                   note="controllo, non variante", seme=SEME, commit=cm)
    if not par["valido"]:
        log("PARITA NON REGGE: mi fermo")
        return 1

    # ---------- candele a 1 ora ----------
    G, stc = rapporti_orari(ctx, righe, lg, anno)
    log(f"[ore] {time.time() - t0:.0f}s monete-settimana senza candele {stc['coppie']}/{stc['totale']} (quota peso {stc['quota_peso_senza_candele']:.3f})")
    # liquidazione per singola moneta (non dipende da m)
    liq_m = []
    for q_, k in enumerate(righe):
        nz, C, Lo, Hi = G[q_]
        for q, j in enumerate(nz):
            if W5[k, j] < 0 and Hi[:, q].max() >= 1.2 / 1.01:
                liq_m.append((sc.data(int(lg[q_])), simboli[j], "venduta", float(W5[k, j]), float(Hi[:, q].max())))
            if W5[k, j] > 0 and Lo[:, q].min() <= 0.8 / 0.99:
                liq_m.append((sc.data(int(lg[q_])), simboli[j], "comprata", float(W5[k, j]), float(Lo[:, q].min())))
    ap_cache = {}

    def spese_apertura_di(m):
        def f(k):
            if (m, k) not in ap_cache:
                W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * m])
                s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
                ap_cache[(m, k)] = float(s[1])
            return ap_cache[(m, k)]
        return f

    ris, sett, ris_ns = {}, {}, {}
    for nome, m in M.items():
        tv = time.time()
        d = sen[nome]
        ap = spese_apertura_di(m)
        s = simula(ctx, righe, lg, G, d, m, True, "lunedi", ap)
        ris[nome], sett[nome] = metriche(s, lg, anno, d["netto"].to_numpy())
        s0 = simula(ctx, righe, lg, G, d, m, False, "lunedi", ap)
        ris_ns[nome], ws0 = metriche(s0, lg, anno, d["netto"].to_numpy())
        ris[nome]["senza_stop"] = ris_ns[nome]
        ris[nome]["sensibilita"] = {}
        for att in ("1", "28", "mai"):
            sa = simula(ctx, righe, lg, G, d, m, True, att, ap)
            mm, _ = metriche(sa, lg, anno, d["netto"].to_numpy())
            ris[nome]["sensibilita"][att] = {k_: mm[k_] for k_ in ("rendimento_composto", "per_anno_composto", "discesa_fine_settimana", "stop_scatti", "settimane_fuori")}
        ris[nome]["ordini"] = d.attrs["ordini"]
        ris[nome]["a_mercato_senza_stop_composto"] = float(np.prod(1 + d["netto_mercato"].to_numpy()) - 1)
        ris[nome]["a_limite_senza_stop_composto"] = float(np.prod(1 + d["netto"].to_numpy()) - 1)
        ris[nome]["peso_massimo_moneta_lunedi"] = float(np.abs(W5[righe]).max() * m)
        ris[nome]["lunedi_peso_moneta_oltre_60"] = int((np.abs(W5[righe]) * m > 0.60 + 1e-9).any(axis=1).sum())
        pd.DataFrame({"lunedi": lg, "capitale_inizio_settimana": s["capitale"][:-1], "rendimento": s["rit"], "spese": s["spese"], "funding": s["funding"]}
                     ).to_csv(RIS / f"ore_{nome}_con_stop.csv.gz", index=False)
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        ws0.rename("netto").to_csv(RIS / f"settimane_{nome}_senza_stop.csv.gz")
        log(f"[{nome}] {time.time() - tv:.0f}s stop {ris[nome]['stop_scatti']} liq {ris[nome]['liquidazioni_1pc']}/{ris_ns[nome]['liquidazioni_1pc']}")

    # ---------- esame ----------
    def mis(nome):
        r = ris[nome]
        return {**te.numeri_settimana(sett[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    ex = ast.esame({"174 A": sett["A"], "174 B": sett["B"]}, {"174 A": mis("A"), "174 B": mis("B")})
    ex5 = ast.esame({"174 F5": sett["F5"]}, {"174 F5": mis("F5")})
    esami = {}
    for nome, ee, chiave in (("A", ex, "174 A"), ("B", ex, "174 B"), ("F5", ex5, "174 F5")):
        esami[nome] = ee["candidate"][chiave]
    (RIS / "esame.json").write_text(json.dumps({"A_B": {k: v for k, v in ex.items() if k != "gruppi"}, "F5": {k: v for k, v in ex5.items() if k != "gruppi"}},
                                              indent=1, default=conv))
    log(f"[esame] {time.time() - t0:.0f}s")

    # ---------- controlli descrittivi ----------
    desc = {}
    wF5 = sett["F5"].to_numpy()
    for nome, m in M.items():
        d = sen[nome]
        netto = d["netto"].to_numpy()
        pegg = np.argsort(netto)[:10]
        el = []
        for q_ in pegg:
            k = righe[q_]
            contr = W5[k] * m * R0[k]
            j = int(np.argmin(contr))
            el.append({"lunedi": sc.data(int(lg[q_])), "netto": float(netto[q_]), "moneta": simboli[j], "contributo": float(contr[j])})
        short30 = [(q_, float(-(np.minimum(W5[k], 0)).sum() * m)) for q_, k in enumerate(righe) if ((W5[k] < 0) & (R0[k] > 0.30)).any()]
        desc[nome] = {"settimana_peggiore_senza_stop": float(netto.min()), "10_peggiori": el, "quota_settimane_perdita_oltre_10pc": float((netto < -0.10).mean()),
                      "settimane_con_venduta_oltre_+30pc": len(short30),
                      "peso_lato_venduto_in_quelle_settimane_medio": float(np.mean([x[1] for x in short30])) if short30 else 0.0,
                      "correlazione_settimanale_con_F5_con_stop": float(np.corrcoef(sett[nome].to_numpy(), wF5)[0, 1]),
                      "correlazione_settimanale_con_F5_senza_stop": float(np.corrcoef(netto, sen["F5"]["netto"].to_numpy())[0, 1]),
                      "mercato_contro_limite_differenza_composto": ris[nome]["a_mercato_senza_stop_composto"] - ris[nome]["a_limite_senza_stop_composto"]}
    desc["liquidazione_per_moneta"] = {"monete_settimana": len(liq_m), "monete": sorted({x[1] for x in liq_m}), "elenco": liq_m[:40],
                                       "peso_medio": float(np.mean([abs(x[3]) for x in liq_m])) if liq_m else 0.0,
                                       "formula": "venduta se massimo della settimana/apertura lunedi' >= 1,2/1,01; comprata se minimo <= 0,8/0,99"}
    desc["candele_a_1_ora"] = stc

    # ---------- esiti e registro ----------
    esito = {}
    for nome in ("F5", "A", "B"):
        r = ris[nome]
        iv = esami[nome]["in_vigore"]
        e1 = {"esito_in_vigore": iv["esito"], "probabilita": iv["probabilita"], "t_robusto": iv["t"], "ogni_anno_positivo": iv["ogni_anno_positivo"]}
        e2 = {"nessuna_liquidazione_con_stop": r["liquidazioni_1pc"] == 0, "stop_al_massimo_2": r["stop_scatti"] <= N_STOP}
        r["esame_1"], r["criteri_conto_vero"] = e1, e2
        r["rende_piu_di_F5_con_stop"] = r["rendimento_composto"] > ris["F5"]["rendimento_composto"]
        sup = iv["esito"] == "PROMETTENTE"
        esito[nome] = "promettente" if (sup and all(e2.values())) else ("esame superato ma non adatta al conto vero" if sup else "non promettente")
        misure = {k: r[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore",
                                    "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc", "settimane_fuori", "esame_1", "criteri_conto_vero")}
        misure["t"] = r["settimanale_da_equity"]["t"]
        prove.registra(ID, {"F5": "F5_con_stop_riferimento", "A": "A", "B": "B"}[nome],
                       {"m": M[nome], "esposizione_lorda": 2 * M[nome], "stop": 0.35, "pavimento": 0.65, "ripartenza": "primo lunedi' >= stop + 3 giorni",
                        "margine": MARGINE, "spese": "a limite", "periodo": "2021-01-04..2026-10-04"}, "settimanale con candele a 1 ora", len(righe),
                       misure, esito[nome], note="riferimento, non variante" if nome == "F5" else "", seme=SEME, commit=cm)
    out = {"commit": cm, "parita": par, "risultati": ris, "descrittivi": desc, "esito": esito}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=conv))
    for nome in ("F5", "A", "B"):
        r = ris[nome]
        log(f"{nome} {esito[nome]} comp {r['rendimento_composto']:+.2f} annuo {r['annuo_composto']:+.3f} disc {r['discesa_fine_settimana']:.3f}/{r['discesa_dentro_caso_peggiore']:.3f} "
            f"sharpe {r['settimanale_da_equity']['sharpe']:.2f} t {esami[nome]['in_vigore']['t']:.2f} p {esami[nome]['in_vigore']['probabilita']:.2f} "
            f"stop {r['stop_scatti']} liq {r['liquidazioni_1pc']}/{r['senza_stop']['liquidazioni_1pc']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
