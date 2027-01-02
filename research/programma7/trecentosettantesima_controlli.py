"""Prova 370, controlli: anni 2018-2020 a pronti (informa), conteggi in altre letture (solo conteggi) e conto rifatto in modo indipendente."""
import json

import numpy as np
import pandas as pd

from research.programma7 import trecentosettantesima as p
from research.src import lettori

OUT = p.QUI / "programma7" / "risultati_trecentosettantesima"


def a_pronti():
    pan = lettori.pronti_2018_2020()   # senza massimi e minimi: i prezzi peggiori qui non si guardano
    m = p.Mercato({**pan, "high": np.fmax(pan["open"], pan["close"]), "low": np.fmin(pan["open"], pan["close"])})
    m.spesa[:] = 0.0015
    fine, ultimo_l = p.g("2020-12-27"), p.g("2020-12-21")
    lun = [x for x in range(p.g("2018-01-01"), ultimo_l + 1, 7) if x - m.t0 >= 70]
    segni = {x: p.segnale(m, x) for x in lun}
    primo = next(x for x in lun if len(segni[x]["ammesse"]) + 1 >= 20)
    lun = [x for x in lun if x >= primo]
    out = {"primo_lunedi": str(pd.Timestamp(primo * 86400, unit="s").date())}
    for v in p.VERSIONI:
        w = p.pesi_da_liste(m, {x: segni[x]["C" if v == "C" else "A"] for x in lun}, v, lun)
        gi, ops, _ = p.conto(m, w, primo, fine, operazioni=True)
        sett = p.settimane(gi, primo, ultimo_l + 7)
        sett.rename_axis("settimana").rename("netto").to_csv(OUT / f"pronti_2018_2020_{v}.csv")
        anni = p.per_anno(gi, ops)
        out[v] = {"composto": p.misure(gi, sett)["composto"], "somma": float(gi.netto.sum()), "discesa": p.discesa(gi.netto), "operazioni": len(ops),
                  "per_anno": {a: {k: x[k] for k in ("netto", "comprate", "copertura", "spese")} for a, x in anni.items()}}
    return out


def conteggi(m):
    """Solo conteggi: la versione A in quattro letture, per capire lo scarto dai casi scritti nelle regole."""
    out = {}
    for nome, prima70, fino_dom, con_btc in (("come_chiuso", True, False, False), ("70_dopo_le_100", False, False, False),
                                             ("universo_fino_alla_domenica", True, True, False), ("70_dopo_con_btc", False, False, True)):
        anni = {}
        for lun in range(p.PRIMO_L, p.ULTIMO_L, 7):
            i = lun - m.t0
            ok70 = m.vivo[i - 70:i].all(0)
            a, b = (i - 30, i) if fino_dom else (i - 37, i - 7)
            ok = ok70 if prima70 else m.vivo[a:b].all(0)
            idx = np.flatnonzero(ok)
            med = np.median(m.V[a:b][:, idx], 0)
            uni = [j for j in idx[np.argsort(-med, kind="stable")][:100] if ok70[j]]
            s = np.array([m.V[i - 7 * (k + 1):i - 7 * k][:, uni].sum(0) for k in range(10)])
            n = int(sum(1 for j, z in zip(uni, s[0] > s[1:].max(0)) if z and (con_btc or j != m.btc)))
            y = anni.setdefault(pd.Timestamp(lun * 86400, unit="s").year, [0, 0, 0])
            y[0] += n >= 5
            y[1] += n
            y[2] += n if n >= 5 else 0
        out[nome] = anni
    return out


def indipendente(m):
    """La versione A rifatta per settimane, senza motore: 50% diviso le scelte, Bitcoin venduto, niente passi né minimi, ritocco come cambio di peso."""
    pan = lettori.giornaliere()
    prima, tot = {}, []
    for lun in range(p.PRIMO_L, p.ULTIMO_L + 1, 7):
        i = lun - m.t0
        c = p.segnale(m, lun)["A"] if lun < p.ULTIMO_L else []
        w = {j: 0.5 / len(c) for j in c}
        if c:
            w[m.btc] = -0.5
        spese = sum(abs(w.get(j, 0) - prima.get(j, 0)) * m.spesa[j] for j in set(w) | set(prima))
        r, prima = -spese, {}
        if lun < p.ULTIMO_L:
            for j, x in w.items():
                vivi = np.flatnonzero(m.vivo[i:i + 7, j])
                fine = m.O[i + 7, j] if m.vivo[i + 7, j] else m.C[i + vivi[-1], j]
                fond = float(np.nansum(np.where(m.vivo[i:i + 7, j], pan["funding"][i:i + 7, j] * m.O[i:i + 7, j], 0))) / m.O[i, j]
                r += x * (fine / m.O[i, j] - 1) - x * fond
                prima[j] = x * fine / m.O[i, j]
            netto = 1 + r
            prima = {j: v / netto for j, v in prima.items()}
        tot.append(r)
    return pd.Series(tot[:-1], index=range(p.PRIMO_L, p.ULTIMO_L, 7))


def main():
    m = p.Mercato(lettori.giornaliere())
    mio = pd.read_csv(OUT / "settimane_A.csv").set_index("settimana").netto
    ind = indipendente(m)
    d = (mio - ind).abs()
    anno = pd.to_datetime(ind.index.to_numpy() * 86400, unit="s").year
    out = {"indipendente": {"somma": float(ind.sum()), "somma_motore": float(mio.sum()), "correlazione": float(np.corrcoef(mio, ind)[0, 1]),
                            "scarto_massimo": float(d.max()), "scarto_mediano": float(d.median()), "per_anno_somma": {int(a): float(v) for a, v in ind.groupby(anno).sum().items()}},
           "conteggi": conteggi(m), "pronti_2018_2020": a_pronti()}
    (OUT / "controlli.json").write_text(json.dumps(out, indent=1, default=float))
    print(out["indipendente"])
    for k, v in out["conteggi"].items():
        print(k, v)
    x = out["pronti_2018_2020"]
    print(x["primo_lunedi"], {v: (round(x[v]["composto"], 3), {a: round(y["netto"], 3) for a, y in x[v]["per_anno"].items()}) for v in p.VERSIONI})


if __name__ == "__main__":
    main()
