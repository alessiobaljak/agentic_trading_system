"""Prova 009: calcolo di tutte le coppie; scrive serie, operazioni e una riga per versione nel registro delle varianti (sola aggiunta)."""
import subprocess
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
from forex.ricerca import dati, esame
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_009.motore import Coppia

QUI = Path(__file__).parent
PASSAGGIO = QUI.parent / "dati" / "p009"
G28 = [c for c in TUTTE if c in PRINCIPALI + INCROCI]
G20 = [c for c in TUTTE if c not in G28]


def uno(c):
    x = Coppia(c)
    giri = {"A": ("A", 1.0, False), "A_doppia": ("A", 2.0, False), "A_banche": ("A", 1.0, True)}
    if c in G28: giri.update({"B": ("B", 1.0, False), "B_doppia": ("B", 2.0, False)})
    if c == "GBPUSD": giri.update({"C": ("C", 1.0, False), "C_doppia": ("C", 2.0, False)})
    for nome, (v, m, b) in giri.items():
        x.operazioni(v, m, b).to_pickle(PASSAGGIO / f"{nome}_{c}.pkl")
    return c


def leggi(nome, coppie):
    return pd.concat([pd.read_pickle(PASSAGGIO / f"{nome}_{c}.pkl") for c in coppie])


def serie(ops):
    return ops.groupby("giorno")["netto"].sum().reindex(dati.calendario(), fill_value=0.0)


def giornaliere(nome, coppie):
    return pd.DataFrame({c: serie(leggi(nome, [c])) for c in coppie})


def registra(versione, coppie, r, stato):
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    riga = dict(utc=pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M"), versione=versione, coppie=coppie, commit=commit, seme="nessun caso",
                periodo="2016-2024", stato=stato, **({k: r[k] for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "scritta")} if r else {}))
    f = QUI / "varianti.csv"
    colonne = "utc versione coppie commit seme periodo stato sharpe t_robusto probabilita rendimento_annuo discesa_max scritta".split()
    pd.DataFrame([riga]).reindex(columns=colonne).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    for v, n in (("A", 48), ("B", 28), ("C", 1)): registra(v, n, None, "avviata")
    with Pool(2) as p: list(p.map(uno, TUTTE, chunksize=1))
    a28, b28, c1 = giornaliere("A", G28).mean(axis=1), giornaliere("B", G28).mean(axis=1), giornaliere("C", ["GBPUSD"])["GBPUSD"]
    a20 = giornaliere("A", G20).mean(axis=1)
    for s in (a28, b28, c1, a20): controlla_serie(s)
    for nome, s in (("A", a28), ("B", b28), ("C", c1), ("A_altre20", a20)):
        s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.8f")
    giornaliere("A", TUTTE).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.8f")
    colonne = "coppia lato entrata_utc prima_uscita_utc uscita_utc ultima_uscita lordo differenza scarto interessi netto".split()
    for nome, coppie in (("A", TUTTE), ("B", G28), ("C", ["GBPUSD"])):
        leggi(nome, coppie)[colonne].sort_values(["entrata_utc", "coppia"]).to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.8f")
    sh = [esame.sharpe(s) for s in (a28, b28, c1)]
    registra("A", "gruppo 28", esame.esame(a28, sh), "finita")
    registra("B", "gruppo 28", esame.esame(b28, sh), "finita")
    registra("C", "GBPUSD", esame.esame(c1, sh), "finita")
    registra("A", "gruppo altre 20 (sola)", esame.esame(a20, [esame.sharpe(a20)]), "finita")
    registra("A", "gruppo altre 20 (con le tre versioni)", esame.esame(a20, sh + [esame.sharpe(a20)]), "finita")
    tutte = giornaliere("A", TUTTE); sh48 = [esame.sharpe(tutte[c]) for c in TUTTE]
    righe = []
    for c in TUTTE:
        o = leggi("A", [c]); s = tutte[c]; r = esame.esame(s, sh48); rd = esame.esame(serie(leggi("A_doppia", [c])), sh48)
        righe.append(dict(coppia=c, gruppo="28" if c in G28 else "altre20", operazioni=len(o), medio_lordo=o.lordo.mean(), medio_netto=o.netto.mean(),
                          medio_lordo_R=o.lordo_R.mean(), medio_netto_R=o.netto_R.mean(), totale_netto=s.sum(), rendimento_annuo=r["rendimento_annuo"],
                          discesa=r["discesa_max"], sharpe=r["sharpe"], t=r["t_robusto"], probabilita=r["probabilita"],
                          anni_in_perdita=" ".join(map(str, r["anni_in_perdita"])), passa="si" if r["passa"] else "no",
                          rendimento_annuo_differenza_doppia=rd["rendimento_annuo"], differenza=o.differenza.sum(), scarto=o.scarto.sum(),
                          interessi_incassati=o.interessi.clip(lower=0).sum(), interessi_pagati=o.interessi.clip(upper=0).sum(),
                          leva_media=o.leva.mean(), quota_leva_al_tetto=(o.leva >= 3.999).mean(),
                          stop_nel_minuto_di_entrata=(o.entrata_utc == o.uscita_utc).mean()))
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    registra("A", "48 coppie una per una", None, "finita (per_coppia.csv)")
    print("finito")


if __name__ == "__main__":
    main()
