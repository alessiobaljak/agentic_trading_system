"""Prova 179 (CENTOSETTANTANOVESIMA.md, regole 951e3f31): G1 e F5 corrette sulle loro perdite.

A = copertura fra i due panieri (rapporto stimato sui 90 giorni prima), B = uscita dentro il periodo della moneta venduta che sale oltre
+15% (G1) o +40% (F5) dall'apertura del periodo, C = tutte e due. Motore: stesse serie e stesso pannello di capitale_finale.py e
centosettantaquattresima.py (importati, non modificati); spese a limite delle variazioni come cinquantaseiesima.spese_a_limite (stesse formule,
ma con la tabella dei costi per moneta e giorno calcolata una volta: verificato uguale all'originale nella parita').

Uso (dalla radice del repo):  python3 -m research.programma7.centosettantanovesima [parita|tutto]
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
RIS = QUI / "risultati_centosettantanovesima"
RIS_CF = QUI / "risultati_capitale_finale"
ID = "centosettantanovesima"
SEME = 179
SOGLIA = {"G1": 0.15, "F5": 0.40}
GIORNI_STORIA, MIN_VALIDI, S_MIN, S_MAX = 90, 60, 0.8, 1.25
NCASI = 200


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# ------------------------------------------------------------------ base di una famiglia (G1 o F5)
def base(fam: str, ctx: dict) -> dict:
    from research.programma6 import seconda as sc, sesta as se, ottava as ot, ventiquattresima as vq
    from research.programma7 import prima as pr
    pan, ps = ctx["pan"], ctx["ps"]
    simboli = ctx["simboli"]
    costo = ctx["costo"]
    lun_all = ps["lunedi"]
    fine = int(lun_all[-1]) + 7
    if fam == "G1":                       # copia fedele di capitale_finale.g1_serie
        dec = np.arange(se.INIZIO, fine, dtype=np.int64)
        idx = dec - pan["t0"]
        Ud = pr.universo_del_giorno(dec, ps["lunedi"], ps["U"])
        sig = ot.sigma_30(pan, idx)
        W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
        R = sc.rendimenti(pan)[idx]
        F = np.nan_to_num(pan["funding"][idx])
        U, H = Ud, 24
        deriva0 = np.zeros(W.shape[1])
    else:                                  # come capitale_finale.calcola per F5
        righe = np.flatnonzero(lun_all >= se.INIZIO)
        dec = lun_all[righe]
        W, R, F, U = ctx["W5"][righe], ctx["R"][righe], ctx["F"][righe], ps["U"][righe]
        idx = dec - pan["t0"]
        H = 168
        # F5: l'originale (f5.conta) parte dalla prima riga del pannello: le posizioni che arrivano dalla settimana prima si portano dietro
        d0 = np.zeros(W.shape[1])
        Rp = np.nan_to_num(ctx["R"])
        for k in range(int(righe[0])):
            x_ = ctx["W5"][k]
            l_ = float((x_ * Rp[k]).sum())
            d0 = x_ * (1 + Rp[k]) / (1 + l_) if 1 + l_ > 0 else np.zeros(W.shape[1])
        deriva0 = d0
    return {"fam": fam, "dec": dec, "idx": idx, "W": W, "R": R, "R0": np.nan_to_num(R), "F": F, "U": U, "H": H, "n": len(dec),
            "deriva0": deriva0, "simboli": simboli, "costo": costo, "Rd": sc.rendimenti(pan), "ore": ctx["ore"], "N": W.shape[1]}


# ------------------------------------------------------------------ tabelle orarie (uscite e costi a limite)
def tabelle(B: dict, log=print) -> None:
    from research.programma6.motore import MAKER
    n, N, H, dec = B["n"], B["N"], B["H"], B["dec"]
    x = SOGLIA[B["fam"]]
    ex_h = np.full((n, N), -1, dtype=np.int64)
    ex_p = np.full((n, N), np.nan)
    cb = np.full((n, N), np.nan)
    cv = np.full((n, N), np.nan)
    OPR = {}
    senza = 0
    ora0 = dec * 24
    hh = (ora0[:, None] + np.arange(H)[None, :])
    usate = np.flatnonzero((B["W"] != 0).any(axis=0))
    for j in usate:
        b = B["ore"](B["simboli"][j])
        if b.empty:
            continue
        arr = b[["open", "high", "low", "close"]].reindex(hh.ravel()).to_numpy(float).reshape(n, H, 4)
        o, h_, l_, c_ = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
        o0 = o[:, 0]
        buono = np.isfinite(o0) & np.isfinite(c_).any(axis=1)
        c = pd.DataFrame(c_).ffill(axis=1).to_numpy()
        c = np.where(np.isfinite(c), c, o0[:, None])
        hi = np.where(np.isfinite(h_), h_, c)
        op = np.where(np.isfinite(o), o, c)
        soglia = (1 + x) * o0
        hit = (hi > soglia[:, None]) & buono[:, None]
        prima = hit.argmax(axis=1)
        ok = hit.any(axis=1)
        rr = op[np.arange(n), prima] / o0
        ex_h[ok, j] = prima[ok]
        ex_p[ok, j] = np.maximum(1 + x, rr[ok])
        with np.errstate(invalid="ignore", divide="ignore"):
            OPR[j] = np.where(buono[:, None], op / o0[:, None], np.nan).astype(np.float32)
        # costi a limite (come cinquantaseiesima.spese_a_limite / costo_limite)
        a0 = b.reindex(ora0).to_numpy(float)
        a1 = b.reindex(ora0 + 1).to_numpy(float)
        fin = np.isfinite(a0).all(axis=1) & np.isfinite(a1).all(axis=1)
        oo, hi0, lo0, p1 = a0[:, 0], a0[:, 1], a0[:, 2], a1[:, 0]
        with np.errstate(invalid="ignore", divide="ignore"):
            cb[:, j] = np.where(fin, np.where(lo0 < oo, MAKER, B["costo"][j] + (p1 / oo - 1)), np.nan)
            cv[:, j] = np.where(fin, np.where(hi0 > oo, MAKER, B["costo"][j] + (1 - p1 / oo)), np.nan)
    B.update({"ex_h": ex_h, "ex_p": ex_p, "cb": cb, "cv": cv, "OPR": OPR})
    log(f"[tabelle {B['fam']}] monete usate {len(usate)}")


# ------------------------------------------------------------------ il conto di una serie di pesi
def conta(B: dict, W: np.ndarray, uscite: bool = False, exh=None, exp=None) -> dict:
    """lordo, spese (variazioni a limite + uscite a mercato), funding, netto per periodo. Con ``uscite`` le uscite della correzione 2
    sulle monete vendute (o quelle date in ``exh``/``exp``)."""
    R0, F, costo = B["R0"], B["F"], B["costo"]
    n, N = W.shape
    if uscite and exh is None:
        exh, exp = np.where(W < 0, B["ex_h"], -1), B["ex_p"]
    E = (exh >= 0) & (W != 0) if exh is not None else np.zeros((n, N), bool)
    Reff, Feff = R0.copy(), F.copy()
    if E.any():
        Reff[E] = exp[E] - 1
        Feff[E] = F[E] * (exh[E] + 1) / B["H"]
    lordo, fund = (W * Reff).sum(1), (W * Feff).sum(1)
    D = np.zeros_like(W)
    deriva = B["deriva0"].copy()
    for k in range(n):
        D[k] = W[k] - deriva
        l = lordo[k]
        deriva = W[k] * (1 + Reff[k]) / (1 + l) if 1 + l > 0 else np.zeros(N)
        if E[k].any():
            deriva[E[k]] = 0.0
    D[np.abs(D) <= 1e-9] = 0.0
    c = np.where(D > 0, B["cb"], B["cv"])
    c = np.where(np.isfinite(c), c, costo[None, :])
    sp_var = (np.abs(D) * c).sum(1)
    sp_usc = (np.abs(W) * np.where(E, exp, 0.0) * costo[None, :] * E).sum(1) if E.any() else np.zeros(n)
    spese = sp_var + sp_usc
    netto = lordo - spese - fund
    return {"lordo": lordo, "spese": spese, "spese_uscite": sp_usc, "funding": fund, "netto": netto, "Reff": Reff, "Feff": Feff, "E": E, "exh": exh, "exp": exp}


# ------------------------------------------------------------------ correzione 1: la copertura
def rapporto_s(B: dict) -> tuple:
    n, N = B["n"], B["N"]
    W, Rd = B["W"], B["Rd"]
    s = np.ones(n)
    quanti_validi = np.zeros(n, int)
    for k in range(n):
        wl = np.where(W[k] > 0, W[k], 0.0)
        ws = np.where(W[k] < 0, -W[k], 0.0)
        if wl.sum() <= 0 or ws.sum() <= 0:
            continue
        i = int(B["idx"][k])
        if i - GIORNI_STORIA < 0:
            continue
        hist = Rd[i - GIORNI_STORIA:i]
        fin = np.isfinite(hist)
        valido = fin[:, wl > 0].any(axis=1) & fin[:, ws > 0].any(axis=1)
        quanti_validi[k] = int(valido.sum())
        if valido.sum() < MIN_VALIDI:
            continue
        h0 = np.nan_to_num(hist[valido])
        rl, rs = h0 @ (wl / wl.sum()), h0 @ (ws / ws.sum())
        v = np.var(rs, ddof=1)
        if not v > 0:
            continue
        h = np.cov(rl, rs, ddof=1)[0, 1] / v
        s[k] = min(max(h, S_MIN), S_MAX)
    return s, quanti_validi


def pesi_coperti(W: np.ndarray, s: np.ndarray) -> np.ndarray:
    q = np.asarray(s)[:, None]
    return W * np.where(W > 0, 2 / (1 + q), 2 * q / (1 + q))


# ------------------------------------------------------------------ serie settimanali
def settimanale(B: dict, netto: np.ndarray) -> pd.Series:
    if B["fam"] == "F5":
        return pd.Series(netto, index=B["dec"])
    cp = np.r_[1.0, np.cumprod(1 + netto)]
    nd = len(netto)
    wk = cp[7::7][: nd // 7] / cp[0:nd:7][: nd // 7] - 1
    return pd.Series(wk, index=B["dec"][0::7][: nd // 7])


def newey_t(x, ritardi: int = 4) -> float:
    from research.programma6 import asticella as ast
    v = np.asarray(x, float)
    lunga = ast.varianza_lunga(v, ritardi)
    return float(v.mean() / math.sqrt(lunga / len(v))) if lunga > 0 else 0.0


def misure(ws: pd.Series, spese_periodo: float = 0.0) -> dict:
    from research.programma6 import terza as te
    from research.programma7 import capitale_finale as cf
    v = ws.to_numpy(float)
    z = te.numeri_settimana(ws)
    eq = np.r_[1.0, np.cumprod(1 + v)]
    anni = len(v) * 7 / 365.25
    anno = pd.to_datetime(ws.index.to_numpy() * 86400, unit="s").year.to_numpy()
    out = {"settimane": len(v), "sharpe": z["sharpe"], "rendimento_composto": float(eq[-1] - 1),
           "annuo_composto": float(eq[-1] ** (1 / anni) - 1), "discesa": float((eq / np.maximum.accumulate(eq) - 1).min()),
           "per_anno": {int(a): float(np.prod(1 + v[anno == a]) - 1) for a in sorted(set(anno))},
           "capitale_da_1000": cf.euro(cf.capitale(ws, int(ws.index[0]), "1000"))}
    out["spese_annue_punti"] = float(spese_periodo / anni)
    return out


def confronto(var: pd.Series, orig: pd.Series) -> dict:
    m_v, m_o = misure(var), misure(orig)
    d = (var - orig).to_numpy(float)
    c = {"sharpe_var": m_v["sharpe"], "sharpe_orig": m_o["sharpe"], "a_sharpe": bool(m_v["sharpe"] - m_o["sharpe"] >= 0.10),
         "b_discesa": bool(m_v["discesa"] >= m_o["discesa"] - 1e-12), "discesa_var": m_v["discesa"], "discesa_orig": m_o["discesa"],
         "t_differenza": newey_t(d, 4), "annuo_var": m_v["annuo_composto"], "annuo_orig": m_o["annuo_composto"]}
    c["c_t"] = bool(c["t_differenza"] >= 2.0)
    c["d_annuo"] = bool(m_v["annuo_composto"] - m_o["annuo_composto"] >= -0.03)
    anni = [a for a in (2024, 2025, 2026)]
    meglio = [a for a in anni if m_v["per_anno"].get(a, -9) > m_o["per_anno"].get(a, 9)]
    c["anni_meglio"] = meglio
    c["e_anni"] = bool(len(meglio) >= 2)
    c["passa"] = bool(c["a_sharpe"] and c["b_discesa"] and c["c_t"] and c["d_annuo"] and c["e_anni"])
    return c


# ------------------------------------------------------------------ perdite (descrittivo)
def perdite(B: dict, W: np.ndarray, r: dict, nome: str) -> pd.DataFrame:
    from research.programma7.misure_g1 import perdite_famiglie as pf, perdite_g1_f5 as pg
    from research.programma6 import seconda as sc
    dati = [sc.data(int(d)) for d in B["dec"]]
    btc = list(B["simboli"]).index("BTCUSDT")
    df = pg.scomponi(W, r["Reff"], r["Feff"], B["costo"], r["spese"], B["simboli"], B["U"], dati, btc)
    R0 = B["R0"]
    df["mercato_100"] = [float(np.mean(R0[k][B["U"][k]])) if B["U"][k].any() else np.nan for k in range(B["n"])]
    df["btc"] = R0[:, btc]
    df["netto_motore"] = r["netto"]
    return df


def tabella_perdite(df: pd.DataFrame, da: str | None, nome_netto="netto") -> dict:
    from research.programma7.misure_g1 import perdite_famiglie as pf
    d = df if da is None else df[df.data >= da]
    t = pf.tabella(d)
    p = d[d.netto < 0].netto.sort_values().head(20)
    return {"periodi": t["periodi"], "in_perdita": t["in_perdita"], "somma_perdite_pt": t["perdita_totale_pt"], "perdita_media_pt": float(-d[d.netto < 0].netto.mean() * 100) if (d.netto < 0).any() else 0.0,
            "venti_peggiori_pt": [round(float(x) * 100, 2) for x in p.to_numpy()], "famiglie": {k: {"periodi": v["periodi"], "perdita_pt": v["perdita_pt"]} for k, v in t["famiglie"].items()}}


def esegui_tutto(modo: str) -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import cinquantaseiesima as cs
    from research.programma7 import centosettantaquattresima as f5
    from research.programma7 import capitale_finale as cf
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda s: print(s, flush=True)
    ctx = f5.contesto()
    out = {"commit": cm}
    BB = {}
    for fam in ("G1", "F5"):
        BB[fam] = base(fam, ctx)
        tabelle(BB[fam], log)
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---- parita'
    par = {"soglia": 1e-12, "confronti": {}}
    ok = True
    for fam in ("G1", "F5"):
        B = BB[fam]
        r0 = conta(B, B["W"])
        # (a) le spese a limite contro l'originale (cinquantaseiesima.spese_a_limite)
        if fam == "G1":
            sp, n_tot, n_lim, n_senza = cs.spese_a_limite(B["W"], B["R"], B["dec"], B["simboli"], B["costo"], ore_di=B["ore"])
        else:                              # F5: l'originale parte dalla prima riga del pannello (f5.conta)
            k0 = int(np.flatnonzero(ctx["lunedi"] >= B["dec"][0])[0])
            sp_all, n_tot, n_lim, n_senza = cs.spese_a_limite(ctx["W5"], ctx["R"], ctx["lunedi"], B["simboli"], B["costo"], ore_di=B["ore"])
            sp = sp_all[k0:k0 + B["n"]]
        d_sp = float(np.abs(sp - r0["spese"]).max())
        # (b) la serie contro il file committato
        if fam == "G1":
            ref = pd.read_csv(RIS_CF / "giorni_G1_G1.csv.gz")
            cap = ref["capitale_inizio_giorno_senza_stop"].to_numpy()
            rit_rif = cap[1:] / cap[:-1] - 1
            mio = r0["netto"][: len(rit_rif)]
            dif = np.abs(rit_rif - mio)
            quanti, attesi = len(rit_rif), len(B["dec"]) - 1
        else:
            ref = pd.read_csv(RIS_CF / "settimane_F5_F5_senza_stop.csv.gz", index_col=0)["netto"]
            serie = pd.Series(r0["netto"], index=B["dec"])
            c = ref.index.intersection(serie.index)
            dif = (ref.loc[c] - serie.loc[c]).abs().to_numpy()
            quanti, attesi = len(c), len(ref)
        good = bool(d_sp < 1e-12 and dif.max() < 1e-12 and quanti == attesi)
        ok &= good
        par["confronti"][fam] = {"spese_a_limite_contro_originale_max": d_sp, "serie_contro_file_max": float(dif.max()), "periodi_confrontati": int(quanti), "attesi": int(attesi),
                                 "ordini_originale": [int(n_tot), int(n_lim), int(n_senza)], "coincide": good}
        # parita' con s = 1 e senza uscite = la stessa cosa (nessun passaggio diverso nel codice): s=1 -> pesi identici
        assert np.array_equal(pesi_coperti(B["W"], np.ones(B["n"])), B["W"])
    par["coincide"] = bool(ok)
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=conv))
    prove.registra(ID, "parita", {"controllo": "G1 senza stop e F5 senza stop contro i file di risultati_capitale_finale, spese a limite contro cinquantaseiesima.spese_a_limite, entro 1e-12"},
                   "giornaliera e settimanale", int(BB["G1"]["n"] + BB["F5"]["n"]), par["confronti"], "parita ok" if ok else "parita NON ok", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[parita] {'OK' if ok else 'NON COINCIDE'} " + str({k: (f"{v['spese_a_limite_contro_originale_max']:.1e}", f"{v['serie_contro_file_max']:.1e}", v['periodi_confrontati'], v['attesi']) for k, v in par['confronti'].items()}))
    if not ok:
        log("PARITA NON COINCIDE: mi fermo")
        return 1
    if modo == "parita":
        return 0

    # ---- le sei serie e gli originali
    S = {}
    s_val = {}
    for fam in ("G1", "F5"):
        B = BB[fam]
        s, nvalidi = rapporto_s(B)
        Wa = pesi_coperti(B["W"], s)
        s_val[fam] = (s, nvalidi)
        S[(fam, "orig")] = (B["W"], conta(B, B["W"]))
        S[(fam, "A")] = (Wa, conta(B, Wa))
        S[(fam, "B")] = (B["W"], conta(B, B["W"], uscite=True))
        S[(fam, "C")] = (Wa, conta(B, Wa, uscite=True))
        log(f"[{fam}] {time.time() - t0:.0f}s s medio {s.mean():.3f}")
    # neutre (descrittivo): da leggere dopo, se ci sono
    ini = {"G1": None, "F5": None}
    prova0 = int(sc.giorno(2024, 1, 1))
    serie = {k: settimanale(BB[k[0]], v[1]["netto"]) for k, v in S.items()}
    spese_tot = {k: float(v[1]["spese"].sum()) for k, v in S.items()}
    mis_t, mis_i, conf = {}, {}, {}
    for k, ws in serie.items():
        sp_k = S[k][1]["spese"]
        dec = BB[k[0]]["dec"]
        sp_t = float(sp_k[dec >= prova0].sum())
        mis_i[k] = misure(ws, float(sp_k.sum()))
        mis_t[k] = misure(ws[ws.index >= prova0], sp_t)
    for fam in ("G1", "F5"):
        for v in ("A", "B", "C"):
            conf[(fam, v)] = confronto(serie[(fam, v)][serie[(fam, v)].index >= prova0], serie[(fam, "orig")][serie[(fam, "orig")].index >= prova0])
    # ---- esame in vigore, sulle sei serie intere
    nuove = {f"179 {fam} {v}": serie[(fam, v)] for fam in ("G1", "F5") for v in ("A", "B", "C")}

    def mis_e(n):
        fam, v = n.split()[1:]
        ws = serie[(fam, v)]
        return {**te.numeri_settimana(ws), "annuo": mis_i[(fam, v)]["annuo_composto"], "per_anno": mis_i[(fam, v)]["per_anno"]}
    ex = ast.esame(nuove, {n: mis_e(n) for n in nuove})
    rif_n = {f"179 {fam} orig": serie[(fam, "orig")] for fam in ("G1", "F5")}
    log(f"[esame] {time.time() - t0:.0f}s")
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    # ---- registro delle varianti
    for fam in ("G1", "F5"):
        B = BB[fam]
        prove.registra(ID, f"{fam}_originale", {"famiglia": fam, "riferimento": True}, "giornaliera" if fam == "G1" else "settimanale", int(B["n"]),
                       {"intero": mis_i[(fam, "orig")], "prova": mis_t[(fam, "orig")]}, "riferimento", note="ricalcolato con lo stesso motore; non conta come prova", seme=SEME, commit=cm)
        for v in ("A", "B", "C"):
            iv = ex["candidate"][f"179 {fam} {v}"]["in_vigore"]
            prove.registra(ID, f"{fam}_{v}", {"famiglia": fam, "variante": v, "giorni_storia": GIORNI_STORIA, "s_min": S_MIN, "s_max": S_MAX, "soglia_uscita": SOGLIA[fam]},
                           "giornaliera" if fam == "G1" else "settimanale", int(B["n"]),
                           {"intero": mis_i[(fam, v)], "prova": mis_t[(fam, v)], "confronto": conf[(fam, v)], "esame": {k: iv[k] for k in iv if not isinstance(iv[k], (list, dict))}},
                           f"esame {iv.get('esito')}; confronto {'passa' if conf[(fam, v)]['passa'] else 'non migliora'}", seme=SEME, commit=cm)
    # ---- perdite, uscite, s
    per, uscite_info = {}, {}
    for fam in ("G1", "F5"):
        B = BB[fam]
        W0, r0 = S[(fam, "orig")]
        dfs = {v: perdite(B, S[(fam, v)][0], S[(fam, v)][1], v) for v in ("orig", "A", "B", "C")}
        for v, df in dfs.items():
            df.to_csv(RIS / f"periodi_{fam}_{v}.csv.gz", index=False)
        da = sc.data(prova0)
        per[fam] = {v: {"prova": tabella_perdite(df, da), "intero": tabella_perdite(df, None)} for v, df in dfs.items()}
        # uscite
        for v in ("B", "C"):
            W, r = S[(fam, v)]
            E = r["E"] & (W < 0)
            k_, j_ = np.nonzero(E)
            R0 = B["R0"]
            fin_ = 1 + R0[k_, j_]
            esci = r["exp"][k_, j_]
            guad = -W[k_, j_] * (fin_ - esci)       # + = l'uscita ha risparmiato (la moneta chiude piu' in alto del prezzo di uscita)
            costo_u = np.abs(W[k_, j_]) * esci * B["costo"][j_]
            dec = B["dec"][k_]
            for nome_p, m_ in (("prova", dec >= prova0), ("intero", np.ones(len(k_), bool))):
                uscite_info.setdefault(fam, {}).setdefault(v, {})[nome_p] = {
                    "uscite": int(m_.sum()), "risparmiato": int((guad[m_] > 0).sum()), "chiude_sotto_l_apertura": int((fin_[m_] < 1).sum()),
                    "rinunciato_a_un_ritorno": int(((fin_[m_] < esci[m_]) & (guad[m_] < 0)).sum()), "guadagno_lordo_uscite_pt": float(guad[m_].sum() * 100),
                    "costo_uscite_pt": float(costo_u[m_].sum() * 100), "guadagno_netto_uscite_pt": float((guad[m_].sum() - costo_u[m_].sum()) * 100),
                    "ora_media_uscita": float(r["exh"][k_[m_], j_[m_]].mean()) if m_.any() else None}
            pd.DataFrame({"giorno": [sc.data(int(x)) for x in dec], "moneta": np.array(B["simboli"])[j_], "ora": r["exh"][k_, j_], "prezzo_uscita": esci, "peso": W[k_, j_],
                          "chiusura_periodo": fin_, "risparmio": guad}).to_csv(RIS / f"uscite_{fam}_{v}.csv", index=False)
        s, nv = s_val[fam]
        m_ = B["dec"] >= prova0
        per[fam]["s"] = {"medio": float(s.mean()), "medio_prova": float(s[m_].mean()), "quota_a_0_8": float((s <= S_MIN + 1e-12).mean()), "quota_a_1_25": float((s >= S_MAX - 1e-12).mean()),
                         "quota_a_1_senza_storia": float((nv < MIN_VALIDI).mean()), "quota_a_0_8_prova": float((s[m_] <= S_MIN + 1e-12).mean()), "quota_a_1_25_prova": float((s[m_] >= S_MAX - 1e-12).mean())}
        # A + B contro C
        dn = {v: S[(fam, v)][1]["netto"] - S[(fam, "orig")][1]["netto"] for v in ("A", "B", "C")}
        per[fam]["scomposizione_C_pt"] = {"intero": {"A": float(dn["A"].sum() * 100), "B": float(dn["B"].sum() * 100), "C": float(dn["C"].sum() * 100), "sovrapposizione": float((dn["C"] - dn["A"] - dn["B"]).sum() * 100)},
                                          "prova": {"A": float(dn["A"][m_].sum() * 100), "B": float(dn["B"][m_].sum() * 100), "C": float(dn["C"][m_].sum() * 100),
                                                    "sovrapposizione": float((dn["C"] - dn["A"] - dn["B"])[m_].sum() * 100)}}
        pd.DataFrame({"periodo": B["dec"], "s": s, "giorni_validi": nv}).to_csv(RIS / f"s_{fam}.csv.gz", index=False)
    # ---- controllo contro il caso
    caso = {}
    rng = np.random.default_rng(SEME)
    for fam in ("G1", "F5"):
        B = BB[fam]
        n, N = B["n"], B["N"]
        m_ = B["dec"] >= prova0
        W0, r0 = S[(fam, "orig")]
        # (1) uscite a caso, stesse per numero, periodo e ora
        Wb, rb = S[(fam, "B")]
        Eb = rb["E"] & (Wb < 0)
        kk, jj = np.nonzero(Eb)
        res_u = []
        for it in range(NCASI):
            exh = np.full((n, N), -1, dtype=np.int64)
            exp = np.full((n, N), np.nan)
            for k, j in zip(kk, jj):
                h = int(rb["exh"][k, j])
                cand = [jx for jx in np.flatnonzero(Wb[k] != 0) if jx in B["OPR"] and np.isfinite(B["OPR"][jx][k, h]) and exh[k, jx] < 0]
                if not cand:
                    continue
                jx = int(rng.choice(cand))
                exh[k, jx] = h
                exp[k, jx] = float(B["OPR"][jx][k, h])
            r = conta(B, Wb, exh=exh, exp=exp)
            ws = settimanale(B, r["netto"])
            wp = ws[ws.index >= prova0]
            res_u.append((misure(wp)["sharpe"], float(np.prod(1 + wp.to_numpy()) - 1)))
        # (2) s rimescolato fra i periodi
        Wa, ra = S[(fam, "A")]
        s = s_val[fam][0]
        res_s = []
        for it in range(NCASI):
            sp_ = rng.permutation(s)
            r = conta(B, pesi_coperti(B["W"], sp_))
            ws = settimanale(B, r["netto"])
            wp = ws[ws.index >= prova0]
            res_s.append((misure(wp)["sharpe"], float(np.prod(1 + wp.to_numpy()) - 1)))
        ru, rs_ = np.array(res_u), np.array(res_s)
        caso[fam] = {"B_reale_sharpe_prova": mis_t[(fam, "B")]["sharpe"], "B_casuali_sharpe_p25_p50_p75_p95": [float(np.percentile(ru[:, 0], q)) for q in (25, 50, 75, 95)],
                     "B_quota_casuali_sotto_il_reale": float((ru[:, 0] < mis_t[(fam, "B")]["sharpe"]).mean()),
                     "B_casuali_composto_p50": float(np.percentile(ru[:, 1], 50)), "B_reale_composto_prova": mis_t[(fam, "B")]["rendimento_composto"],
                     "A_reale_sharpe_prova": mis_t[(fam, "A")]["sharpe"], "A_casuali_sharpe_p25_p50_p75_p95": [float(np.percentile(rs_[:, 0], q)) for q in (25, 50, 75, 95)],
                     "A_quota_casuali_sotto_il_reale": float((rs_[:, 0] < mis_t[(fam, "A")]["sharpe"]).mean()),
                     "A_sotto_il_75_percentile": bool(mis_t[(fam, "A")]["sharpe"] < np.percentile(rs_[:, 0], 75)), "originale_sharpe_prova": mis_t[(fam, "orig")]["sharpe"],
                     "uscite_a_caso_per_prova": int(len(kk))}
        log(f"[caso {fam}] {time.time() - t0:.0f}s")
    # ---- salvataggio
    for (fam, v), ws in serie.items():
        pd.DataFrame({"periodo": BB[fam]["dec"], "netto": S[(fam, v)][1]["netto"], "lordo": S[(fam, v)][1]["lordo"], "spese": S[(fam, v)][1]["spese"],
                      "spese_uscite": S[(fam, v)][1]["spese_uscite"], "funding": S[(fam, v)][1]["funding"]}).to_csv(RIS / f"periodi_netto_{fam}_{v}.csv.gz", index=False)
        ws.rename("netto").to_csv(RIS / f"settimane_{fam}_{v}.csv.gz")
    esito = {"commit": cm, "misure_intero": {f"{k[0]}_{k[1]}": v for k, v in mis_i.items()}, "misure_prova": {f"{k[0]}_{k[1]}": v for k, v in mis_t.items()},
             "confronto": {f"{k[0]}_{k[1]}": v for k, v in conf.items()}, "perdite": per, "uscite": uscite_info, "caso": caso,
             "esame": {n: {k: v for k, v in ex["candidate"][n].items() if k != "serie"} for n in nuove}}
    (RIS / "risultati.json").write_text(json.dumps(esito, indent=1, default=conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(esegui_tutto(sys.argv[1] if len(sys.argv) > 1 else "tutto"))
