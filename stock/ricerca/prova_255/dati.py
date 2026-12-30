"""Prova 255: il debito in scadenza e la copertura (nessun rendimento). Uso: python3 -B -m stock.ricerca.prova_255.dati conti|copertura
Riusa senza cambiarli universo, matrici e HYG/IEF della 249 (dati/p249/)."""
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_249.prepara import luce

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
D249, D = DATI / "p249", DATI / "p255"
VOCI = [("LongTermDebtCurrent", 200, 270), ("LongTermDebtAndCapitalLeaseObligationsCurrent", 200, 270),
        ("LongTermDebtMaturitiesRepaymentsOfPrincipalInNextTwelveMonths", 400, 470)]
MINIMO = 500


def conti():
    cik = [int(x) for x in (D249 / "cik.txt").read_text().split()]
    R, mancano = [], []
    with zipfile.ZipFile(D / "companyfacts.zip") as z:
        nomi = set(z.namelist())
        for c in cik:
            n = f"CIK{c:010d}.json"
            if n not in nomi:
                mancano.append(c)
                continue
            g = (json.loads(z.read(n)).get("facts") or {}).get("us-gaap") or {}
            for tag in [v[0] for v in VOCI] + ["Assets"]:
                for x in ((g.get(tag) or {}).get("units") or {}).get("USD", []):
                    if x.get("filed", "9") <= "2024-12-31":
                        R.append((c, tag, x.get("end"), x.get("filed"), x.get("val"), x.get("form"), x.get("accn")))
    d = pd.DataFrame(R, columns=["cik", "tag", "end", "filed", "val", "form", "accn"])
    d.to_parquet(D / "debito.parquet")
    print("societa' chieste", len(cik), "| senza file", len(mancano), "| con dati", d.cik.nunique(), "| righe", len(d))
    print(d.groupby("tag").cik.nunique().to_dict())
    # controllo: le voci gia' scaricate per la 249 (stessa fonte) devono coincidere
    v = pd.read_parquet(D249 / "debito.parquet")
    k = ["cik", "tag", "end", "filed", "val", "accn"]
    a, b = v[k].drop_duplicates(), d[d.tag.isin(v.tag.unique())][k].drop_duplicates()
    j = a.merge(b, on=k, how="outer", indicator=True)._merge.value_counts().to_dict()
    print("confronto con lo scarico della 249:", j)


def punteggi(u, d):
    """Per ogni (mese, societa'): la prima voce valida nell'ordine delle regole; depositi strettamente prima del giorno del segnale."""
    d = d.dropna(subset=["end", "filed", "val"]).copy()
    d["end"], d["filed"] = pd.to_datetime(d.end, errors="coerce"), pd.to_datetime(d.filed)
    d = d.dropna(subset=["end"])
    negativi = int(((d.val < 0) & (d.tag != "Assets")).sum())
    d = d[d.val >= 0].sort_values(["filed", "accn"], kind="stable")
    per = {(c, t): list(zip(x.end, x.filed, x.val)) for (c, t), x in d.groupby(["cik", "tag"], sort=False)}
    R = []
    for r in u.itertuples():
        esito = (np.nan, "", pd.NaT, pd.NaT, np.nan, np.nan)
        if np.isfinite(r.cik):
            attivo = {}
            for e, f, v in per.get((int(r.cik), "Assets"), []):
                if f < r.g:
                    attivo[e] = v                       # l'ultimo depositato per quella data
            for n, (tag, eta_dep, eta_fine) in enumerate(VOCI, 1):
                noti = [x for x in per.get((int(r.cik), tag), []) if x[1] < r.g and x[0] <= r.g and attivo.get(x[0], 0) > 0]
                if not noti:
                    continue
                e = max(x[0] for x in noti)
                storia = [x for x in noti if x[0] == e]  # in ordine di deposito
                val = storia[-1][2]
                comparso = storia[-1][1]
                for x in reversed(storia):
                    if x[2] != val:
                        break
                    comparso = x[1]
                if (r.g - comparso).days > eta_dep or (r.g - e).days > eta_fine:
                    continue
                esito = (val / attivo[e], f"voce{n}", e, comparso, val, attivo[e])
                break
        R.append(esito)
    c = ["punteggio", "voce", "bilancio", "deposito", "debito", "attivo"]
    return u.assign(**{k: [x[i] for x in R] for i, k in enumerate(c)}), negativi


def copertura():
    u = pd.read_parquet(D249 / "universo.parquet")
    assert u.g.max() <= pd.Timestamp("2024-12-31") and not u.duplicated(["g", "sim"]).any()
    p, negativi = punteggi(u, pd.read_parquet(D / "debito.parquet"))
    assert (p.deposito.dropna() < p.g[p.deposito.notna()]).all()
    p.to_parquet(D / "punteggi.parquet")
    g = p.groupby("g")
    n = g.punteggio.count()
    acc, dist = luce(list(n.index))
    t = pd.DataFrame({"mese_segnale": n.index, "societa": g.size().to_numpy(), "con_societa_riconosciuta": g.cik.count().to_numpy(), "con_dato": n.to_numpy(),
                      "con_dato_maggiore_di_zero": g.punteggio.apply(lambda x: int((x > 0).sum())).to_numpy(),
                      **{f"con_voce{k}": g.voce.apply(lambda x, k=k: int((x == f"voce{k}").sum())).to_numpy() for k in (1, 2, 3)},
                      "eta_mediana_giorni_da_fine_periodo": g.apply(lambda x: (x.g - x.bilancio).dt.days.median()).to_numpy(),
                      "eta_mediana_giorni_da_deposito": g.apply(lambda x: (x.g - x.deposito).dt.days.median()).to_numpy(),
                      "luce_accesa": acc.to_numpy(), "rapporto_meno_media": dist.round(5).to_numpy()})
    t.to_csv(QUI / "copertura.csv", index=False)
    anno = p.g.dt.year
    a = pd.DataFrame({"societa_su_1000": t.groupby(t.mese_segnale.dt.year).con_dato.mean()})
    for k in (1, 2, 3):
        a[f"quota_voce{k}"] = (p.voce == f"voce{k}").groupby(anno).mean()
        a[f"eta_fine_voce{k}"] = (p.g - p.bilancio).dt.days.where(p.voce == f"voce{k}").groupby(anno).median()
    a["quota_coperta"] = p.punteggio.notna().groupby(anno).mean()
    a["eta_mediana_fine"] = (p.g - p.bilancio).dt.days.groupby(anno).median()
    a["eta_mediana_deposito"] = (p.g - p.deposito).dt.days.groupby(anno).median()
    a["mesi_accesi"] = t.groupby(t.mese_segnale.dt.year).luce_accesa.sum()
    a.round(3).to_csv(QUI / "copertura_per_anno.csv")
    (QUI / "mesi_accesi.csv").write_text(t[["mese_segnale", "luce_accesa", "rapporto_meno_media"]].to_csv(index=False))
    print("con dato in media", round(n.mean(), 1), "su 1000 | min", n.min(), "max", n.max(), "| minimo richiesto", MINIMO, "->", "BASTA" if n.mean() >= MINIMO else "NON BASTA")
    print("per anno:", t.groupby(t.mese_segnale.dt.year).con_dato.mean().round(0).astype(int).to_dict())
    print("per voce (media mensile):", {k: round(float(t[f"con_voce{k}"].mean()), 1) for k in (1, 2, 3)}, "| maggiore di zero", round(t.con_dato_maggiore_di_zero.mean(), 1))
    print("eta' mediana: fine periodo", float((p.g - p.bilancio).dt.days.median()), "deposito", float((p.g - p.deposito).dt.days.median()))
    print("mesi con la luce accesa", int(acc.sum()), "su", len(acc), "| per anno", acc.groupby(pd.DatetimeIndex(acc.index).year).sum().to_dict())
    print("debiti negativi scartati (righe)", negativi, "| punteggi oltre 1:", int((p.punteggio > 1).sum()), "| oltre 0,5:", int((p.punteggio > 0.5).sum()), "di", int(p.punteggio.count()), "| societa' oltre 1:", p[p.punteggio > 1].sim.nunique())


if __name__ == "__main__":
    {"conti": conti, "copertura": copertura}[sys.argv[1]]()
