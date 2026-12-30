"""Quando perde F5 (30 dicembre 2026, il proprietario: «cerca subito strategie che guadagnano quando F5 perde»). Solo **circostanze**, sul 2021-2024: da che lato viene la perdita e com'era il mercato
nelle settimane perse, contro le altre. Nessuna strategia nuova calcolata qui: serve a dire allo scout in che mercato deve guadagnare la compagna. F5 è la base (regola delle compagne, 15 dicembre 2026).
Uso: python3 -W ignore -m research.insieme.quando_perde_f5"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent


def main():
    from research.programma6 import sesta as se
    from research.programma7 import duecentocinquantasettesima as c257
    cx = c257.contesto()
    ps, W = cx["ps"], cx["W5"] * 1.5
    lun, R, F = ps["lunedi"], np.nan_to_num(ps["R"]), np.nan_to_num(ps["F"])
    ok = np.flatnonzero(lun >= se.INIZIO)[:208]
    pan, sim = cx["pan"], cx["simboli"]
    C, t0 = np.asarray(pan["close"], float), pan["t0"]
    jb = sim.index("BTCUSDT")
    righe = []
    for k in ok:
        w, r, U = W[k], R[k], ps["U"][k]
        g = int(lun[k] - t0)
        u = np.flatnonzero(U)
        d = np.diff(np.log(C[g - 1:g + 7, jb]))
        prima = C[g - 1, u] / C[g - 8, u] - 1
        su, giu = np.flatnonzero(w > 0), np.flatnonzero(w < 0)
        righe.append({"lunedi": int(lun[k]), "f5": float(w @ r - w @ F[k]), "comprate": float(w[su] @ r[su]), "vendute": float(w[giu] @ r[giu]), "funding": float(-(w @ F[k])),
                      "bitcoin": float(r[jb]), "altre_mediana": float(np.median(r[u])), "dispersione": float(np.std(r[u])), "vol_btc": float(np.std(d) * np.sqrt(365)),
                      "salite": float((r[u] > 0).mean()), "bitcoin_4_settimane_prima": float(C[g - 1, jb] / C[g - 29, jb] - 1), "altre_settimana_prima": float(np.nanmedian(prima)),
                      "tre_vendute_peggiori": float(np.sort(w[giu] * r[giu])[:3].sum()), "tre_comprate_peggiori": float(np.sort(w[su] * r[su])[:3].sum())})
    t = pd.DataFrame(righe).set_index("lunedi")
    t["gruppo"] = np.where(t.f5 < -0.05, "perde oltre 5%", np.where(t.f5 < 0, "perde meno di 5%", "guadagna"))
    m = t.groupby("gruppo").mean().round(4)
    m.insert(0, "settimane", t.groupby("gruppo").size())
    neg = t[t.f5 < -0.05]
    chi = {"perdita_piu_dalle_vendute": int((neg.vendute < neg.comprate).sum()), "perdita_piu_dalle_comprate": int((neg.vendute >= neg.comprate).sum()),
           "bitcoin_su": int((neg.bitcoin > 0).sum()), "bitcoin_giu": int((neg.bitcoin <= 0).sum()), "altre_su": int((neg.altre_mediana > 0).sum()), "altre_giu": int((neg.altre_mediana <= 0).sum()),
           "altre_meglio_del_bitcoin": int((neg.altre_mediana > neg.bitcoin).sum())}
    tutte = {"altre_meglio_del_bitcoin_nelle_altre_settimane": round(float((t[t.f5 >= -0.05].altre_mediana > t[t.f5 >= -0.05].bitcoin).mean()), 2)}
    casi = {}
    for nome, sel in (("vendute", neg[neg.vendute < neg.comprate]), ("comprate", neg[neg.vendute >= neg.comprate])):
        casi[nome] = sel.drop(columns="gruppo").mean().round(4).to_dict() | {"settimane": len(sel)}
    corr = t.drop(columns="gruppo").corr()["f5"].round(2).to_dict()
    ann = t.groupby([pd.to_datetime(t.index * 86400, unit="s").year, "gruppo"]).size().unstack().fillna(0).astype(int)
    (QUI / "quando_perde_f5.json").write_text(json.dumps({"medie_per_gruppo": m.to_dict("index"), "settimane_oltre_5": chi | tutte, "due_modi_di_perdere": casi, "correlazione_con_f5": corr}, indent=1, ensure_ascii=False) + "\n")
    print(m.T.to_string()); print(chi, tutte); print(pd.DataFrame(casi).to_string()); print(corr); print(ann.to_string())


if __name__ == "__main__":
    main()
