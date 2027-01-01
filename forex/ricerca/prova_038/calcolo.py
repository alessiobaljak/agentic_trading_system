"""Calcolo intero della prova 038 (2016-2024): versioni A, B, C, il controllo contro il caso e il conto con la differenza doppia.

  PYTHONPATH=/home/user/agentic_trading_system python3 -m forex.ricerca.prova_038.calcolo
"""
from __future__ import annotations

import json
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from forex.ricerca import esame
from forex.ricerca.prova_038 import motore as m
from forex.ricerca.prova_038.scarica_materie import DOVE

QUI = Path(__file__).parent
QUOTA = 0.25
CORSE = {"A": ("A", 1.0), "B": ("B", 1.0), "C": ("C", 1.0), "controllo": ("controllo", 1.0), "doppia": ("A", 2.0)}
ANNI_N = len(m.CAL) / 260


def registra(versione: str, stato: str, campi: list, nota: str) -> None:
    riga = [datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), versione, stato, *campi, nota]
    with open(QUI / "varianti.csv", "a", encoding="utf-8") as f:
        f.write(",".join(str(x) for x in riga) + "\n")


def nel_giorno(pezzi: list, quota: float) -> dict:
    """Somma al minuto (dalle 17:00 di New York) delle posizioni di ogni giorno; ritorna il punto peggiore di ogni giorno."""
    giorni: dict = {}
    for i, valore, minuti, peggio, ultimo in pezzi:
        v = giorni.setdefault(i, np.zeros(1440))
        if len(minuti):
            primo = int(minuti[0])
            if ultimo > primo:
                k = np.searchsorted(minuti, np.arange(primo, ultimo), "right") - 1
                v[primo:ultimo] += quota * peggio[k]
        v[ultimo:] += quota * valore
    return {i: float(v.min()) for i, v in giorni.items()}


def esposizione(ops: pd.DataFrame):
    """Massimo netto per valuta e giorno, e massima leva, in multipli del conto."""
    ev = []
    for r in ops.itertuples():
        for t, segno in ((r.entrata, 1), (r.uscita, -1)):
            ev.append((t, segno, r.coppia[:3], segno * r.lato * QUOTA, r.giorno))
            ev.append((t, segno, r.coppia[3:], -segno * r.lato * QUOTA, r.giorno))
    ev.sort(key=lambda e: (e[0], e[1]))
    netto: dict = {}
    massimo: dict = {}
    aperte, leva = 0.0, 0.0
    for _, segno, valuta, q, giorno in ev:
        netto[valuta] = netto.get(valuta, 0.0) + q
        aperte += segno * QUOTA / 2
        leva = max(leva, aperte)
        k = (giorno, valuta)
        if abs(netto[valuta]) > abs(massimo.get(k, 0.0)):
            massimo[k] = round(netto[valuta], 4)
    righe = pd.DataFrame([(g, v, x) for (g, v), x in sorted(massimo.items())], columns=["giorno", "valuta", "netto"])
    return righe, leva


def misure(x: pd.Series) -> dict:
    conto = np.cumprod(1 + x.to_numpy())
    sh = esame.sharpe(x)
    n = esame.giorni_efficaci(x.to_numpy()) if x.std() > 0 else len(x)
    return {"rendimento_annuo": float(conto[-1] ** (260 / len(x)) - 1), "sharpe": sh, "t": sh * (n / 260) ** 0.5,
            "discesa": float((conto / np.maximum(1, np.maximum.accumulate(conto)) - 1).min()),
            "mesi": esame.mesi_in_guadagno(x), "totale": float(conto[-1] - 1),
            "per_anno": {int(a): float(v) for a, v in ((1 + x).groupby(x.index.year).prod() - 1).items()}}


def corri() -> dict:
    ops = {n: [] for n in CORSE}
    serie = {n: {c: np.zeros(len(m.CAL)) for c in m.TUTTE} for n in CORSE}
    pezzi = {n: [] for n in CORSE}
    senza = {n: 0 for n in CORSE}
    segnali_n = {n: 0 for n in CORSE}
    for c in m.TUTTE:
        p = m.carica_coppia(c)
        for nome, (versione, doppia) in CORSE.items():
            for s in m.segnali(p, versione):
                segnali_n[nome] += 1
                x = m.operazione(p, *s, versione, doppia)
                if x is None:
                    senza[nome] += 1
                    continue
                for i, valore, minuti, peggio, ultimo in m.per_giorni(p, x):
                    serie[nome][c][i] += valore
                    if c in m.GRUPPO:
                        pezzi[nome].append((i, valore, np.array(minuti), np.array(peggio), int(ultimo)))
                nn = [float(m.spese.notte(c, [d], x["lato"])[0]) for d in x["notti"]]
                ops[nome].append({"entrata": x["entrata"], "uscita": x["uscita"], "coppia": c, "lato": x["lato"],
                                  "lordo": x["lordo"], "differenza": x["differenza"], "scarto": x["scarto"], "notte": x["notte"],
                                  "netto": x["netto"], "protetta": x["protetta"], "giorno": m.CAL[m.giornata(x["giorno"])],
                                  "notte_pagata": sum(v for v in nn if v < 0), "notte_incassata": sum(v for v in nn if v > 0)})
        print("fatta", c, datetime.now(timezone.utc).strftime("%H:%M"), flush=True)
        del p

    out: dict = {"corse": {}}
    per_coppia, gruppo = [], {}
    for nome in CORSE:
        o = pd.DataFrame(ops[nome]).sort_values(["entrata", "coppia"])
        fogli = pd.DataFrame(serie[nome], index=m.CAL)
        x = QUOTA * fogli[m.GRUPPO].sum(axis=1)
        gruppo[nome] = x
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.10f")
        s = o[["entrata", "uscita", "coppia", "lato", "lordo", "differenza", "scarto", "notte", "netto"]].copy()
        for k in ("entrata", "uscita"):
            s[k] = pd.to_datetime(s[k]).dt.strftime("%Y-%m-%d %H:%M")
        s.rename(columns={"entrata": "ora_entrata", "uscita": "ora_uscita"}).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")
        g = o[o.coppia.isin(m.GRUPPO)]
        d = misure(x)
        d.update(operazioni=len(g), segnali=int(segnali_n[nome]), senza_prezzo=senza[nome], protezioni=int(g.protetta.sum()),
                 acquisti=int((g.lato > 0).sum()), lordo_medio=float(g.lordo.mean()), netto_medio=float(g.netto.mean()),
                 differenza_anno=float(QUOTA * g.differenza.sum() / ANNI_N), scarto_anno=float(QUOTA * g.scarto.sum() / ANNI_N),
                 notte_pagata=float(QUOTA * g.notte_pagata.sum()), notte_incassata=float(QUOTA * g.notte_incassata.sum()),
                 notti=int((g.notte != 0).sum()), peggiore_nel_giorno=min(nel_giorno(pezzi[nome], QUOTA).values()),
                 giorni_con_operazioni=int(g.giorno.nunique()), senza_2020=misure(x[x.index.year != 2020]),
                 giorni_ricordati={d_: float(x.loc[d_]) for d_ in ("2016-10-07", "2019-01-03", "2024-08-05")})
        for parte, coppie in (("petrolio", m.PETROLIO), ("oro", m.ORO)):
            y = misure(QUOTA * fogli[coppie].sum(axis=1))
            q = o[o.coppia.isin(coppie)]
            y.update(operazioni=len(q), lordo_medio=float(q.lordo.mean()), netto_medio=float(q.netto.mean()))
            d[parte] = y
        valute: dict = {}
        for r in g.itertuples():
            for v in (r.coppia[:3], r.coppia[3:]):
                valute[v] = valute.get(v, 0.0) + QUOTA * r.netto
        d["per_valuta"] = valute
        d["somma_netti"] = float(x.sum())
        esp, leva = esposizione(g)
        d["leva_massima"] = leva
        d["netto_per_valuta_massimo"] = esp.groupby("valuta").netto.apply(lambda v: float(v.abs().max())).to_dict()
        if nome == "A":
            esp.to_csv(QUI / "esposizione_A.csv", index=False)
            fogli.rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
        sharpi = [esame.sharpe(fogli[c]) for c in m.TUTTE]
        for c in m.TUTTE:
            q = o[o.coppia == c]
            y = misure(fogli[c])
            riga = {"versione": nome, "coppia": c, "gruppo": "principale" if c in m.GRUPPO else "accanto", "materia": m.MATERIA[c],
                    "operazioni": len(q), "lordo_medio": q.lordo.mean(), "netto_medio": q.netto.mean(), "rendimento_annuo": y["rendimento_annuo"],
                    "sharpe": y["sharpe"], "discesa": y["discesa"], "differenza_anno": q.differenza.sum() / ANNI_N,
                    "scarto_anno": q.scarto.sum() / ANNI_N, "notte_pagata": q.notte_pagata.sum(), "notte_incassata": q.notte_incassata.sum()}
            if nome in ("A", "B", "C"):
                e = esame.esame(fogli[c], sharpi)
                riga.update(t=e["t_robusto"], probabilita=e["probabilita"], passa=e["passa"], anni_in_perdita=len(e["anni_in_perdita"]))
            per_coppia.append(riga)
        out["corse"][nome] = d
    pd.DataFrame(per_coppia).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")

    sharpi = [esame.sharpe(gruppo[v]) for v in ("A", "B", "C")]
    for v in ("A", "B", "C"):
        out["corse"][v]["esame"] = esame.esame(gruppo[v], sharpi)
    for s in ("BCOUSD", "XAUUSD"):
        x = m.materia(s)
        out[s] = {"tolti": x["tolti"], "sotto_uno": x["sotto_uno"],
                  "invalidati_entro_mezzogiorno": int(x["manca1"][:, 18].sum()), "invalidati_entro_le_5": int(x["manca4"][:, 2].sum())}
    return out


def main() -> None:
    try:
        out = corri()
    except Exception:
        registra("A,B,C".replace(",", " "), "interrotta", ["", "", "", "", ""], traceback.format_exc(limit=1).splitlines()[-1].replace(",", ";")[:150])
        raise
    (DOVE / "risultati.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    for nome, d in out["corse"].items():
        e = d.get("esame")
        registra(nome, "eseguita" if e else "controllo (non conta)",
                 [d["operazioni"], f"{d['rendimento_annuo']:.5f}", f"{d['sharpe']:.3f}", f"{d['t']:.3f}", f"{e['probabilita']:.3f}" if e else ""],
                 "Brent come guida del petrolio" if e else {"controllo": "scosse spostate al giorno dopo", "doppia": "versione A con differenza doppia"}[nome])
        print(nome, d["operazioni"], f"{d['rendimento_annuo']:.4f} {d['sharpe']:.2f} {d['t']:.2f}", e["scritta"] if e else "")


if __name__ == "__main__":
    main()
