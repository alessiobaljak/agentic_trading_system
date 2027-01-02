"""Prova 066: dallo stato finale e dal registro dei pezzi alle serie, alle tabelle e all'esame. Scrive i csv e un riassunto in dati/p066/tmp/numeri.json."""
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import pandas as pd
from forex.ricerca.dati import calendario
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno
from forex.ricerca.vault import controlla_serie
import corri as C
import dati066 as D
import motore as M

QUI = Path(__file__).resolve().parent
cal = calendario()
S = pickle.loads((D.TMP / "stato.pkl").read_bytes())
assert S["fatti"] == list(range(2015, 2025))
st, U = S["st"], S["uscite"]
NOMI = [v[0] for v in C.VERSIONI]
COPPIE = C.COPPIE
tot = st["tot"]


def conto(v, g):
    return pd.Series(U["conto"][v, :, g], cal).ffill().fillna(M.CONTO)


def serie(v, g):
    e = conto(v, g)
    return (e / e.shift(1).fillna(M.CONTO) - 1).rename("netto")


serie_v = {NOMI[v]: serie(v, 0) for v in range(5)}
sh3 = [sharpe(serie_v[n]) for n in ("A", "B", "C")]
esiti = {n: esame(serie_v[n], sh3) for n in ("A", "B", "C", "A_doppie", "A_48")}
for n in ("A", "B", "C", "A_doppie", "A_48"):
    controlla_serie(serie_v[n])
    serie_v[n].rename_axis("giorno").to_csv(QUI / f"serie_{n}.csv", float_format="%.10f")

# coppie: parte giornaliera della versione fissata (somma = serie del gruppo)
for v, nome in ((0, "A"), (4, "A_48")):
    dentro = [p for p, c in enumerate(COPPIE) if c in C.VERSIONI[v][1]]
    pv = pd.DataFrame(U["coppia"][v][:, dentro], cal, [COPPIE[p] for p in dentro]).ffill().fillna(0)
    parti = pv.diff().fillna(pv.iloc[:1]).div(conto(v, 0).shift(1).fillna(M.CONTO), axis=0)
    assert np.abs(parti.sum(axis=1) - serie_v[nome]).max() < 1e-8
    if nome == "A":
        parti.rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.9f")


def somme(v, dentro):
    t = tot[v, dentro].sum(axis=0) / M.CONTO
    netto = t[M.REAL] + t[M.TASSO] + t[M.MARG]
    return dict(prima_delle_spese=t[M.REAL] + t[M.SPREAD] + t[M.SCARTO], differenza=t[M.SPREAD], scarto=t[M.SCARTO], tassi=t[M.TASSO],
                margine=t[M.MARG], interessi_pagati=t[M.PAGATI], interessi_incassati=t[M.INCASSATI], netto=netto, lira_in_piu=t[M.LIRA],
                aperti=int(tot[v, dentro, M.APERTI].sum()), chiusi=int(tot[v, dentro, M.CHIUSI].sum()),
                chiusi_alla_fine=int(tot[v, dentro, M.CHIUSI_FINE].sum()), saltati=int(tot[v, dentro, M.SALTATI].sum()))


numeri = {}
for v, n in enumerate(NOMI[:5]):
    dentro = [p for p, c in enumerate(COPPIE) if c in C.VERSIONI[v][1]]
    x = serie_v[n]
    peg = pd.Series(U["peggio"][v, :, 0], cal)
    r = somme(v, dentro)
    assert abs(r["netto"] - (conto(v, 0).iloc[-1] / M.CONTO - 1)) < 1e-6, n
    e = esiti[n]
    r.update({k: e[k] for k in ("scritta", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "per_anno",
                                "anni_in_perdita", "mesi_in_guadagno", "giorni_efficaci")})
    r.update(peggio_dentro_giorno=float(peg.min()), giorno_peggiore=str(peg.idxmin().date()), pezzi_aperti_max=int(st["npzmax"][v, 0]),
             leva_max=float(st["levamax"][v, 0]),
             giorni_speciali={g: (float(x[g]), float(peg[g])) for g in ("2016-10-07", "2019-01-03", "2024-08-05")},
             netto_max_valuta={D.VALUTE[i]: round(float(st["valmax"][v, i]) / M.CONTO, 3) for i in range(len(D.VALUTE)) if st["valmax"][v, i] > 0},
             netto_per_valuta={w: float(sum(tot[v, p, [M.REAL, M.TASSO, M.MARG]].sum() for p in dentro if w in (COPPIE[p][:3], COPPIE[p][3:])) / M.CONTO)
                               for w in D.VALUTE if any(w in (COPPIE[p][:3], COPPIE[p][3:]) for p in dentro)})
    numeri[n] = r

# per coppia, e ogni coppia da sola (contando 48 nella probabilità)
sole = {c: serie(5, p) for p, c in enumerate(COPPIE)}
sh48 = [sharpe(sole[c]) for c in COPPIE]
righe = []
for v, n in ((0, "A"), (1, "B"), (2, "C"), (3, "A_doppie"), (4, "A_48"), (5, "A_sole")):
    for p, c in enumerate(COPPIE):
        if c not in C.VERSIONI[v][1]:
            continue
        r = dict(versione=n, coppia=c, **somme(v, [p]))
        if n == "A_sole":
            e = esame(sole[c], sh48)
            r.update(rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t=e["t_robusto"], probabilita=e["probabilita"],
                     discesa=e["discesa_max"], anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), mesi_in_guadagno=e["mesi_in_guadagno"],
                     passa=e["passa"], leva_max=float(st["levamax"][v, p]), pezzi_aperti_max=int(st["npzmax"][v, p]))
        righe.append(r)
pc = pd.DataFrame(righe)
pc.to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")

# registro dei pezzi della versione fissata: niente prezzi
log = np.concatenate([np.load(D.TMP / f"log_{a}.npy") for a in range(2016, 2025)])
ora = lambda x: pd.to_datetime(x.astype(np.int64), unit="m")
op = pd.DataFrame(dict(entrata=ora(log[:, 0]), uscita=ora(log[:, 1]), coppia=np.array(COPPIE)[log[:, 2].astype(int)],
                       lato=np.where(log[:, 3] == 0, 1, -1), soglia=M.SOGLIE[log[:, 4].astype(int)], quantita=log[:, 5] * M.UNITA / M.CONTO,
                       guadagno=log[:, 6]))
op.to_csv(QUI / "operazioni_A.csv.gz", index=False, float_format="%.9g", date_format="%y-%m-%d %H:%M")
assert len(op) == numeri["A"]["chiusi"] + numeri["A"]["chiusi_alla_fine"]
assert abs(op["guadagno"].sum() - tot[0, :, M.REAL].sum() / M.CONTO) < 1e-6
alla_fine = op["uscita"] == op["uscita"].max()
durata = (op["uscita"] - op["entrata"]).dt.total_seconds() / 86400
numeri["pezzi_A"] = dict(
    guadagno_chiusi=float(op.loc[~alla_fine, "guadagno"].sum()), guadagno_chiusi_alla_fine=float(op.loc[alla_fine, "guadagno"].sum()),
    giorni_mediana=float(durata.median()), giorni_99=float(durata.quantile(0.99)), quota_media_pieni=float(log[:, 5].mean()),
    chiusi_per_anno_uscita={int(a): float(g.sum()) for a, g in op.loc[~alla_fine].groupby(op.loc[~alla_fine, "uscita"].dt.year)["guadagno"]},
    per_soglia={str(k): (int(len(g)), float(g["guadagno"].sum())) for k, g in op.groupby("soglia")})
numeri["sharpe_versioni"] = sh3
(D.TMP / "numeri.json").write_text(json.dumps(numeri, indent=1, default=float), encoding="utf-8")

# registro delle versioni, in sola aggiunta
reg = QUI / "varianti.csv"
adesso = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
nuove = []
for n, r in numeri.items():
    if n in NOMI[:5]:
        tipo = {"A": "versione fissata", "B": "versione", "C": "versione", "A_doppie": "controllo spese doppie (non è una versione)",
                "A_48": "accanto, 48 coppie (non decide)"}[n]
        nuove.append(dict(ora_utc=adesso, nome=n, tipo=tipo, stato="eseguita 2016-2024", netto=r["netto"], rendimento_annuo=r["rendimento_annuo"],
                          sharpe=r["sharpe"], t_robusto=r["t_robusto"], probabilita=r["probabilita"], discesa=r["discesa_max"],
                          anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), esito=r["scritta"]))
a = pc[pc["versione"] == "A_sole"]
nuove.append(dict(ora_utc=adesso, nome="A_sole", tipo="accanto, 48 coppie da sole (non decide)", stato="eseguita 2016-2024",
                  esito=f"passano {int(a['passa'].sum())} su 48; in guadagno {int((a['netto'] > 0).sum())} su 48"))
pd.DataFrame(nuove).reindex(columns="ora_utc nome tipo stato netto rendimento_annuo sharpe t_robusto probabilita discesa anni_in_perdita esito".split()) \
    .to_csv(reg, mode="a", header=not reg.exists(), index=False, float_format="%.6f")
print("fatto", len(op), "pezzi;", (QUI / "operazioni_A.csv.gz").stat().st_size // 1000, "kB operazioni")
