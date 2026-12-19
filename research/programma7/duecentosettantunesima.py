"""Prova 271 (DUECENTOSETTANTUNESIMA.md, regole bab875c): prevedere il resto della giornata di G1 per chiudere prima del calo.
G1 al 300% nel motore orario della prova 257 (importato); due modelli (ridge e alberi a gradiente) imparano sugli anni prima e si provano sull'anno dopo.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantunesima
"""
from __future__ import annotations

import gzip
import io
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7
from research.programma7 import duecentocinquantottesima as m8

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantunesima"
ID = "duecentosettantunesima"
SEME = 271
KS = (0.0030, 0.0060)
NOMI_INFO = ["guadagno_fino_a_h", "massimo_fino_a_h", "distanza_dal_massimo", "ora_h", "rend_ultima_ora", "rend_ultime_3_ore", "btc_dalle_00",
             "btc_ultime_3_ore", "volatilita_oraria", "rend_conto_giorno_prima", "giorno_settimana", "ore_dal_funding", "quota_monete_che_salgono"]
# le 11 informazioni del testo (5 e 6 contano 2 colonne ciascuna: ultima ora e ultime 3 ore; Bitcoin dalle 00:00 e ultime 3 ore) -> 13 colonne


def feature_giorno(V, V0, C, wsign, btc_c, btc_o0, prev_ret, dow):
    """Le informazioni alla chiusura di ogni ora h = 0..22 di un giorno: (23, 13). Ogni colonna in riga h usa solo i valori fino all'ora h."""
    g = V / V0 - 1
    cmax = np.maximum.accumulate(g)
    Vx = np.concatenate([[V0], V])
    r = Vx[1:] / Vx[:-1] - 1
    h = np.arange(24)
    last3 = Vx[h + 1] / Vx[np.maximum(h - 2, 0)] - 1
    bx = np.concatenate([[btc_o0], btc_c])
    bt = btc_c / btc_o0 - 1
    bt3 = bx[h + 1] / bx[np.maximum(h - 2, 0)] - 1
    n = h + 1
    s1, s2 = np.cumsum(r), np.cumsum(r * r)
    vol = np.sqrt(np.maximum(s2 / n - (s1 / n) ** 2, 0.0))
    share = (((C - 1) * wsign[None, :]) > 0).mean(axis=1) if C.shape[1] else np.zeros(24)
    X = np.stack([g, cmax, cmax - g, h.astype(float), r, last3, bt, bt3, vol, np.full(24, prev_ret), np.full(24, float(dow)), ((h + 1) % 8).astype(float), share], axis=1)
    return X[:23]


def simula3(P, flags, stop=True, restart="giusto"):
    """Copia di `simula2` (G1, giornaliera): chiude tutto alla prima ora h <= 22 con flags[k][h] vero (a mercato, ferma fino alle 00:00)."""
    H, n = P["H"], P["n"]
    day0, costo = P["day0"], P["costo"]
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n)
    Xh = np.zeros(n * H)
    eventi, chiusure = [], []
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        spseg = P["apertura"](k) if (piatto and k > 0) else P["sp_n"][k]
        piatto = False
        run_max = massimo
        capS = cap
        V = 1 + (C - 1) @ w - spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if stop and v <= max(SOGLIA * run_max, SOGLIA * cap_fase):
                ev = ("stop", t)
                break
            if t <= 22 and flags is not None and flags[k][t]:
                ev = ("soglia", t)
                break
        if ev is None:
            r = P["lordo"][k] - spseg - P["fund"][k]
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k] = cap
            continue
        t = ev[1]
        chius = float((np.abs(w) * C[t] * costo[nz]).sum())
        f = P["fund"][k] * (t + 1) / H
        r = (V[t] - 1) - f - chius
        cap = capS * (1 + r)
        E[k] = cap
        Xh[base + t + 1:base + H] = cap
        if ev[0] == "stop":
            fuori_fino = int(np.searchsorted(day0, m7.lun_ok(int(day0[k]) + t // 24 + 3), side="left"))
            eventi.append({"giorno": int(day0[k]), "ora": t, "conto_dopo": float(cap)})
        else:
            chiusure.append({"giorno": int(day0[k]), "ora": t})
            massimo = max(run_max, cap)
            piatto = True
    return {"E": E, "Xh": Xh, "eventi": eventi, "chiusure": chiusure, "spese_tot": 0.0}


SOGLIA = m7.SOGLIA_STOP


def csv_bytes(giorni, rg, E):
    b = io.StringIO()
    pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(b, index=False)
    return b.getvalue().encode()


def main() -> int:
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.linear_model import Ridge
    from research.programma6 import asticella as ast, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = m7.commit()
    log = lambda x: print(x, flush=True)
    cx = m7.contesto()
    P = m7.periodi_G(cx, "G1")
    giorni = cx["giorni"]
    nd = len(giorni)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------- controlli del motore
    par = {"commit": cm}
    s0 = simula3(P, None, True)
    rg0 = s0["E"] / np.concatenate([[1.0], s0["E"][:-1]]) - 1
    with gzip.open(m7.RIS / "base_G1.csv.gz", "rb") as f:
        par["senza_regola_uguale_a_base_G1_257_byte_per_byte"] = bool(f.read() == csv_bytes(giorni, rg0, s0["E"]))
    fl = [[False] * 24 for _ in range(nd)]
    for k in range(nd):                      # regola di prova: chiude alla prima ora con guadagno del giorno >= +5% (la A della 257)
        V = 1 + (P["C"][k] - 1) @ P["w"][k] - P["sp_n"][k]
        g = V / (1 - P["sp_n"][k]) - 1
        fl[k] = [bool(g[h] >= 0.05) if h <= 22 else False for h in range(24)]
    s1 = simula3(P, fl, True)
    rg1 = s1["E"] / np.concatenate([[1.0], s1["E"][:-1]]) - 1
    with gzip.open(m7.RIS / "giorni_G1_A.csv.gz", "rb") as f:
        par["regola_gain5_uguale_a_A_257_byte_per_byte"] = bool(f.read() == csv_bytes(giorni, rg1, s1["E"]))
    log(f"[controlli motore] {par}")
    if not (par["senza_regola_uguale_a_base_G1_257_byte_per_byte"] and par["regola_gain5_uguale_a_A_257_byte_per_byte"]):
        (RIS / "controlli.json").write_text(json.dumps(par, indent=1))
        log("IL MOTORE NON RIDA' LA 257: mi fermo")
        return 1

    # ---------------- le informazioni e il resto della giornata
    ore = cx["ore"]
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    b = ore("BTCUSDT")
    bc = b["close"].reindex(oraidx).ffill().to_numpy().reshape(nd, 24)
    bo = b["open"].reindex(oraidx).ffill().to_numpy().reshape(nd, 24)[:, 0]
    netto = P["lordo"] - P["sp_n"] - P["fund"]
    Xs, ys, kk, hh = [], [], [], []
    V_all, V0_all = [], []
    for k in range(nd):
        w = P["w"][k]
        V = 1 + (P["C"][k] - 1) @ w - P["sp_n"][k]
        V0 = 1 - P["sp_n"][k]
        V_all.append(V)
        V0_all.append(V0)
        Xk = feature_giorno(V, V0, P["C"][k], np.sign(w), bc[k] / 1.0, bo[k], netto[k - 1] if k > 0 else 0.0, int((giorni[k] + 3) % 7))
        Xs.append(Xk)
        ys.append(V[23] / V[:23] - 1)
    X = np.concatenate(Xs)
    y = np.concatenate(ys)
    kk = np.repeat(np.arange(nd), 23)
    hh = np.tile(np.arange(23), nd)
    assert np.isfinite(X).all() and np.isfinite(y).all(), (np.isnan(X).sum(), np.isnan(y).sum())
    # ---------------- controllo contro lo sguardo nel futuro: se si cambiano i valori dopo l'ora h, le informazioni dalle ore 0..h non cambiano
    rng = np.random.default_rng(SEME)
    ok, sensibili = True, 0
    for k in rng.choice(nd, 60, replace=False):
        h = int(rng.integers(0, 22))
        w = P["w"][k]
        V, V0 = V_all[k].copy(), V0_all[k]
        C = P["C"][k].copy()
        bcc = bc[k].copy()
        Vm, Cm, bm = V.copy(), C.copy(), bcc.copy()
        Vm[h + 1:] *= rng.uniform(0.5, 1.5, 23 - h)
        Cm[h + 1:] *= rng.uniform(0.5, 1.5, (23 - h, C.shape[1]))
        bm[h + 1:] *= rng.uniform(0.5, 1.5, 23 - h)
        a = feature_giorno(V, V0, C, np.sign(w), bcc, bo[k], 0.0123, 2)
        c2 = feature_giorno(Vm, V0, Cm, np.sign(w), bm, bo[k], 0.0123, 2)
        ok &= bool(np.array_equal(a[:h + 1], c2[:h + 1]))
        sensibili += int(not np.array_equal(a[h + 1:], c2[h + 1:])) if h < 22 else 1
    par["nessuno_sguardo_nel_futuro"] = {"giorni_provati": 60, "informazioni_uguali_fino_a_h_con_futuro_cambiato": bool(ok), "giorni_in_cui_le_ore_dopo_h_cambiano": int(sensibili)}
    log(f"[controllo sguardo nel futuro] {par['nessuno_sguardo_nel_futuro']}")
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1, default=m7.conv))
    if not ok:
        log("LE INFORMAZIONI USANO IL FUTURO: mi fermo")
        return 1

    # ---------------- i due modelli, anno per anno
    def modello(nome):
        if nome == "A":
            from sklearn.pipeline import make_pipeline
            from sklearn.preprocessing import StandardScaler
            return make_pipeline(StandardScaler(), Ridge(alpha=1.0))
        return HistGradientBoostingRegressor(max_depth=3, max_iter=200, learning_rate=0.05, random_state=SEME)
    riga_anno = anno[kk]
    pred = {"A": np.full(len(y), np.nan), "B": np.full(len(y), np.nan)}
    previsione = {}
    for Y in (2022, 2023, 2024):
        tr = riga_anno < Y
        te_ = riga_anno == Y
        for nm in ("A", "B"):
            m = modello(nm).fit(X[tr], y[tr])
            pred[nm][te_] = m.predict(X[te_])
            p, yy = pred[nm][te_], y[te_]
            rho = float(pd.Series(p).rank().corr(pd.Series(yy).rank()))
            ngiorni = int((anno == Y).sum())
            t_ = float(rho * math.sqrt((ngiorni - 2) / (1 - rho ** 2)))
            q = pd.qcut(pd.Series(p).rank(method="first"), 5, labels=False).to_numpy()
            qm = [float(yy[q == i].mean()) for i in range(5)]
            previsione[f"{nm}_{Y}"] = {"correlazione_per_rango": rho, "t_sui_giorni": t_, "giorni": ngiorni, "ore": int(te_.sum()),
                                      "resto_giornata_medio_per_quinto_previsto_(basso->alto)": qm, "resto_medio_tutte_le_ore": float(yy.mean())}
            prove.registra(ID, f"previsione_{nm}_{Y}", {"modello": nm, "anno_provato": Y, "allenato_su": f"2021..{Y - 1}"}, "orario (ore 0-22 dei giorni)", int(te_.sum()),
                           previsione[f"{nm}_{Y}"], "misura della previsione", seme=SEME, commit=cm)
            log(f"[previsione {nm} {Y}] rho {rho:+.3f} t {t_:+.2f} quinti {[round(100 * v, 3) for v in qm]}")
    # ---------------- le 4 regole in avanti
    serie, base_av = {}, None
    i0 = int(np.flatnonzero(anno == 2022)[0])
    sb = simula3(P, None, True)
    mb, rgb, E2b, wkb, lunb = m8.serie_in_avanti(sb, giorni, i0)
    base_av = (mb, rgb, wkb)
    pd.DataFrame({"giorno": giorni[i0:], "rendimento": rgb, "capitale_fine_giorno": E2b}).to_csv(RIS / "giorni_avanti_senza_regola.csv.gz", index=False)
    for nm in ("A", "B"):
        for K in KS:
            flags = np.zeros((nd, 24), dtype=bool)
            ok_ = ~np.isnan(pred[nm])
            pm = np.full((nd, 23), np.nan)
            pm[kk[ok_], hh[ok_]] = pred[nm][ok_]
            flags[:, :23] = pm < -K
            s = simula3(P, flags, True)
            mv, rg, E2, wk, lun = m8.serie_in_avanti(s, giorni, i0)
            vn = f"{nm}_K{int(round(K * 10000)):03d}"
            serie[vn] = (mv, rg, wk, lun)
            vault.controlla_serie(pd.Series(rg, index=giorni[i0:]), "giorni")
            pd.DataFrame({"giorno": giorni[i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(RIS / f"giorni_avanti_{vn}.csv.gz", index=False)
    log(f"[regole] {time.time() - t0:.0f}s")
    # ---------------- esame (famiglia della 257 e 258 nel conto) e quattro punti
    nuove, cand = {}, {}
    for v in ("A", "B", "C", "D"):
        f = pd.read_csv(m7.RIS / f"giorni_G1_{v}.csv.gz")
        Eall = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
        wk = Eall[7::7] / Eall[:-7:7] - 1
        nuove[f"257 G1 {v}"] = pd.Series(wk, index=(giorni[0] + 7 * np.arange(len(wk))).astype(np.int64))
    for vn, (mv, rg, wk, lun) in serie.items():
        n_ = f"271 G1 {vn}"
        nuove[n_] = pd.Series(wk, index=lun.astype(np.int64))
        cand[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(mv["rendimento_composto"]), "per_anno": mv["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m7.conv))
    tabella = []
    b = base_av[0]
    for vn, (mv, rg, wk, lun) in serie.items():
        diff = pd.Series(wk - base_av[2])
        neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
        sdv = diff.std(ddof=1)
        tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
        iv = ex["candidate"][f"271 G1 {vn}"]["in_vigore"]
        p1 = bool(mv["sharpe_365"] >= b["sharpe_365"] + 0.10 and mv["rendimento_composto"] > b["rendimento_composto"])
        p2 = bool(mv["discesa_con_chiusure_orarie"] >= b["discesa_con_chiusure_orarie"] - 1e-12)
        p3 = bool(all(x > 0 for x in mv["per_anno_composto"].values()))
        p4 = bool(iv["esito"] == "PROMETTENTE")
        esito = "promettente" if (p1 and p2 and p3 and p4) else "non promettente"
        riga = {"variante": vn, "p1": p1, "p2": p2, "p3": p3, "p4": p4, "esito": esito, "composto": mv["rendimento_composto"], "composto_senza_regola": b["rendimento_composto"],
                "sharpe": mv["sharpe_365"], "sharpe_senza_regola": b["sharpe_365"], "discesa": mv["discesa_con_chiusure_orarie"], "discesa_senza_regola": b["discesa_con_chiusure_orarie"],
                "per_anno": mv["per_anno_composto"], "per_anno_senza_regola": b["per_anno_composto"], "chiusure": mv["chiusure"], "stop_conto_vero": mv["stop_scatti"],
                "esame_probabilita": iv["probabilita"], "esame_t": iv["t"], "esame_esito": iv["esito"], "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt}
        tabella.append(riga)
        prove.registra(ID, f"G1_{vn}", {"modello": vn[0], "K": int(vn[3:]) / 10000, "periodo": "2022-01-01..2024-12-29", "m": m7.MM}, "giornaliera con candele a 1 ora (motore pieno)", mv["giorni"],
                       riga, esito, seme=SEME, commit=cm)
    (RIS / "tabella.json").write_text(json.dumps({"previsione": previsione, "tabella": tabella, "controlli": par, "base_in_avanti": base_av[0]}, indent=1, default=m7.conv))
    for r in tabella:
        log(f"G1_{r['variante']:9s} {r['esito']:16s} comp {r['composto']:+.2f}/{r['composto_senza_regola']:+.2f} sharpe {r['sharpe']:.2f}/{r['sharpe_senza_regola']:.2f} disc {r['discesa']:.3f}/{r['discesa_senza_regola']:.3f} "
            f"punti {int(r['p1'])}{int(r['p2'])}{int(r['p3'])}{int(r['p4'])} chiusure {r['chiusure']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
