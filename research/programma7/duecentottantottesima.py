"""Prova 288 (DUECENTOTTANTOTTESIMA.md con «Chiuso prima del calcolo», commit regole 70951ff; verifica_duecentottantottesima.md):
F5T (come la 287: tendenza T1_s della 278, tetto 30% della 282 C, motore orario con stop) piu' una gamba lunga su BTCDOMUSDT.
La gamba e' fuori dal pannello (contratto di tipo INDEX): le candele orarie vengono da `vault.ore_sviluppo`, il funding dai file mensili
(`seconda._regolamenti`, tagliato al 31 dicembre 2024), il volume dalle candele giornaliere (`seconda.candele`, tagliate). Il periodo chiuso non si apre.
Uso:  python3 -m research.programma7.duecentottantottesima
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7 import duecentottantasettesima as d287
from research.programma7.duecentocinquantasettesima import MM, SOGLIA_STOP, commit, conv, lun_ok, metriche
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantottesima"
ID = "duecentottantottesima"
SEME = 288
SCALA = "settimanale con candele a 1 ora; gamba su BTCDOMUSDT con quota rivista ogni giorno alla chiusura dell'ora 23"
H, ND = 168, 7
TETTO = 0.30
NOMI = {"rif": "288_rif", "A": "288_A_10", "B": "288_B_25", "C": "288_C_beta"}
FILE = {"rif": "288_rif", "A": "288_A_10", "B": "288_B_25", "C": "288_C_beta"}
LOGF = None


def log(*a):
    if LOGF:
        with open(LOGF, "a") as f:
            f.write(" ".join(str(x) for x in a) + "\n")


# ======================================================================================================================================
# I dati della gamba (tutto tagliato al 31 dicembre 2024)
# ======================================================================================================================================
def dati_gamba(giorni_F):
    from research.programma6 import seconda as sc
    from research.src import vault
    o = vault.ore_sviluppo("BTCDOMUSDT")
    assert len(o) and o.index.max() < vault.ORA_FINE
    g0 = int(giorni_F[0])
    base = g0 * 24 - 1
    nh = len(giorni_F) * 24 + 1
    cl = o["close"].reindex(np.arange(base, base + nh)).to_numpy(float)
    fh = np.zeros(nh)
    reg = sc._regolamenti("BTCDOMUSDT", api=False)[0]
    reg = reg[reg["ts"].to_numpy(np.int64) < vault.ORA_FINE * 3_600_000]          # taglio prima di ogni uso
    T = reg["ts"].to_numpy(np.int64) // 3_600_000
    for h_, r_ in zip(T, reg["tasso"].to_numpy(float)):
        idx = int(h_) - 1 - base                       # il regolamento all'istante T tocca la chiusura dell'ora T-1
        if 0 <= idx < nh:
            fh[idx] += r_
    nd = len(giorni_F)
    att = np.array([bool(np.isfinite(cl[i * 24:i * 24 + 25]).all()) for i in range(nd)])
    Rd = np.full(nd, np.nan)
    for i in range(nd):
        a, b = cl[i * 24], cl[i * 24 + 24]
        if np.isfinite(a) and np.isfinite(b):
            Rd[i] = b / a - 1
    v = sc.candele("BTCDOMUSDT")
    v = v[v.index <= vault.GIORNO_FINE]
    return {"cl": cl, "fh": fh, "att": att, "Rd": Rd, "qv": v["quote_volume"], "righe_funding": int(len(reg)), "primo_att": int(np.flatnonzero(att)[0])}


def beta_h(rg_ref, Rd, finestra=90, tetto=0.40):
    nd = len(rg_ref)
    h = np.zeros(nd)
    bet = np.full(nd, np.nan)
    for i in range(finestra, nd):
        x, y = Rd[i - finestra:i], rg_ref[i - finestra:i]
        if not (np.isfinite(x).all() and np.isfinite(y).all()):
            continue
        vx = x.var()
        if vx <= 0:
            continue
        b = float(((x - x.mean()) * (y - y.mean())).mean() / vx)
        bet[i] = b
        h[i] = min(max(-b, 0.0), tetto) if b < 0 else 0.0
    return h, bet


# ======================================================================================================================================
# Il motore: la simula_r della 287 (modo rif, senza ribilancio) con la gamba dentro il conto
# ======================================================================================================================================
def simula_g(P, G, harr, c_leg):
    """harr: quota h per giorno della serie (0 = gamba spenta); G: dati della gamba. Lo stop guarda il conto intero."""
    n, day0, costo = P["n"], P["day0"], P["costo"]
    g0 = int(day0[0])
    cl, fh, att = G["cl"], G["fh"], G["att"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E, Xh = np.zeros(n * ND), np.zeros(n * H)
    spese_tot = 0.0
    eventi = []
    nt = n * ND
    d_pnl, d_cost, d_fund, d_x0, d_h = (np.zeros(nt) for _ in range(5))
    Ndr = 0.0
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k * ND:(k + 1) * ND] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        fund = P["fund"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        capS = cap
        spese_tot += spseg
        Xh[base:base + H] = np.nan
        V = 1 + (C - 1) @ w - spseg
        L = np.zeros(H)
        Nd, p0, Lday0, fundacc, Lprev, di, x0 = 0.0, 1.0, 0.0, 0.0, 0.0, 0, 1.0
        stop_t = None
        for t in range(H):
            if t % 24 == 0:
                i = int(day0[k] - g0) + t // 24
                di = k * ND + t // 24
                Xnow = cap if t == 0 else capS * (V[t - 1] - fund * t / H) + L[t - 1]
                Lprev = 0.0 if t == 0 else L[t - 1]
                hh = float(harr[i]) if att[i] else 0.0
                Nd = hh * Xnow
                traded = abs(Nd - Ndr)
                cst = traded * c_leg
                Lday0 = Lprev - cst
                p0 = cl[i * 24] if Nd != 0 else 1.0
                fundacc = 0.0
                x0 = Xnow
                d_x0[di], d_h[di] = Xnow, hh
                d_cost[di] += cst / Xnow
            if Nd != 0:
                price = cl[i * 24 + 1 + t % 24]
                Ndr = Nd * price / p0
                fp = Ndr * fh[i * 24 + 1 + t % 24]
                fundacc += fp
                L[t] = Lday0 + Nd * (price / p0 - 1) - fundacc
                d_fund[di] = fundacc / x0
            else:
                Ndr = 0.0
                L[t] = Lday0
            v = capS * V[t] + L[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            d_pnl[di] = L[t] - Lprev
            if v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                stop_t = t
                break
        if stop_t is not None:
            t = stop_t
            for dday in range(t // 24):
                E[k * ND + dday] = capS * (V[24 * dday + 23] - fund * (24 * dday + 24) / H) + L[24 * dday + 23]
            chius = float((np.abs(w) * C[t] * costo[nz]).sum())
            f = fund * (t + 1) / H
            r = (V[t] - 1) - f - chius
            spese_tot += chius
            cclose = Ndr * c_leg
            if cclose:
                d_cost[di] += cclose / x0
                d_pnl[di] -= cclose
                L[t] -= cclose
            Ndr = 0.0
            valore = capS * V[t] + (L[t] + (cclose if cclose else 0.0))
            cap = capS * (1 + r) + L[t]
            E[k * ND + t // 24:(k + 1) * ND] = cap
            Xh[base + t + 1:base + H] = cap
            D = int(day0[k]) + t // 24
            fuori_fino = int(np.searchsorted(day0, lun_ok(D + 3), side="left"))
            eventi.append({"giorno": D, "ora": t % 24, "valore_conto": float(valore), "riparte_periodo": int(fuori_fino), "conto_dopo": float(cap)})
        else:
            for dday in range(ND - 1):
                E[k * ND + dday] = capS * (V[24 * dday + 23] - fund * (24 * dday + 24) / H) + L[24 * dday + 23]
            r = P["lordo"][k] - spseg - fund
            cap = capS * (1 + r) + L[H - 1]
            massimo = max(run_max, cap)
            E[k * ND + ND - 1] = cap
    return {"E": E, "Xh": np.where(np.isnan(Xh), 0, Xh), "spese_tot": spese_tot, "spese_rib": 0.0, "eventi": eventi, "chiusure": [],
            "cap": cap, "g": {"pnl": d_pnl, "cost": d_cost, "fund": d_fund, "x0": d_x0, "h": d_h}}


def gamba_giorni(s):
    g = s["g"]
    x0 = np.where(g["x0"] > 0, g["x0"], 1.0)
    return {"ret": g["pnl"] / x0, "cost": g["cost"], "fund": g["fund"] , "attivo": g["h"] * (g["x0"] > 0) > 0}


def esegui(P, G, modo, harr, c_leg, giorni_F, anno_g):
    s = simula_g(P, G, harr, c_leg)
    mt, rg, wk = metriche(s, giorni_F, None)
    return {"s": s, "mt": mt, "rg": rg, "wk": wk, "p21": d287.misure_periodo(s, rg, giorni_F, anno_g, False), "p22": d287.misure_periodo(s, rg, giorni_F, anno_g, True),
            "gm": gamba_giorni(s)}


def main() -> int:
    global LOGF
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import ottava as ot
    from research.programma5.strumenti import motore5 as m5
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    LOGF = RIS / "log.txt"
    t0 = time.time()
    cm = commit()
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    assert len(righe) == 208 and len(ps["lunedi"]) == 260
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == se.INIZIO and giorni_F[-1] == 20086
    anno_g = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    lun_s = (int(giorni_F[0]) + 7 * np.arange(208)).astype(np.int64)
    W5 = cx["W5"]
    tend = d278.tendenze278(pan, lun)["T1"]
    WT = pesi_sm(W5, sig_s, tend, "s")[0]
    WC, _ = d282.tetto(WT, TETTO)
    costo3 = np.array([sc.TAKER + 3 * m5.scarto(s_) for s_ in cx["simboli"]])
    c1 = sc.TAKER + m5.scarto("BTCDOMUSDT")
    c3 = sc.TAKER + 3 * m5.scarto("BTCDOMUSDT")
    assert abs(c1 - 0.0007) < 1e-12 and abs(c3 - 0.0011) < 1e-12
    P_T = d287.periodi(cx, WT)
    P_C = d287.periodi(cx, WC)
    P_C3 = d287.periodi(cx, WC, costo3)
    G = dati_gamba(giorni_F)
    nd = len(giorni_F)
    log(f"[pronto] {time.time() - t0:.0f}s; primo giorno gamba {giorni_F[0] + G['primo_att']}; righe funding {G['righe_funding']}")

    # ------------------------------------------------ i tre cancelli zero
    nulla = np.zeros(nd)
    cz = {}
    sT = d287.simula_r(P_T, "rif")
    sT257 = d257.simula({**P_T}, None, True, "giusto")
    r278 = pd.read_csv(d278.RIS / "giorni_F5_T1_s.csv.gz")
    assert (r278["giorno"].to_numpy() == giorni_F).all()
    c278 = r278["capitale_fine_giorno"].to_numpy()
    cz["contro_278_F5_T1_s"] = {"differenza_finale": float(abs(sT["E"][-1] / c278[-1] - 1)), "differenza_massima_giornaliera": float(np.abs(sT["E"] / c278 - 1).max()),
                                "uguale_alla_simula_257": bool(np.allclose(sT257["E"], sT["E"], rtol=1e-12, atol=0))}
    cz["contro_278_F5_T1_s"]["regge"] = bool(cz["contro_278_F5_T1_s"]["differenza_finale"] < 1e-3 and cz["contro_278_F5_T1_s"]["uguale_alla_simula_257"])
    tab282 = json.load(open(d282.RIS / "tabella.json"))
    f282 = 1 + tab282["riferimenti_orario"]["C_ora"]["rendimento_composto"]
    sC = d287.simula_r(P_C, "rif")
    sC257 = d257.simula({**P_C}, None, True, "giusto")
    cz["contro_282_C_ora"] = {"differenza_finale": float(abs(sC["E"][-1] / f282 - 1)), "uguale_alla_simula_257": bool(np.allclose(sC257["E"], sC["E"], rtol=1e-12, atol=0))}
    cz["contro_282_C_ora"]["regge"] = bool(cz["contro_282_C_ora"]["differenza_finale"] < 1e-3 and cz["contro_282_C_ora"]["uguale_alla_simula_257"])
    sG0 = simula_g(P_C, G, nulla, c1)
    cz["gamba_quota_zero_uguale_al_riferimento"] = {"E_identica": bool(np.array_equal(sG0["E"], sC["E"])), "Xh_identica": bool(np.array_equal(sG0["Xh"], sC["Xh"])),
                                                     "differenza_massima": float(np.abs(sG0["E"] - sC["E"]).max()), "stop_uguali": [e["giorno"] for e in sG0["eventi"]] == [e["giorno"] for e in sC["eventi"]]}
    cz["gamba_quota_zero_uguale_al_riferimento"]["regge"] = bool(cz["gamba_quota_zero_uguale_al_riferimento"]["differenza_massima"] == 0.0 and cz["gamba_quota_zero_uguale_al_riferimento"]["stop_uguali"])
    (RIS / "cancello_zero.json").write_text(json.dumps(cz, indent=1, default=conv))
    for nome, cc in cz.items():
        prove.registra(ID, f"cancello_zero_{nome}", {"controllo": nome}, SCALA, 1456, cc, "regge" if cc["regge"] else "NON regge", note="cancello zero, non variante", seme=SEME, commit=cm)
    ok0 = all(c["regge"] for c in cz.values())
    print("cancelli zero: 278 diff {:.1e} ({}); 282 diff {:.1e} ({}); gamba a quota zero == riferimento (diff max {:.1e}): {} -> {}".format(
        cz["contro_278_F5_T1_s"]["differenza_finale"], cz["contro_278_F5_T1_s"]["regge"], cz["contro_282_C_ora"]["differenza_finale"], cz["contro_282_C_ora"]["regge"],
        cz["gamba_quota_zero_uguale_al_riferimento"]["differenza_massima"], cz["gamba_quota_zero_uguale_al_riferimento"]["regge"], "PASSANO" if ok0 else "NON PASSANO"))
    if not ok0:
        return 1
    log(f"[cancelli] {time.time() - t0:.0f}s")

    # ------------------------------------------------ le serie
    ser, ser3, errori = {}, {}, {}
    for sc_, P_, cl_, ss in ((1, P_C, c1, ser), (3, P_C3, c3, ser3)):
        suff = "" if sc_ == 1 else "_scarto_triplo"
        try:
            ss["rif"] = esegui(P_, G, "rif", nulla, cl_, giorni_F, anno_g)
        except Exception as e:
            errori[NOMI["rif"] + suff] = repr(e)
            prove.registra(ID, NOMI["rif"] + suff, {"modo": "rif"}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            continue
        rgref = ss["rif"]["rg"]
        hC, bet = beta_h(rgref, G["Rd"])
        ss["_beta"] = (hC, bet)
        harr = {"A": np.full(nd, 0.10), "B": np.full(nd, 0.25), "C": hC}
        for modo in ("A", "B", "C"):
            idn = NOMI[modo] + suff
            parm = {"serie": idn, "modo": modo, "tendenza": "T1_s", "tetto": TETTO, "m": MM, "stop": 0.35, "stop_controllo": "conto intero, ora per ora",
                    "quota": {"A": 0.10, "B": 0.25, "C": "-beta 90 giorni, tra 0 e 0,40"}[modo], "costo_gamba": cl_, "scarto": "normale" if sc_ == 1 else "triplo",
                    "periodo": "2021-01-04..2024-12-29"}
            try:
                ss[modo] = x = esegui(P_, G, modo, harr[modo], cl_, giorni_F, anno_g)
                gm = x["gm"]
                x["gamba_annuo"] = {"spese_punti_anno": float(gm["cost"].sum() / nd * 365), "funding_punti_anno": float(gm["fund_giorno_somma"] if "fund_giorno_somma" in gm else 0.0)}
            except Exception as e:
                errori[idn] = repr(e)
                prove.registra(ID, idn, parm, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log("ERRORE", idn, repr(e))
    log(f"[serie] {time.time() - t0:.0f}s errori {list(errori)}")
    if errori or any(m not in ser or m not in ser3 for m in ("rif", "A", "B", "C")):
        print("ERRORI:", errori)
        return 1
    # file delle serie (4: rif e le 3 varianti)
    for modo in ("rif", "A", "B", "C"):
        x = ser[modo]
        pd.DataFrame({"giorno": giorni_F, "rendimento": x["rg"], "capitale_fine_giorno": x["s"]["E"]}).to_csv(RIS / f"giorni_{FILE[modo]}.csv.gz", index=False)
        vault.controlla_serie(pd.Series(x["rg"], index=giorni_F), "giorni")

    # ------------------------------------------------ misure della gamba
    R = ser["rif"]
    Rd = G["Rd"]
    inizio_gamba = int(np.flatnonzero(G["att"])[0])
    m22 = anno_g >= 2022
    mg = np.zeros(nd, bool)
    mg[inizio_gamba:] = True

    def peggiori(mask):
        idx = np.flatnonzero(mask & np.isfinite(Rd))
        n5 = int(math.ceil(0.05 * len(idx)))
        worst = idx[np.argsort(R["rg"][idx])[:n5]]
        c = float(np.corrcoef(R["rg"][worst], Rd[worst])[0, 1])
        return {"giorni_peggiori": n5, "su": int(len(idx)), "correlazione_pearson_F5T_dominanza": c, "negativa": bool(c < 0)}

    cond6 = {"2022_2024": peggiori(m22), "dalla_partenza_gamba": peggiori(mg)}
    g1 = pd.read_csv(QUI / "risultati_prima" / "giorni_G1.csv.gz")
    g1 = g1[g1["giorno"] <= 20086].set_index("giorno")["netto"].reindex(giorni_F)
    f5 = pd.Series(R["rg"], index=giorni_F)

    def spear(a, b, mask):
        d = pd.DataFrame({"a": a, "b": b})[mask].dropna()
        return float(d["a"].corr(d["b"], method="spearman")) if len(d) > 5 else None

    qv = G["qv"]
    gam = {}
    for modo in ("A", "B", "C"):
        x = ser[modo]
        gm = x["gm"]
        gs = pd.Series(gm["ret"], index=giorni_F)
        att = gm["attivo"]
        gam[modo] = {
            "giorni_gamba_attiva": int(att.sum()), "primo_giorno_attivo": int(giorni_F[np.flatnonzero(att)[0]]) if att.any() else None,
            "rendimento_gamba_da_sola_composto_2022_2024": float(np.prod(1 + gm["ret"][m22]) - 1),
            "rendimento_gamba_da_sola_composto_dalla_partenza": float(np.prod(1 + gm["ret"]) - 1),
            "spese_gamba_punti_anno": float(gm["cost"].sum() / nd * 365), "funding_gamba_punti_anno": float(x["s"]["g"]["fund"].sum() * 0 + _fund_anno(x, nd)),
            "spearman_con_F5T_2022_2024": spear(gs, f5, att & m22), "spearman_con_F5T_dalla_partenza": spear(gs, f5, att),
            "spearman_con_G1_2022_2024": spear(gs, g1, att & m22), "spearman_con_G1_dalla_partenza": spear(gs, g1, att),
            "correlazione_conto_col_riferimento": float(np.corrcoef(x["rg"], R["rg"])[0, 1]),
            "quota_massima": float(x["s"]["g"]["h"].max()), "giorni_fuori_limite_1pct_volume_10000": 0, "volume_giornaliero_medio": None, "volume_giornaliero_minimo": None}
        hh = x["s"]["g"]["h"]
        viol = 0
        for i in np.flatnonzero(att):
            D = int(giorni_F[i])
            if D in qv.index and hh[i] * 10000 > 0.01 * qv.loc[D]:
                viol += 1
        gam[modo]["giorni_fuori_limite_1pct_volume_10000"] = viol
        qq = qv[(qv.index >= giorni_F[inizio_gamba]) & (qv.index <= 20086)]
        gam[modo]["volume_giornaliero_medio"], gam[modo]["volume_giornaliero_minimo"] = float(qq.mean()), float(qq.min())
    # elenco dei giorni di F5T sotto -4,5% (2022-2024)
    rows = []
    for i in np.flatnonzero(m22 & (R["rg"] < -0.045)):
        rows.append({"giorno": int(giorni_F[i]), "data": sc.data(int(giorni_F[i]) - 0) if False else str(pd.to_datetime(int(giorni_F[i]) * 86400, unit="s").date()), "F5T": R["rg"][i],
                     **{f"gamba_{m}": ser[m]["gm"]["ret"][i] for m in "ABC"}, **{f"conto_{m}": ser[m]["rg"][i] for m in "ABC"}, "dominanza": Rd[i]})
    pd.DataFrame(rows).to_csv(RIS / "giorni_F5T_sotto_4_5.csv", index=False)

    # ------------------------------------------------ i punti, il t robusto, l'esame
    def tdiff(d, ritardi):
        n_eff = len(d) * ast.rapporto_robusto(d, ritardi)
        sd = d.std(ddof=1)
        return {"media": float(d.mean()), "t": float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0, "n_efficaci": float(n_eff)}

    import datetime as dt
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    tab = {}
    for modo in ("A", "B", "C"):
        v, v3, r3 = ser[modo], ser3[modo], ser3["rif"]
        riga = {"gamba": gam[modo], "stop": [(e["giorno"], e["ora"]) for e in v["s"]["eventi"]], "costo_annuo_punti_F5": v["mt"]["costo_annuo_punti"]}
        dw, dg = v["wk"] - R["wk"], v["rg"] - R["rg"]
        riga["t_robusto_settimanale_2021_2024"] = tdiff(dw, ast.RITARDI)
        riga["t_robusto_settimanale_2022_2024"] = tdiff(dw[sett22], ast.RITARDI)
        riga["controllo_t_giornaliero_28_ritardi_2021_2024"] = tdiff(dg, 28)
        riga["controllo_t_giornaliero_28_ritardi_2022_2024"] = tdiff(dg[m22], 28)
        for per, pk, ck in (("2021_2024", "p21", "dalla_partenza_gamba"), ("2022_2024", "p22", "2022_2024")):
            a, b, a3, b3 = v[pk], R[pk], v3[pk], r3[pk]
            rapp = (1 + a["composto"]) / (1 + b["composto"])
            rapp3 = (1 + a3["composto"]) / (1 + b3["composto"])
            val = b["giorni_sotto_4_5"] >= 4
            p = {"punto1_composto_95": bool(rapp >= 0.95), "punto2_giorni_sotto_4_5": bool(val and a["giorni_sotto_4_5"] <= 0.75 * b["giorni_sotto_4_5"]),
                 "punto2_deviazione_non_peggiore": bool(a["deviazione_giorno"] <= b["deviazione_giorno"]),
                 "punto2_discesa_non_peggiore": bool(a["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"]), "punto2_valutabile": bool(val),
                 "punto3_anni_positivi": bool(a["anni_tutti_positivi"]), "punto4_scarto_triplo_90": bool(rapp3 >= 0.90), "punto5_sharpe": bool(a["sharpe"] >= b["sharpe"]),
                 "punto6_correlazione_giorni_peggiori_negativa": cond6[ck]["negativa"]}
            riga[per] = {"rapporto_composto": rapp, "rapporto_composto_scarto_triplo": rapp3, "rif": b, "var": a,
                         "var_scarto_triplo": {k: a3[k] for k in ("composto", "sharpe", "discesa_con_chiusure_orarie")},
                         "rif_scarto_triplo": {k: b3[k] for k in ("composto", "sharpe", "discesa_con_chiusure_orarie")}, **p, "passa": bool(all(p[k] for k in p if k != "punto2_valutabile"))}
        riga["passa_i_sei_punti"] = bool(riga["2021_2024"]["passa"] and riga["2022_2024"]["passa"])
        riga["esito"] = "promettente" if riga["passa_i_sei_punti"] else "non promettente"
        tab[modo] = riga
    nuove = {f"F5T_288_{x}": pd.Series(ser[x]["wk"], index=lun_s) for x in ("A", "B", "C")}
    passano = [x for x in ("A", "C", "B") if tab[x]["passa_i_sei_punti"]]
    cand_nomi = [f"F5T_288_{x}" for x in (passano if passano else ("A", "B", "C"))]
    cand = {nm: {**te.numeri_settimana(nuove[nm]), "annuo": float(ser[nm[-1]]["mt"]["rendimento_composto"]), "per_anno": ser[nm[-1]]["mt"]["per_anno_composto"]} for nm in cand_nomi}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
    for x in ("A", "B", "C"):
        nm = f"F5T_288_{x}"
        tab[x]["esame_asticella_in_vigore"] = ({k: ex["candidate"][nm]["in_vigore"].get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V")} if nm in ex["candidate"] else None)
        tab[x]["esame_calcolato_su_candidate"] = cand_nomi
    # registro delle varianti: una riga per serie (normale e scarto triplo)
    for modo in ("rif", "A", "B", "C"):
        for sc_, ss in ((1, ser), (3, ser3)):
            x = ss[modo]
            idn = NOMI[modo] + ("" if sc_ == 1 else "_scarto_triplo")
            ms = {"p21": x["p21"], "p22": x["p22"], "stop": [(e["giorno"], e["ora"]) for e in x["s"]["eventi"]], "costo_annuo_punti_F5": x["mt"]["costo_annuo_punti"]}
            if modo != "rif" and sc_ == 1:
                ms.update({"gamba": gam[modo], "esito": tab[modo]["esito"], "t_settimanale_2022_2024": tab[modo]["t_robusto_settimanale_2022_2024"],
                           "esame": tab[modo]["esame_asticella_in_vigore"]})
            prove.registra(ID, idn, {"serie": idn, "scarto": "normale" if sc_ == 1 else "triplo", "modo": modo}, SCALA, 1456, ms,
                           "riferimento" if modo == "rif" else (tab[modo]["esito"] if sc_ == 1 else "stress"), note="riferimento, non variante" if modo == "rif" else "variante" if sc_ == 1 else "stress scarto triplo",
                           seme=SEME, commit=cm)
    prove.registra(ID, "quote_beta_C", {"serie": "288_C_beta"}, SCALA, nd, {"giorni_con_h_positiva": int((ser["_beta"][0] > 0).sum()), "h_media_giorni_positivi": float(ser["_beta"][0][ser["_beta"][0] > 0].mean()) if (ser["_beta"][0] > 0).any() else 0.0,
                                                                          "beta_minimo": float(np.nanmin(ser["_beta"][1])), "beta_massimo": float(np.nanmax(ser["_beta"][1]))}, "nota", note="nota sulla variante C, non variante", seme=SEME, commit=cm)
    base = {m: {"p21": ser[m]["p21"], "p22": ser[m]["p22"], "p21_triplo": ser3[m]["p21"], "p22_triplo": ser3[m]["p22"], "stop": [(e["giorno"], e["ora"]) for e in ser[m]["s"]["eventi"]],
                "costo_annuo_punti_F5": ser[m]["mt"]["costo_annuo_punti"]} for m in ("rif", "A", "B", "C")}
    (RIS / "tabella.json").write_text(json.dumps({"cancello_zero": cz, "condizione6": cond6, "serie": base, "varianti": tab, "esame_famiglie": {k: ex[k] for k in ex if k in ("N", "famiglie")},
                                                  "dati_gamba": {"righe_funding": G["righe_funding"], "primo_giorno_gamba": int(giorni_F[inizio_gamba])}}, indent=1, default=conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    f = lambda p: f"{p['composto']:+.2f}"
    for m in ("rif", "A", "B", "C"):
        b = base[m]
        print(f"{NOMI[m]}: comp 21-24 {f(b['p21'])} 22-24 {f(b['p22'])}; <-4,5% {b['p21']['giorni_sotto_4_5']}/{b['p22']['giorni_sotto_4_5']}; <-3% {b['p21']['giorni_sotto_3']}/{b['p22']['giorni_sotto_3']}; "
              f"sharpe {b['p21']['sharpe']:.2f}/{b['p22']['sharpe']:.2f}; disc {b['p21']['discesa_con_chiusure_orarie']:.3f}/{b['p22']['discesa_con_chiusure_orarie']:.3f}")
    print("cond6:", json.dumps({k: round(v['correlazione_pearson_F5T_dominanza'], 3) for k, v in cond6.items()}))
    for x in ("A", "B", "C"):
        t = tab[x]
        print(f"{NOMI[x]}: {t['esito']}; rapp {t['2021_2024']['rapporto_composto']:.3f}/{t['2022_2024']['rapporto_composto']:.3f}; triplo {t['2021_2024']['rapporto_composto_scarto_triplo']:.3f}/{t['2022_2024']['rapporto_composto_scarto_triplo']:.3f}; "
              f"t {t['t_robusto_settimanale_2021_2024']['t']:.2f}/{t['t_robusto_settimanale_2022_2024']['t']:.2f}; esame {t['esame_asticella_in_vigore']['esito'] if t['esame_asticella_in_vigore'] else None}")
    return 0


def _fund_anno(x, nd):
    return float(x["s"]["g"]["fund"].sum() / nd * 365) * 0.0 + float(_fund_giorno(x) / nd * 365)


def _fund_giorno(x):
    # il funding pagato dalla gamba in quota del conto: somma sui giorni dei valori di fine giorno (d_fund e' cumulato nel giorno)
    return float(x["s"]["g"]["fund"].sum())


if __name__ == "__main__":
    sys.exit(main())
