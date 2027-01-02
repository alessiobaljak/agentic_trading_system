"""Prova 056: tutte le letture delle regole, file dei risultati e registro delle varianti. Uso: python3 -m forex.ricerca.prova_056.calcolo"""
from __future__ import annotations
import csv
import json
import math
import subprocess
import traceback
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import EMERGENTI
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_056 import motore as M

QUI = M.QUI
GIORNI_NOTI = ["2016-10-07", "2019-01-03", "2024-08-05"]
CAMPI = ["ora_utc", "commit", "lettura", "versione", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "esito", "nota"]


def registra(lettura, versione, e=None, nota=""):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(CAMPI)
        r = [pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), COMMIT, lettura, versione]
        r += [round(e[k], 4) for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max")] + [e["scritta"]] if e else [""] * 6
        w.writerow(r + [nota])


COMMIT = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=QUI).stdout.strip()


def dentro_il_giorno(fatte, serie, prep):
    """Perdita peggiore dentro il giorno, minuto per minuto (chiusure di minuto), contro il conto delle 17:00 del giorno prima."""
    N = M.N
    griglia = np.zeros((N, 1440), np.float32)
    conto = M.CONTO * np.cumprod(1 + serie.to_numpy())
    prima_di = np.concatenate([[M.CONTO], conto[:-1]])
    cal_ns = M.CAL.as_unit("ns").asi8
    giorno_entrata = pd.DatetimeIndex(fatte["entrata"])
    for c, g in fatte.groupby("coppia"):
        p = prep[c]
        d = dati.minuti(c, range(2016, 2025))
        s = M.giorno_di_scambio(d.index)
        k = np.searchsorted(cal_ns, s.normalize().as_unit("ns").asi8)
        buoni = (k < N) & (cal_ns[np.minimum(k, N - 1)] == s.normalize().as_unit("ns").asi8)
        prezzi = np.full((N, 1440), np.nan, np.float32)
        minuto = np.asarray(s.hour * 60 + s.minute)
        prezzi[k[buoni], minuto[buoni]] = d["c"].to_numpy()[buoni]
        col = np.where(~np.isnan(prezzi), np.arange(1440), 0)
        np.maximum.accumulate(col, axis=1, out=col)
        prezzi = prezzi[np.arange(N)[:, None], col]
        del d, col
        t_di = {int(t): i for i, t in enumerate(p["t"]) if p["valido"][i]}
        for o in g.itertuples():
            lato = int(o.lato)
            i0 = t_di[pd.Timestamp(o.entrata).as_unit("ns").value]
            te = pd.Timestamp(o.uscita).as_unit("ns").value
            ie = int(np.flatnonzero(p["t"] == te)[0])
            x = int(p["x"][ie])
            r = M.conti(p, lato, i0, ie, x)
            N0 = o.quota * prima_di[i0]
            us = M.giorno_di_scambio(pd.DatetimeIndex([o.uscita]))[0]
            entr = M.giorno_di_scambio(pd.DatetimeIndex([o.entrata]))[0]
            prec = 0.0
            for j in range(i0, x + 1):
                xr = p["cambio"][j] / p["cambio"][i0]
                v = N0 * lato * (prezzi[j] / r["e"] - 1) * xr - prec
                v = np.nan_to_num(v, nan=0.0)
                if j == i0:
                    v[: entr.hour * 60 + entr.minute] = 0.0
                if j == x:
                    m = us.hour * 60 + us.minute if us.normalize() == M.CAL[x] else 0
                    v[m:] = N0 * r["prezzo"] - prec
                griglia[j] += v.astype(np.float32)
                prec = N0 * lato * (p["m"][j] / r["e"] - 1) * xr
        del prezzi
    rel = griglia.min(axis=1) / prima_di
    i = int(np.argmin(rel))
    return float(rel[i]), str(M.CAL[i].date()), {g: float(rel[M.CAL.get_loc(pd.Timestamp(g))]) for g in GIORNI_NOTI}


def misure_conto(serie, fatte, contrib, voci, mis, gruppo):
    anni = M.N / 260
    tot = contrib.sum()
    per_coppia = pd.Series(contrib.sum(axis=0), index=gruppo)
    valute = sorted({v for c in gruppo for v in (c[:3], c[3:])})
    per_valuta = {v: float(per_coppia[[c for c in gruppo if v in (c[:3], c[3:])]].sum()) for v in valute}
    emerg = float(per_coppia[[c for c in gruppo if c in EMERGENTI]].sum())
    return {"operazioni": len(fatte), "operazioni_anno": len(fatte) / anni,
            "medio_prima_pb": float(fatte["lordo"].mean() * 1e4), "medio_dopo_pb": float(fatte["netto"].mean() * 1e4),
            "medio_differenza_pb": float(fatte["differenza"].mean() * 1e4), "medio_scarto_pb": float(fatte["scarto"].mean() * 1e4),
            "medio_interessi_pb": float(fatte["interessi"].mean() * 1e4),
            "anno_differenza": float(voci["differenza"].sum() / anni), "anno_scarto": float(voci["scarto"].sum() / anni),
            "anno_interessi_incassati": float(voci["incassati"].sum() / anni), "anno_interessi_pagati": float(voci["pagati"].sum() / anni),
            "volume_anno": float(fatte["quota"].sum() / anni),
            "quota_ridotte": mis["ridotte"] / max(1, mis["nuove"]), "nuove_a_zero": mis["a_zero"], "segnali": mis["segnali"], "saltati": mis["saltati"],
            "spostamenti": mis["spostamenti"], "leva_apertura": mis["leva_apertura"], "leva_massima": mis["leva_massima"],
            "netta_per_valuta": mis["netta_per_valuta"], "aperte_alla_fine": mis["aperte_alla_fine"],
            "guadagno_somma": float(tot), "da_emergenti": emerg, "per_valuta": per_valuta,
            "giorni_noti": {g: float(serie[pd.Timestamp(g)]) for g in GIORNI_NOTI},
            "giorno_peggiore": [str(serie.idxmin().date()), float(serie.min())]}


def main():
    z, S, _ = M.segnali()
    prep = M.prepara(M.TUTTE)
    risultati = {"commit": COMMIT, "gruppi": {}}
    per_coppia = pd.DataFrame(index=M.TUTTE)
    for nome, gruppo in M.GRUPPI.items():
        serie, extra, sh = {}, {}, {}
        for v in "ABC":
            H, q = M.TENUTA[v], M.QUOTA[v]
            s, fatte, contrib, voci, mis = M.simula(gruppo, S, prep, H, q, M.TETTO)
            controlla_serie(s)
            serie[v], sh[v] = s, sharpe(s)
            extra[v] = misure_conto(s, fatte, contrib, voci, mis, gruppo)
            extra[v]["doppia"] = M.simula(gruppo, S, prep, H, q, M.TETTO, doppia=True)[0]
            if any("TRY" in c for c in gruppo):
                extra[v]["lira"] = M.simula(gruppo, S, prep, H, q, M.TETTO, lira=True)[0]
            coda = "" if nome == "48" else f"_{nome}"
            s.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}{coda}.csv")
            if nome == "48":
                fatte.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False, float_format="%.8f")
                extra[v]["dentro_il_giorno"] = dentro_il_giorno(fatte, s, prep)
                per_coppia[f"contributo_nel_gruppo_{v}_anno"] = pd.Series(contrib.sum(axis=0) / (M.N / 260), index=gruppo)
        risultati["gruppi"][nome] = {}
        for v in "ABC":
            e = esame(serie[v], list(sh.values()))
            x = extra[v]
            for k in ("doppia", "lira"):
                if k in x:
                    y = esame(x[k], list(sh.values()))
                    x[k] = {c: y[c] for c in ("rendimento_annuo", "sharpe", "t_robusto", "probabilita", "discesa_max", "anni_in_perdita", "scritta")}
            risultati["gruppi"][nome][v] = {"esame": e, **x}
            registra(f"gruppo_{nome}", v, e, "conto con le spese di base")
            for k in ("doppia", "lira"):
                if k in x:
                    registra(f"gruppo_{nome}", v, {**e, **x[k]}, f"conto accanto: {k}")
        print(nome, "fatto", pd.Timestamp.now(tz='UTC').strftime("%H:%M:%S"), flush=True)
    sole, esiti = {}, {}
    for c in M.TUTTE:
        s, fatte, contrib, voci, mis = M.simula([c], S, prep, M.TENUTA["A"], 1.0, math.inf)
        sole[c] = s
        esiti[c] = (len(fatte), float(voci["differenza"].sum() / (M.N / 260)), float((voci["incassati"].sum() + voci["pagati"].sum()) / (M.N / 260)),
                    float(fatte["lordo"].mean() * 1e4) if len(fatte) else 0.0, float(fatte["netto"].mean() * 1e4) if len(fatte) else 0.0)
    sh48 = [sharpe(s) for s in sole.values()]
    for c, s in sole.items():
        e = esame(s, sh48)
        registra(f"coppia_{c}", "A", e, "coppia da sola, quota 1, 48 coppie nella probabilità")
        n, dif, inte, prima, dopo = esiti[c]
        riga = {"operazioni": n, "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                "probabilita": e["probabilita"], "anni_in_perdita": len(e["anni_in_perdita"]), "mesi_in_guadagno": e["mesi_in_guadagno"],
                "differenza_anno": dif, "interessi_anno": inte, "medio_prima_pb": prima, "medio_dopo_pb": dopo, "passa": e["passa"]}
        for k, val in riga.items():
            per_coppia.loc[c, k] = val
    pd.DataFrame(sole).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.10f")
    per_coppia.rename_axis("coppia").to_csv(QUI / "per_coppia.csv", float_format="%.6f")
    (QUI / "riassunto.json").write_text(json.dumps(risultati, indent=1, default=float), encoding="utf-8")
    print("finito", pd.Timestamp.now(tz='UTC').strftime("%H:%M:%S"))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        registra("interrotta", "-", None, traceback.format_exc().strip().splitlines()[-1][:200])
        raise
