"""Prova 338, solo CONTEGGI per scrivere le regole (METODO_PROVE punto 2): quante monete tengono F5 e F5 con la tendenza, e quante se ne possono
rimpiazzare. Nessun rendimento, nessun prezzo dopo il lunedì. Uso: python3 -W ignore -m research.miglioramenti.misure_f5.conta_338"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import sesta as se
from research.programma7 import duecentocinquantasettesima as c257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import pannello_pieno
from research.src import vault

orig = vault.pannello_sviluppo
vault.pannello_sviluppo = lambda: pannello_pieno.riempi(orig())


def main():
    cx = c257.contesto()
    pan, ps, W = cx["pan"], cx["ps"], cx["W5"]
    lun = ps["lunedi"] - pan["t0"]
    from research.programma6 import ottava as ot
    sig = ot.sigma_30(pan, lun)
    S = se.funding_7(pan, lun)
    T = d278.tendenze278(pan, lun)["T1"]
    WT = d275.pesi_sm(W, sig, T, "s")[0]
    r0 = int(np.flatnonzero(ps["lunedi"] >= se.INIZIO)[0])
    righe = []
    for k in range(r0, r0 + 208):
        r = {"anno": pd.Timestamp(int(ps["lunedi"][k]) * 86400, unit="s").year}
        u = ps["U"][k] & np.isfinite(sig[k]) & np.isfinite(S[k])
        med = np.median(S[k][u])
        for lato, v in (("vend", -1), ("comp", 1)):
            f5 = np.sign(W[k]) == v
            resta = np.sign(WT[k]) == v
            # senza tendenza a favore nel modo «s»: resta chi non è contro (T*v >= 0), salvo la regola dei 5
            tieni = f5 & (T[k] * v >= 0)
            cand = u & (W[k] == 0) & (T[k] * v > 0) & ((S[k] < med) if v > 0 else (S[k] > med))
            manca = int(f5.sum() - tieni.sum())
            agg = min(manca, int(cand.sum()))
            tot = int(tieni.sum()) + agg
            r |= {f"{lato}_F5": int(f5.sum()), f"{lato}_F5T": int(resta.sum()), f"{lato}_restano": int(tieni.sum()), f"{lato}_aggiunte": agg,
                  f"{lato}_nuovo": tot, f"{lato}_pieno": int(agg == manca), f"{lato}_regola5_F5T": int(tieni.sum() < 5 and f5.sum() >= 5),
                  f"{lato}_recuperate": int(tieni.sum() < 5 and f5.sum() >= 5 and tot >= 5), f"{lato}_ancora_regola5": int(tot < 5 and f5.sum() >= 5),
                  f"{lato}_max_F5T": float(np.abs(WT[k][resta]).max() * 150) if resta.any() else 0.0}
        v = W[k] < 0
        contro = v & (T[k] > 0)
        r["quota_contro"] = float(np.abs(W[k][contro]).sum() / np.abs(W[k][v]).sum()) if v.any() else 0.0
        r["contro"] = int(contro.sum())
        r["btc_eth_nei_lati"] = int(any(W[k][list(pan["simboli"]).index(x)] != 0 for x in ("BTCUSDT", "ETHUSDT")))
        righe.append(r)
    t = pd.DataFrame(righe)
    out = {}
    for a, g in list(t.groupby("anno")) + [("tutti", t)]:
        o = {"settimane": len(g)}
        for lato in ("vend", "comp"):
            x = lambda n: g[f"{lato}_{n}"]
            o[lato] = {"F5_mediana": float(x("F5").median()), "F5T_mediana": float(x("F5T").median()), "F5T_min": int(x("F5T").min()),
                       "restano_mediana": float(x("restano").median()), "nuovo_mediana": float(x("nuovo").median()), "aggiunte_mediana": float(x("aggiunte").median()),
                       "settimane_con_aggiunte": int((x("aggiunte") > 0).sum()), "monete_settimana_aggiunte": int(x("aggiunte").sum()),
                       "settimane_rimpiazzo_pieno": int(x("pieno").sum()), "settimane_regola_dei_5": int(x("regola5_F5T").sum()),
                       "settimane_regola_5_recuperate": int(x("recuperate").sum()), "settimane_sotto_5_anche_col_rimpiazzo": int(x("ancora_regola5").sum()),
                       "F5T_peso_massimo_per_moneta_%capitale_mediana": round(float(x("max_F5T").median()), 1)}
        out[str(a)] = o
    for a, g in list(t.groupby("anno")) + [("tutti", t)]:
        sp = g[g.vend_regola5_F5T == 1]
        out[str(a)]["lato_venduto_contro"] = {"settimane_con_almeno_una": int((g.contro > 0).sum()), "monete_settimana": int(g.contro.sum()),
            "quota_media_del_lato": round(float(g.quota_contro.mean()), 2), "quota_media_nelle_settimane_regola_5": round(float(sp.quota_contro.mean()), 2),
            "settimane_con_btc_o_eth_in_un_lato": int(g.btc_eth_nei_lati.sum())}
    Path(__file__).with_name("conta_338.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    for a, o in out.items():
        for lato in ("vend", "comp"):
            print(a, lato, o["settimane"], *o[lato].values())
    for a, o in out.items():
        print(a, {l: (o[l]["settimane_regola_5_recuperate"], o[l]["settimane_sotto_5_anche_col_rimpiazzo"]) for l in ("vend", "comp")}, o["lato_venduto_contro"])


if __name__ == "__main__":
    main()
