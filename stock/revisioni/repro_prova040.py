"""Riproduzione indipendente della prova 40 (revisore delle azioni, 13 dicembre 2026). Non scrive nulla fuori da stock/revisioni/.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.revisioni.repro_prova040  (scrive repro_prova040_esito.json, a schermo poche righe).
Il segnale è riscritto da zero (non importa prova_036): voti del premio della varianza R=5..21, media, ritardo di 2 giorni."""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto

R = Path(__file__).resolve().parents[1] / "ricerca"
D = R / "dati"
OUT = Path(__file__).with_name("repro_prova040_esito.json")
INI, FIN = pd.Timestamp("2008-01-02"), pd.Timestamp("2024-12-31")
LATO, SEC = 0.0002, 0.0000206


def leggi(nome, col):
    d = pd.read_csv(D / nome, index_col=0, parse_dates=True)
    d = d[d.index <= FIN]
    return d[col].astype(float)


def controllo_dati(s, nome, rif_idx):
    s_p = s[(s.index >= INI)]
    r = s_p.pct_change()
    return {"nome": nome, "righe": int(len(s_p)), "duplicati": int(s.index.duplicated().sum()), "ordinato": bool(s.index.is_monotonic_increasing),
            "nan_nel_periodo": int(s_p.isna().sum()), "giorni_spy_mancanti": int(len(rif_idx.difference(s_p.index))),
            "giorni_in_piu_di_spy": [str(x.date()) for x in s_p.index.difference(rif_idx)][:10],
            "n_giorni_in_piu": int(len(s_p.index.difference(rif_idx))),
            "rend_max": float(r.max()), "rend_min": float(r.min()), "data_max": str(r.idxmax().date()), "data_min": str(r.idxmin().date()),
            "giorni_|r|>10%": int((r.abs() > 0.10).sum()), "prezzi_non_positivi": int((s_p <= 0).sum())}


def segnale(spy, vix, rs=range(5, 22)):
    lr = np.log(spy).diff()
    v = {}
    for k in rs:
        p = (vix / 100) ** 2 - (lr ** 2).rolling(k).mean() * 252
        v[k] = (p > 0).astype(float).where(p.notna())
    V = pd.DataFrame(v)
    return V.mean(axis=1).where(V.notna().all(axis=1))


def netto(w, rs, rx, lato_s=LATO, lato_x=LATO, deriva=False):
    lordo = w * rs + (1 - w) * rx
    dv = (w.shift(-1) - w).fillna(0.0)
    c = lato_s * dv.abs() + lato_x * dv.abs() + SEC * dv.abs()
    if deriva:   # ribilancio a fine giorno per tornare al peso: valore scambiato = |w(1+rs)/(1+lordo) - w| per lato
        dr = (w * (1 + rs) / (1 + lordo) - w).abs().fillna(0.0)
        c = c + (lato_s + lato_x + SEC) * dr
    return lordo - c


def mis(x, spyr):
    e = es.esame(x, spyr)
    return {"sharpe": e["misure"]["sharpe"], "annuo_composto": e["misure"]["annuo_composto"], "dd": e["misure"]["discesa_max"],
            "t_robusto": e["in_vigore"]["t_robusto"], "giorni_eff": e["in_vigore"]["giorni_efficaci"], "rapporto": e["in_vigore"]["rapporto"],
            "anni_neg": e["esame"]["anni_non_positivi"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "asim": e["misure"]["asimmetria"], "curt": e["misure"]["curtosi"], "giorni": e["misure"]["giorni"]}


def main():
    spy = leggi("SPY.csv", "Adj Close")
    vix = leggi("p34_yahoo_VIX.csv", "Close")
    fondi = {s: leggi(f"p28_yahoo_{s}.csv", "AdjClose") for s in ("IEF", "TLT", "GLD")}
    idx = spy.index
    per = idx[(idx >= INI) & (idx <= FIN)]
    out = {"dati": [controllo_dati(spy, "SPY", per), controllo_dati(vix, "VIX", per)] + [controllo_dati(s, k, per) for k, s in fondi.items()]}
    vixr = vix.reindex(idx)
    out["vix_nan_su_giorni_spy_2007_2024"] = int(vixr[(idx >= "2007-10-01")].isna().sum())
    rs = spy.pct_change()
    rx = {k: s.pct_change().reindex(idx) for k, s in fondi.items()}
    # rendimento del fondo calcolato sui soli giorni dello SPY (se il fondo avesse giorni in più, differirebbe)
    rx_sui_giorni_spy = {k: s.reindex(idx).pct_change() for k, s in fondi.items()}
    out["diff_rend_fondi_giorni_spy"] = {k: float((rx[k] - rx_sui_giorni_spy[k])[per].abs().max()) for k in fondi}
    rx["IEF_GLD"] = (rx["IEF"] + rx["GLD"]) / 2
    sig = segnale(spy, vixr)
    w = sig.shift(2)
    spyr = rs[per]
    ser = pd.read_csv(R / "prova_040" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)
    nomi = {"X1_IEF": "IEF", "X2_TLT": "TLT", "X3_GLD": "GLD", "X4_meta_IEF_meta_GLD": "IEF_GLD"}
    ris = json.loads((R / "prova_040" / "risultati" / "risultati.json").read_text())
    rif = {}
    for n, k in nomi.items():
        x = netto(w, rs, rx[k])[per]
        m = mis(x, spyr)
        rif[n] = {"diff_max_serie": float((x - ser[n].reindex(per)).abs().max()), "sharpe_mio": m["sharpe"], "sharpe_prova": ris["varianti"][n]["sharpe"],
                  "t_mio": m["t_robusto"], "anni_neg": m["anni_neg"], "p_spy": m["p_spy"], "rapporto_giorni_eff": m["rapporto"], "dd": m["dd"],
                  "annuo": m["annuo_composto"]}
    out["riproduzione"] = rif
    x2 = netto(w, rs, rx["TLT"])[per]
    x36 = (w * rs - (LATO * (w.shift(-1) - w).fillna(0).abs() + SEC * (-(w.shift(-1) - w).fillna(0)).clip(lower=0)))[per]
    out["sharpe_36_mio"] = es.sharpe(x36)
    # sguardo nel futuro: con ritardo 1 (vietato: VIX alle 16:15) e con ritardo 3 (un giorno in più di prudenza)
    out["ritardi"] = {}
    for lag in (1, 2, 3, 4):
        wl = sig.shift(lag)
        out["ritardi"][lag] = {n: es.sharpe(netto(wl, rs, rx[k])[per]) for n, k in nomi.items()}
    # costi: 0,05% sul lato del fondo X (README: «0,05% sulle altre»), 0,05% su entrambi, 0 (asta), deriva dei pesi
    out["costi"] = {}
    for nome, kw in {"X_0,05%": dict(lato_x=0.0005), "entrambi_0,05%": dict(lato_s=0.0005, lato_x=0.0005), "asta_0": dict(lato_s=0.0, lato_x=0.0),
                     "README_piu_deriva": dict(lato_x=0.0005, deriva=True), "doppio_0,10%": dict(lato_s=0.001, lato_x=0.001, deriva=True)}.items():
        out["costi"][nome] = {n: {"sharpe": es.sharpe(netto(w, rs, rx[k], **kw)[per]), "anni_neg": mis(netto(w, rs, rx[k], **kw)[per], spyr)["anni_neg"]} for n, k in nomi.items()}
    # sensibilità della finestra R (parametro ereditato): ±10% e ±20% sugli estremi
    out["finestre"] = {}
    for nome, rr in {"5-21": range(5, 22), "4-17 (-20%)": range(4, 18), "5-19 (-10%)": range(5, 20), "6-23 (+10%)": range(6, 24), "6-25 (+20%)": range(6, 26)}.items():
        ww = segnale(spy, vixr, rr).shift(2)
        out["finestre"][nome] = {n: es.sharpe(netto(ww, rs, rx[k])[per]) for n, k in nomi.items()}
    # dipendenza dal periodo dei titoli di Stato: sotto-periodi, X2 contro la 36, e TLT da solo
    sotto = {"2008-2012": ("2008", "2012"), "2013-2017": ("2013", "2017"), "2018-2024": ("2018", "2024"), "2009-2024 (senza 2008)": ("2009", "2024"),
             "2008-2021 (mercato dei titoli in rialzo)": ("2008", "2021"), "2022-2024 (tassi in salita)": ("2022", "2024")}
    tlt = rx["TLT"][per]
    out["sotto_periodi"] = {}
    for nome, (a, b) in sotto.items():
        s = slice(a, b)
        out["sotto_periodi"][nome] = {"X2": es.sharpe(x2[s]), "X1": es.sharpe(netto(w, rs, rx["IEF"])[per][s]), "36": es.sharpe(x36[s]),
                                      "SPY": es.sharpe(spyr[s]), "TLT": es.sharpe(tlt[s]),
                                      "X2_meno_36_pp_anno": float((x2[s] - x36[s]).mean() * 252 * 100)}
    # scomposizione: contributo del fondo = (1-w)*r_TLT; tempismo = media((1-w)*r) - media(1-w)*media(r)
    q = (1 - w[per])
    contr = q * tlt
    out["scomposizione_TLT"] = {"contributo_pp_anno": float(contr.mean() * 252 * 100), "peso_medio_fuori": float(q.mean()),
                                "senza_tempismo_pp_anno": float(q.mean() * tlt.mean() * 252 * 100),
                                "tempismo_pp_anno": float((contr.mean() - q.mean() * tlt.mean()) * 252 * 100),
                                "contributo_per_anno_pp": {int(a): float(v * 100) for a, v in contr.groupby(contr.index.year).sum().items()},
                                "corr_peso_fuori_rTLT": float(np.corrcoef(q, tlt)[0, 1]),
                                "rTLT_medio_quando_fuori>0,5_pp_anno": float(tlt[q > 0.5].mean() * 252 * 100),
                                "rTLT_medio_quando_dentro_pieno_pp_anno": float(tlt[q == 0].mean() * 252 * 100),
                                "giorni_fuori>0,5": int((q > 0.5).sum()), "giorni_dentro_pieno": int((q == 0).sum())}
    # placebo: stesso peso fuori medio ma tempismo casuale (blocchi di 21 giorni rimescolati), 500 volte
    rng = np.random.default_rng(0)
    qa = q.to_numpy()
    nb = len(qa) // 21
    sh = []
    for _ in range(500):
        perm = rng.permutation(nb)
        qq = np.concatenate([qa[i * 21:(i + 1) * 21] for i in perm] + [qa[nb * 21:]])
        y = (1 - qq) * spyr.to_numpy() + qq * tlt.to_numpy()
        sh.append(es.sharpe(pd.Series(y)))
    out["placebo_tempismo_casuale_X2_lordo"] = {"sharpe_lordo_vero": es.sharpe(((1 - q) * spyr + q * tlt)), "media": float(np.mean(sh)),
                                               "p95": float(np.percentile(sh, 95)), "quota_sopra_vero": float(np.mean(np.array(sh) >= es.sharpe(((1 - q) * spyr + q * tlt))))}
    # concentrazione: 5 giorni migliori e 3 mesi migliori sul guadagno totale (somma dei rendimenti)
    tot = x2.sum()
    mesi = x2.groupby([x2.index.year, x2.index.month]).sum()
    out["concentrazione_X2"] = {"quota_5_giorni": float(x2.nlargest(5).sum() / tot), "quota_3_mesi": float(mesi.nlargest(3).sum() / tot),
                                "senza_5_giorni_sharpe": es.sharpe(x2.drop(x2.nlargest(5).index))}
    # sconto: N=33 (41 ha 5 varianti) e V con 41/42
    sh34 = [m["sharpe"] for m in json.loads((R / "prova_034/risultati/risultati.json").read_text())["varianti"].values()]
    sh36 = [m["sharpe"] for m in json.loads((R / "prova_036/risultati/risultati.json").read_text())["varianti"].values()]
    sh41 = [m["sharpe"] for m in json.loads((R / "prova_041/risultati/risultati.json").read_text())["varianti"].values()]
    sh42 = [m["sharpe"] for m in json.loads((R / "prova_042/risultati/risultati.json").read_text())["varianti"].values()]
    sh40 = [rif[n]["sharpe_mio"] for n in nomi]
    m2 = mis(x2, spyr)
    ge_tetto = min(m2["giorni_eff"], m2["giorni"])
    out["sconto_X2"] = {}
    for nome, (V, N, g) in {"prova N=32 V24": (sh34 + sh36 + sh40, 32, m2["giorni_eff"]), "N=33 V33": (sh34 + sh36 + sh40 + sh41 + sh42, 33, m2["giorni_eff"]),
                            "N=33 V33 giorni col tetto": (sh34 + sh36 + sh40 + sh41 + sh42, 33, ge_tetto),
                            "N=135 (anche le 102 della 28) V33": (sh34 + sh36 + sh40 + sh41 + sh42, 135, ge_tetto)}.items():
        out["sconto_X2"][nome] = conto.sharpe_corretto(m2["sharpe"], g, m2["asim"], m2["curt"], V, N)
    out["X2_giorni_eff_e_tetto"] = [m2["giorni_eff"], m2["giorni"], m2["rapporto"]]
    out["X2_t_col_tetto"] = m2["sharpe"] * math.sqrt(ge_tetto / 252)
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for n, v in rif.items():
        print(n, "diff", f"{v['diff_max_serie']:.2e}", "Sharpe", round(v["sharpe_mio"], 4), round(v["sharpe_prova"], 4))
    print("ritardi", {k: round(v["X2_TLT"], 3) for k, v in out["ritardi"].items()})
    print("sconto", {k: round(v, 3) for k, v in out["sconto_X2"].items()})


if __name__ == "__main__":
    main()
