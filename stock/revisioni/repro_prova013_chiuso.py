"""Revisione del 17 dicembre 2026: rifà la prova 13 (serie_1 · netto) sul 2016-2026 con il codice della prova (sola lettura) e misura
giorni saltati, universo, gambe, costi, concentrazione, titoli, prestito. Non scrive nulla fuori da stock/revisioni/.
Uso: python3 -m stock.revisioni.repro_prova013_chiuso   (oppure con il percorso del file)"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
sys.path.insert(0, str(RADICE))
from stock.ricerca import chiuso_gruppo1 as cg  # noqa: E402

cg.attiva()   # la prova 13 è già aperta in aperture.json: niente segna_apertura qui
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_013 import prova as p13  # noqa: E402

OUT = RADICE / "stock/revisioni/repro_prova013_chiuso_esito.json"
INI = pd.Timestamp("2025-01-02")


def sh(x):
    x = pd.Series(x).dropna()
    return float(x.mean() / x.std(ddof=1) * math.sqrt(252)) if len(x) > 2 else float("nan")


def main():
    es = {}
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    s, saltati = p13.serie_notte(tassi, notte, elig, scambi)
    x = s["netto"]
    salvata = pd.read_csv(p13.RIS / "chiuso_2025_2026_serie.csv", index_col=0, parse_dates=True)["serie"]
    c = x[x.index >= INI]
    es["riproduzione_chiuso"] = {"giorni": len(c), "scarto_max": float((c.reindex(salvata.index) - salvata).abs().max()),
                                 "sharpe": sh(c - cg.contanti(c.index) * 0), "sharpe_oltre_contanti_come_cg": cg.misura_serie(c, "E")}
    vecchia = pd.read_csv(p13.RIS / "serie_1.csv", index_col=0, parse_dates=True)["netto"]
    com = vecchia.index.intersection(x.index)
    d = (x.reindex(com) - vecchia.reindex(com)).abs()
    es["sviluppo_rifatto_con_dati_nuovi"] = {"giorni_in_comune": len(com), "giorni_salvati": len(vecchia), "scarto_max": float(d.max()),
                                            "giorni_sopra_1e-6": int((d > 1e-6).sum()), "corr": float(np.corrcoef(x.reindex(com), vecchia.reindex(com))[0, 1]),
                                            "sharpe_salvata": sh(vecchia), "sharpe_rifatta": sh(x.reindex(com))}
    # giorni saltati per anno (stessa regola di serie_notte)
    ok = (el & ~np.isnan(sg)).sum(1)
    salt = pd.Series(ok[:-1] < 100, index=cal[1:])
    es["saltati"] = {"totale": int(saltati), "per_anno": {int(k): int(v) for k, v in salt.groupby(salt.index.year).sum().items()},
                     "primo_giorno_con_serie": str(x.index[0].date()),
                     "ammessi_con_segnale_2025_2026": pd.Series(ok, index=cal)[cal >= INI].describe()[["min", "50%", "max"]].round(0).to_dict()}
    # gambe, salti, titoli
    nt = notte.to_numpy(); col = np.array(notte.columns)
    lung = np.zeros(len(cal)); cor = np.zeros(len(cal)); manca = 0; estremi = []
    contrib = {}
    pos_l, pos_c = [], []
    for i in range(len(cal) - 1):
        okk = el[i] & ~np.isnan(sg[i])
        if okk.sum() < 100:
            continue
        idx = np.flatnonzero(okk); sv = sg[i][idx]
        L = idx[np.argsort(-sv, kind="stable")[:50]]; C = idx[np.argsort(sv, kind="stable")[:50]]
        nl, nc = nt[i + 1][L], nt[i + 1][C]
        if cal[i + 1] >= INI:
            manca += int(np.isnan(nl).sum() + np.isnan(nc).sum())
            for j, v in zip(L, nl):
                if np.isfinite(v):
                    contrib[col[j]] = contrib.get(col[j], 0.0) + 0.01 * v
                    if abs(v) > 0.2:
                        estremi.append((str(cal[i + 1].date()), col[j], "lungo", round(float(v), 3)))
            for j, v in zip(C, nc):
                if np.isfinite(v):
                    contrib[col[j]] = contrib.get(col[j], 0.0) - 0.01 * v
                    if abs(v) > 0.2:
                        estremi.append((str(cal[i + 1].date()), col[j], "corto", round(float(v), 3)))
            pos_l += list(col[L]); pos_c += list(col[C])
        lung[i + 1] = 0.01 * np.nansum(nl); cor[i + 1] = -0.01 * np.nansum(nc)
    gl = pd.Series(lung, index=cal); gc = pd.Series(cor, index=cal)
    for nome, a, b in (("sviluppo", "2016-11-28", "2024-12-31"), ("chiuso", "2025-01-02", "2026-12-11")):
        m = (cal >= a) & (cal <= b)
        es.setdefault("gambe", {})[nome] = {"lungo_annuo": float(gl[m].mean() * 252), "corto_annuo": float(gc[m].mean() * 252),
                                            "lungo_sd_g": float(gl[m].std()), "corto_sd_g": float(gc[m].std()),
                                            "lordo_annuo": float(s["lordo"][(s["lordo"].index >= a) & (s["lordo"].index <= b)].mean() * 252),
                                            "lordo_sd_g": float(s["lordo"][(s["lordo"].index >= a) & (s["lordo"].index <= b)].std()),
                                            "corr_gambe": float(np.corrcoef(gl[m], gc[m])[0, 1])}
    es["uscite_senza_apertura_chiuso"] = manca
    es["notti_oltre_20pct_tenute_chiuso"] = {"n": len(estremi), "primi_20": sorted(estremi, key=lambda t: -abs(t[3]))[:20]}
    cs = pd.Series(contrib).sort_values()
    es["contributo_titoli_chiuso"] = {"somma": float(cs.sum()), "migliori_10": cs.tail(10).round(4).to_dict(), "peggiori_10": cs.head(10).round(4).to_dict(),
                                      "quota_10_migliori": float(cs.tail(10).sum() / cs.sum())}
    # concentrazione
    es["concentrazione_chiuso"] = {"somma": float(c.sum()), "5_giorni_migliori": float(c.nlargest(5).sum()),
                                   "3_mesi_migliori": float(c.groupby(c.index.to_period("M")).sum().nlargest(3).sum()),
                                   "sharpe_senza_5_migliori": sh(c.drop(c.nlargest(5).index))}
    # costi: tasse = lordo - SEC - prestito; costo d'asta uniforme c per lato -> netto = tasse - 2c (100 titoli x 0,01 x (entrata + uscita))
    t = s["tasse"]
    sens = {}
    for bp in (0, 0.5, 1, 1.5, 2, 2.5, 3, 3.4, 4, 5):
        n2 = t - 2 * bp / 1e4
        sens[str(bp)] = {"chiuso_sharpe": sh(n2[n2.index >= INI]), "chiuso_annuo_semplice": float(n2[n2.index >= INI].mean() * 252),
                         "sviluppo_sharpe": sh(n2[n2.index < INI]), "sviluppo_annuo_semplice": float(n2[n2.index < INI].mean() * 252)}
    es["costo_per_lato_uniforme_bp"] = sens
    es["costo_medio_giorno_netto_bp"] = float((s["lordo"] - x)[x.index >= INI].mean() * 1e4)
    # per anno
    es["sharpe_per_anno"] = {int(a): round(sh(g), 2) for a, g in x.groupby(x.index.year)}
    es["sd_giornaliera_per_anno"] = {int(a): round(float(g.std()), 4) for a, g in x.groupby(x.index.year)}
    # prestito ed elenco di oggi
    tit = dc.elenco_titoli().set_index("simbolo")
    pc = pd.Series(pos_c)
    st = tit.reindex(pc)
    es["corti_chiuso_elenco_di_oggi"] = {"posizioni": len(pc), "titoli": int(pc.nunique()),
                                         "quota_vendibile_scoperto": float((st["vendibile_scoperto"].astype(str) == "True").mean()),
                                         "quota_facile_prestito": float((st["facile_prestito"].astype(str) == "True").mean()),
                                         "quota_attivi": float((st["stato"] == "active").mean())}
    u = dc.universo_mensile(500)
    u["anno"] = u["mese"].dt.year
    u["attivo"] = tit["stato"].reindex(u["simbolo"]).to_numpy() == "active"
    es["universo_quota_attivi_oggi_per_anno"] = {int(a): round(float(g["attivo"].mean()), 3) for a, g in u.groupby("anno")}
    es["universo_titoli_per_mese_chiuso"] = u[u["mese"] >= INI].groupby("mese").size().describe()[["min", "max"]].to_dict()
    OUT.write_text(json.dumps(es, indent=1, default=str), encoding="utf-8")
    print(json.dumps({k: es[k] for k in ("riproduzione_chiuso", "saltati", "gambe")}, default=str)[:3000])


if __name__ == "__main__":
    main()
