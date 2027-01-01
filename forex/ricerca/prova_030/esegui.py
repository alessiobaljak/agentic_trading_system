"""Prova 030: calcolo di tutte le coppie, serie, esame e file. `python3 -m forex.ricerca.prova_030.esegui <impronta>`"""
import csv, json, sys, datetime as dt
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca.dati import calendario
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_030.calcolo import coppia_intera, chiusura_ny
from forex.ricerca.prova_030.segnale import COPPIE, GRUPPO, DATI, segnali

QUI = Path(__file__).parent
PESO = 4 / 9
VERSIONI = {"A": "fissata: 8-16 di Londra di t, quota uguale", "B": "quota secondo la forza del segnale", "C": "dal terzultimo giorno, due notti"}


def registra(impronta, versione, extra):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    campi = ["quando_utc", "impronta", "versione", "descrizione", "operazioni", "rendimento_annuo", "sharpe", "t_robusto", "probabilita", "esito"]
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, campi)
        if nuovo: w.writeheader()
        w.writerow({"quando_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), "impronta": impronta, "versione": versione,
                    "descrizione": VERSIONI[versione], **extra})


def peggiore_nel_giorno(sentieri, versione):
    """La perdita più grande dentro un giorno di scambio, contro il valore delle 17:00 precedenti."""
    peggio, quando = 0.0, None
    per_mese = {}
    for nome, mese, peso, v in sentieri:
        if nome == versione: per_mese.setdefault(mese, []).append(v * peso * PESO)
    for mese, serie in per_mese.items():
        somma = pd.concat(serie, axis=1).sort_index().ffill().fillna(0).sum(axis=1)
        ny = (somma.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        base = 0.0
        for giorno, x in somma.groupby(ny):
            m = float(x.min()) - base
            if m < peggio: peggio, quando = m, str(giorno.date())
            base = float(x.iloc[-1])
    return peggio, quando


def principale(impronta):
    with Pool(2) as p: fatti = p.map(coppia_intera, COPPIE, chunksize=1)
    cal = calendario(); ops = pd.concat([f[1] for f in fatti], ignore_index=True)
    serie = {n: pd.DataFrame({f[0]: f[2][n] for f in fatti}) for n in ("A", "B", "C", "A_doppia")}
    saltate = [s for f in fatti for s in f[3]]; sentieri = [s for f in fatti for s in f[4]]
    gruppo = {n: serie[n][GRUPPO].sum(axis=1) * PESO for n in serie}
    sh = [sharpe(gruppo[n]) for n in VERSIONI]
    out = {"saltate": saltate}
    for n in ("A", "B", "C", "A_doppia"):
        e = esame(gruppo[n], sh); o = ops[(ops.versione == n) & ops.coppia.isin(GRUPPO)]
        q = o.peso * PESO
        r = {**e, "operazioni": len(o), "conto_finale": float(10000 * np.prod(1 + gruppo[n])),
             "lordo_medio": float(o.lordo.mean()), "netto_medio": float(o.netto.mean()), "lordo_mediano": float(o.lordo.median()), "netto_mediano": float(o.netto.median()),
             "vincenti": float((o.netto > 0).mean()), "spesa_media": float((o.differenza + o.scarto).mean()),
             "somma_lordo": float((o.lordo * q).sum()), "somma_differenza": float((o.differenza * q).sum()), "somma_scarto": float((o.scarto * q).sum()),
             "interessi_pagati": float((o.notte.clip(upper=0) * q).sum()), "interessi_incassati": float((o.notte.clip(lower=0) * q).sum()),
             "somma_netto": float(gruppo[n].sum()), "ordini_per_3": int((o.m_entrata == 3).sum() + (o.m_uscita == 3).sum()),
             "con_notte_in_A": int((o.notti > 0).sum()), "leva_massima": float(o.groupby("mese").size().max() * PESO),
             "mesi_in_guadagno_n": int(((1 + gruppo[n]).groupby([cal.year, cal.month]).prod() > 1).sum()),
             "per_coppia": {c: float(v) for c, v in (o.netto * q).groupby(o.coppia).sum().items()},
             "ops_per_anno": {int(a): int(v) for a, v in o.groupby(o.mese.dt.year).size().items()},
             "lordo_anno": {int(a): float(v) for a, v in (o.lordo * q).groupby(o.mese.dt.year).sum().items()}}
        if n in VERSIONI:
            r["peggiore_nel_giorno"], r["giorno_peggiore"] = peggiore_nel_giorno(sentieri, n)
            r["leva_massima"] = float((o.assign(q=q).groupby("mese").q.sum()).max())
            gruppo[n].rename_axis("giorno").rename("netto").to_csv(QUI / f"serie_{n}.csv")
            ops[ops.versione == n].assign(gruppo=lambda x: x.coppia.isin(GRUPPO).astype(int))[
                ["entrata", "uscita", "coppia", "lato", "peso", "lordo", "differenza", "scarto", "notte", "netto", "gruppo"]
            ].sort_values(["entrata", "coppia"]).to_csv(QUI / f"operazioni_{n}.csv.gz", index=False, float_format="%.7f")
            registra(impronta, n, {"operazioni": len(o), "rendimento_annuo": round(e["rendimento_annuo"], 5), "sharpe": round(e["sharpe"], 3),
                                   "t_robusto": round(e["t_robusto"], 3), "probabilita": round(e["probabilita"], 3), "esito": e["scritta"]})
        out[n] = r
    # ogni coppia da sola, versione A
    a = serie["A"]; a.rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.7f")
    tutti = [sharpe(a[c]) for c in COPPIE]; righe = []
    for c in COPPIE:
        e = esame(a[c], tutti); o = ops[(ops.versione == "A") & (ops.coppia == c)]
        d = esame(serie["A_doppia"][c], tutti)
        righe.append({"coppia": c, "gruppo": int(c in GRUPPO), "operazioni": len(o), "somma_netto": a[c].sum(), "rendimento_annuo": e["rendimento_annuo"],
                      "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita": e["probabilita"], "discesa_max": e["discesa_max"],
                      "mesi_in_guadagno": e["mesi_in_guadagno"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])), "esito": e["scritta"],
                      "lordo_medio": o.lordo.mean(), "netto_medio": o.netto.mean(), "differenza_somma": o.differenza.sum(), "scarto_somma": o.scarto.sum(),
                      "interessi_pagati": o.notte.clip(upper=0).sum(), "interessi_incassati": o.notte.clip(lower=0).sum(),
                      "rendimento_differenza_doppia": d["rendimento_annuo"],
                      "sharpe_B": sharpe(serie["B"][c]), "somma_netto_B": serie["B"][c].sum(), "sharpe_C": sharpe(serie["C"][c]), "somma_netto_C": serie["C"][c].sum(),
                      "lira_in_piu_C": ops[(ops.versione == "C") & (ops.coppia == c)].lira.sum(), "lira_in_piu_A": o.lira.sum()})
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    v = pd.DataFrame({c: segnali(c).lato * (1 if c.startswith("USD") else -1) for c in GRUPPO})
    mesi = segnali("EURUSD").mese
    dollaro = pd.DataFrame({"mese": mesi.dt.strftime("%Y-%m"), "compra_dollaro": (v > 0).sum(axis=1), "vende_dollaro": (v < 0).sum(axis=1), "verso_netto": v.sum(axis=1)})
    dollaro["netto_A"] = [float(gruppo["A"][(cal.year == m.year) & (cal.month == m.month)].sum()) for m in mesi]
    dollaro.to_csv(QUI / "verso_dollaro.csv", index=False, float_format="%.6f")
    (DATI / "riassunto.json").write_text(json.dumps(out, indent=1, default=str))
    print("finito", len(ops), "operazioni,", len(saltate), "saltate")


if __name__ == "__main__":
    try: principale(sys.argv[1])
    except Exception as errore:
        for n in VERSIONI: registra(sys.argv[1], n, {"esito": f"interrotta da un errore: {type(errore).__name__}"})
        raise
