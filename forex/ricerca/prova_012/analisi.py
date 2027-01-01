"""Prova 012: gruppi, coppie da sole, serie, esame. Uso: python3 -m forex.ricerca.prova_012.analisi"""
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_012 import motore

QUI = Path(__file__).parent
VENTOTTO = PRINCIPALI + INCROCI
ALTRE = [c for c in TUTTE if c not in VENTOTTO]
CAL = dati.calendario()
ORDINE = {"sydney": 0, "londra0930": 1, "londra0700": 1, "newyork": 2}
TUTTO = pd.concat([pd.read_parquet(motore.OUT / f"op_{c}.parquet") for c in TUTTE], ignore_index=True)


def sul_calendario(d):
    return CAL[min(CAL.searchsorted(d), len(CAL) - 1)]


def gruppo(coppie, ver, molt=1, quota=0.5, tetto=4.0, lira=False):
    t = TUTTO[(TUTTO.versione == ver) & (TUTTO.molt == molt) & TUTTO.coppia.isin(coppie)].copy()
    t["ordine"] = t.finestra.map(ORDINE)
    aperte, righe, saltate = [], [], 0
    esposta = massima = 0.0; valute = defaultdict(float)
    for _, lotto in t.sort_values(["giorno", "ordine", "entrata", "coppia"]).groupby(["giorno", "ordine"], sort=True):
        inizio = lotto.entrata.min(); aperte = [p for p in aperte if p[0] > inizio]
        libero = tetto - sum(p[1] for p in aperte); q = min(quota, libero / len(lotto))
        if q <= 1e-9: saltate += len(lotto); continue
        for r in lotto.to_dict("records"):
            r["quota"] = q; righe.append(r); aperte.append((r["uscita"], q, r["coppia"], r["lato"]))
        esposta = max(esposta, sum(p[1] for p in aperte)); netta = defaultdict(float)
        for _, w, c, l in aperte: netta[c[:3]] += l * w; netta[c[3:]] -= l * w
        for v, x in netta.items(): valute[v] = max(valute[v], abs(x))
    o = pd.DataFrame(righe) if righe else t.iloc[:0].assign(quota=0.0)
    extra = o.lira if lira else 0.0
    o["netto"] = o.prezzo + o.notte + extra
    serie = pd.Series(0.0, index=CAL); g = defaultdict(float)
    for r in o.itertuples():
        if r.giorno_uscita != r.giorno:
            primo = r.valore17 + r.netto - r.prezzo
            g[sul_calendario(r.giorno)] += r.quota * primo; g[sul_calendario(r.giorno_uscita)] += r.quota * (r.netto - primo)
        else: g[sul_calendario(r.giorno)] += r.quota * r.netto
    for d, x in g.items(): serie[d] += x
    return o, serie, {"saltate_spazio": saltate, "esposizione_massima": esposta, "per_valuta_massima": {k: round(v, 2) for k, v in sorted(valute.items())}}


def riassunto(o, serie, info, sharpe_v):
    e = esame.esame(serie, sharpe_v); conto = 10000 * float(np.prod(1 + serie)); anni = 9
    per_valuta = {v: float((o.netto * o.quota)[o.coppia.str.contains(v)].sum()) for v in sorted({c[:3] for c in o.coppia} | {c[3:] for c in o.coppia})}
    tot = float((o.netto * o.quota).sum())
    fin = o.finestra
    out = dict(e, operazioni=len(o), conto_finale=conto, lordo_medio=float(o.lordo.mean()), netto_medio=float(o.netto.mean()), mediana_netto=float(o.netto.median()),
               vinte=float((o.netto > 0).mean()), fermate=float(o.fermata.mean()), differenza_e_scarto_anno=float(((o.lordo - o.prezzo) * o.quota).sum() / anni),
               notte_pagata=float((o.notte * o.quota).clip(upper=0).sum()), notte_incassata=float((o.notte * o.quota).clip(lower=0).sum()),
               notti_n=int((o.notte != 0).sum()), senza_uscita=int(o.senza_uscita.sum()), totale_somma=tot,
               quota_valuta={k: (v / tot if tot else 0) for k, v in per_valuta.items()}, somma_valuta=per_valuta,
               finestre={f: dict(n=int((fin == f).sum()), lordo=float(o.lordo[fin == f].mean()), netto=float(o.netto[fin == f].mean()), somma=float((o.netto * o.quota)[fin == f].sum())) for f in sorted(fin.unique())},
               anno_operazioni={int(a): dict(n=len(x), lordo=float(x.lordo.mean()), netto=float(x.netto.mean())) for a, x in o.groupby(o.giorno.dt.year)},
               giorni_peggiori={d: float(serie.get(pd.Timestamp(d), np.nan)) for d in ("2016-10-07", "2019-01-03", "2024-08-05")},
               senza_10_migliori=float(serie.sum() - serie.nlargest(10).sum()), somma_serie=float(serie.sum()), **info)
    return out


def registra(ver, nome, k, prot, quota, stato, r=None, nota=""):
    f = QUI / "varianti.csv"
    if not f.exists(): f.write_text("ora_utc,versione,lettura,k,protezione,quota,stato,operazioni,rendimento_annuo,sharpe,t,probabilita,discesa,anni_in_perdita,nota\n")
    v = [pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"), ver, nome, k, prot, quota, stato]
    v += [r["operazioni"], f"{r['rendimento_annuo']:.5f}", f"{r['sharpe']:.3f}", f"{r['t_robusto']:.3f}", f"{r['probabilita']:.4f}", f"{r['discesa_max']:.4f}", " ".join(map(str, r["anni_in_perdita"]))] if r else [""] * 7
    with f.open("a") as h: h.write(",".join(map(str, v + [nota])) + "\n")


def csv_operazioni(o, ver, colonne_extra=()):
    x = o[["coppia", *colonne_extra, "finestra", "lato", "entrata", "uscita", "fermata", "quota", "lordo", "netto", "notte"]].sort_values(["entrata", "coppia"]).copy()
    for c in ("lordo", "netto", "notte", "quota"): x[c] = x[c].round(7)
    x.to_csv(QUI / f"operazioni_{ver}.csv.gz", index=False)


def scrivi_serie(s, nome):
    s.rename("netto").rename_axis("giorno").to_csv(QUI / nome, float_format="%.8f")


PAR = {"A": (3, True), "B": (5, True), "C": (3, False)}
if __name__ == "__main__":
    ris = {}
    g = {v: gruppo(VENTOTTO, v) for v in PAR}
    sh = [esame.sharpe(g[v][1]) for v in PAR]
    for v, (k, prot) in PAR.items():
        o, s, info = g[v]; ris[v] = riassunto(o, s, info, sh); registra(v, "28", k, prot, 0.5, "fatta", ris[v]); scrivi_serie(s, f"serie_{v}.csv")
        o2, s2, i2 = gruppo(VENTOTTO, v, molt=2); ris[v]["doppia"] = riassunto(o2, s2, i2, sh)
        registra(v, "28 differenza doppia (accanto)", k, prot, 0.5, "fatta", ris[v]["doppia"])
    for nome, coppie in (("altre20", ALTRE), ("tutte48", TUTTE)):
        o, s, info = gruppo(coppie, "A"); mio = [esame.sharpe(s)]; ris[nome] = riassunto(o, s, info, mio)
        ris[nome]["probabilita_tre_versioni"] = esame.esame(s, [mio[0], sh[1], sh[2]])["probabilita"]
        registra("A", nome, 3, True, 0.5, "fatta", ris[nome]); scrivi_serie(s, f"serie_{nome}_A.csv")
        o2, s2, i2 = gruppo(coppie, "A", molt=2); ris[nome]["doppia"] = riassunto(o2, s2, i2, mio)
        o3, s3, i3 = gruppo(coppie, "A", lira=True); ris[nome]["lira"] = riassunto(o3, s3, i3, mio)
    csv_operazioni(pd.concat([g["A"][0].assign(gruppo="28"), gruppo(ALTRE, "A")[0].assign(gruppo="altre20")]), "A", ("gruppo",))
    for v in "BC": csv_operazioni(g[v][0], v)
    sole = {c: gruppo([c], "A", quota=1.0, tetto=5.0) for c in TUTTE}
    sh48 = [esame.sharpe(sole[c][1]) for c in TUTTE]
    righe = []
    for c, (o, s, info) in sole.items():
        e = esame.esame(s, sh48); o2, s2, _ = gruppo([c], "A", molt=2, quota=1.0, tetto=5.0); e2 = esame.esame(s2, sh48)
        extra = {}
        if c in ("USDTRY", "EURTRY"):
            e3 = esame.esame(gruppo([c], "A", quota=1.0, tetto=5.0, lira=True)[1], sh48); extra = dict(rendimento_lira=e3["rendimento_annuo"], passa_lira=e3["passa"])
        righe.append(dict(coppia=c, gruppo="28" if c in VENTOTTO else "altre20", operazioni=len(o), lordo_medio=o.lordo.mean(), netto_medio=o.netto.mean(),
                          rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])),
                          n_anni_in_perdita=len(e["anni_in_perdita"]), t=e["t_robusto"], probabilita=e["probabilita"], esame="passa" if e["passa"] else "no",
                          rendimento_differenza_doppia=e2["rendimento_annuo"], notte_pagata=o.notte.clip(upper=0).sum(), notte_incassata=o.notte.clip(lower=0).sum(),
                          esposizione_massima=info["esposizione_massima"], **extra))
        registra("A", c, 3, True, 1.0, "fatta", dict(e, operazioni=len(o)))
    p = pd.DataFrame(righe); p.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame({c: sole[c][1] for c in TUTTE}).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.7g")
    m = TUTTO[TUTTO.molt == 0]
    ris["mancata_entrata"] = {v: dict(ventotto=int(((m.versione == v) & m.coppia.isin(VENTOTTO)).sum()), altre=int(((m.versione == v) & ~m.coppia.isin(VENTOTTO)).sum())) for v in PAR}
    (motore.OUT / "riassunto.json").write_text(json.dumps(ris, indent=1, default=float))
    for n in ("A", "B", "C", "altre20", "tutte48"):
        r = ris[n]; print(n, r["operazioni"], f"{r['rendimento_annuo']:.4f} sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} p {r['probabilita']:.3f} dd {r['discesa_max']:.3f}", r["scritta"])
    print("coppie in guadagno", int((p.rendimento_annuo > 0).sum()), "passano", int((p.esame == "passa").sum()))
