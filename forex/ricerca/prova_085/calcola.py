"""Le tre versioni (sezione 6): conti, serie, operazioni, risultati per valuta, registro delle varianti."""
from __future__ import annotations
import csv
import json
import subprocess
import warnings
import numpy as np
import pandas as pd
from forex.ricerca import esame
from forex.ricerca.vault import controlla_serie
from forex.ricerca.prova_085 import motore
from forex.ricerca.prova_085.segnali import NOMI, U, VAL, carica, segnali

QUI = motore.RICERCA / "prova_085"
PASSAGGI = motore.RICERCA / "dati" / "p085"
SEME = 85


def pesi_b(m, P):
    """Quote della versione B: dal 2013 alla fine del mese prima, con la spesa fissa della sezione 6."""
    r = m.s[1:] / m.s[:-1] - 1
    spesa = np.r_[[0.0003] * 9, [0.0007] * 5] / 2
    prima = np.concatenate([np.zeros((21, 1, 14)), P[:, :-1]], axis=1)
    serie = (P[:, :-1] * r[None]).sum(2) - (np.abs(P - prima)[:, :-1] * spesa).sum(2)         # [segnale, giorno di decisione]
    w = np.ones((len(m.gg), 21))
    mesi = m.gg.to_period("M")
    corrente = np.ones(21)
    for t in range(len(m.gg)):
        if t and mesi[t] != mesi[t - 1]:
            x = serie[:, : t - 1]                      # l'ultima decisione usata si chiude entro la fine del mese prima
            sd = x.std(axis=1, ddof=1)
            R = np.where(sd > 0, x.mean(axis=1) / np.where(sd > 0, sd, 1) * np.sqrt(260), 0.0)
            T = x.shape[1] / 260
            k = np.clip((T * R + 10 * 0.3) / (T + 10) / 0.3, 0, 2)
            corrente = k * np.sqrt((U ** 2).sum() / ((k * U) ** 2).sum())
        w[t] = corrente
    return w


def obiettivi_c(m, P, S):
    somma = P.sum(0)
    lordo = np.abs(P).sum(0)
    accordo = np.where(lordo > 0, np.abs(somma) / np.where(lordo > 0, lordo, 1), 0.0)
    aperta = np.zeros_like(somma)
    stato = np.zeros(14, bool)
    for t in range(len(m.gg)):
        stato = np.where(stato, accordo[t] >= 0.35, accordo[t] >= 0.50)
        aperta[t] = stato
    anni = m.gg.year <= 2015

    def media(X):
        return float(np.sqrt(np.einsum("ti,tij,tj->t", X, S, X))[anni].mean())

    obiettivo = media(motore.tetti(somma, S))
    basso, alto = 1.0, 2.0
    for _ in range(50):
        meta = (basso + alto) / 2
        basso, alto = (meta, alto) if media(motore.tetti(somma * aperta * meta, S)) < obiettivo else (basso, meta)
    k = (basso + alto) / 2
    return motore.tetti(somma * aperta * k, S), k, media(motore.tetti(somma * aperta * k, S)), obiettivo


def dentro_il_giorno(m, r):
    """La perdita peggiore minuto per minuto contro il conto delle 17:00 del giorno prima."""
    from forex.ricerca import dati
    t0 = r["t0"]
    gg = m.gg[t0:]
    fine = motore.istanti(gg, 17, 0)
    minuti = [dati.minuti(c, range(2016, 2025))["c"] for c in motore.COPPIE14]
    griglia = np.unique(np.concatenate([x.index.values.astype("datetime64[ns]") for x in minuti]))
    giorno = np.searchsorted(fine, griglia, "right")
    griglia, giorno = griglia[giorno < len(gg)], giorno[giorno < len(gg)]
    totale = np.zeros(len(griglia))
    ordini = r["ordini"]
    for j, serie in enumerate(minuti):
        t = serie.index.values.astype("datetime64[ns]")
        i = np.maximum(np.searchsorted(t, griglia, "right") - 1, 0)
        s = serie.to_numpy()[i]
        s = s if motore.DRITTA[j] else 1 / s
        # flussi in ordine di tempo: ordini (al loro minuto) e interessi (alle 17:00)
        suoi = [(m.tau[o[0], j], o[2], -o[2] * o[3]) for o in ordini if o[1] == j]
        E_prima = motore.START * np.r_[1.0, np.cumprod(1 + r["netto"].to_numpy())[:-1]]
        interessi = (r["incassi"][:, j] + r["pagati"][:, j]) * E_prima
        suoi += [(fine[k], 0.0, interessi[k]) for k in np.flatnonzero(interessi)]
        suoi.sort(key=lambda x: x[0])
        quando = np.array([x[0] for x in suoi], dtype="datetime64[ns]")
        unita = np.r_[0.0, np.cumsum([x[1] for x in suoi])]
        cassa = np.r_[0.0, np.cumsum([x[2] for x in suoi])]
        n = np.searchsorted(quando, griglia, "right")
        totale += cassa[n] + unita[n] * s
    E_prima = motore.START * np.r_[1.0, np.cumprod(1 + r["netto"].to_numpy())[:-1]]
    rapporto = (motore.START + totale) / E_prima[giorno] - 1
    i = int(np.argmin(rapporto))
    return float(rapporto[i]), str(pd.Timestamp(griglia[i]))


def operazioni(m, r):
    """Una riga per posizione su una valuta, dall'apertura alla chiusura o all'inversione. Niente prezzi."""
    t0 = r["t0"]
    E_prima = motore.START * np.r_[1.0, np.cumprod(1 + r["netto"].to_numpy())[:-1]]
    fine = motore.istanti(m.gg[t0:], 17, 0)
    righe = []
    for j, val in enumerate(VAL):
        eventi = [(m.tau[o[0], j], 0, o) for o in r["ordini"] if o[1] == j]
        interessi = (r["incassi"][:, j] + r["pagati"][:, j]) * E_prima
        eventi += [(fine[k], 1, interessi[k]) for k in np.flatnonzero(interessi)]
        eventi.sort(key=lambda x: (x[0], x[1]))
        aperta = None
        for quando, tipo, o in eventi:
            if tipo == 1:
                if aperta:
                    aperta["int"] += o
                continue
            t, _, dq, prezzo, q0, q1 = o
            mezzo = m.s[t, j]
            k = max(t - t0, 0)
            E = E_prima[k]
            parti = [(dq, q0, q1)] if q0 * q1 >= 0 or q1 == 0 else [(-q0, q0, 0.0), (q1, 0.0, q1)]
            for d, a, b in parti:
                if a == 0:
                    aperta = {"entrata": quando, "E": E, "lato": int(np.sign(b)) * (1 if motore.DRITTA[j] else -1), "quota": abs(b * mezzo) / E, "massima": 0.0, "flusso": 0.0, "int": 0.0, "spese": 0.0, "ordini": 0}
                aperta["flusso"] += -d * prezzo
                aperta["spese"] += d * (prezzo - mezzo)
                aperta["ordini"] += 1
                aperta["massima"] = max(aperta["massima"], abs(b * mezzo) / E)
                if b == 0 or abs(b) < 1e-7:
                    righe.append((aperta, val, quando, aperta["flusso"] + aperta["int"]))
                    aperta = None
        if aperta:
            q = r["q"][-1, j]
            righe.append((aperta, val, pd.NaT, aperta["flusso"] + aperta["int"] + q * m.s_sera[-1, j]))
    out = [{"entrata_gmt": pd.Timestamp(a["entrata"]), "uscita_gmt": pd.Timestamp(u) if not pd.isna(u) else "", "coppia": motore.COPPIE14[VAL.index(v)], "lato_coppia": a["lato"],
            "quota_entrata": round(a["quota"], 5), "quota_massima": round(a["massima"], 5), "guadagno": round(g / a["E"], 7), "interessi": round(a["int"] / a["E"], 7),
            "spese": round(a["spese"] / a["E"], 7), "ordini": a["ordini"]} for a, v, u, g in righe]
    return pd.DataFrame(out).sort_values(["entrata_gmt", "coppia"])


def riassunto(m, r, sharpe_versioni):
    x = r["netto"]
    e = esame.esame(x, sharpe_versioni)
    anni = x.index.year.to_numpy()
    prezzo = (r["pnl"] + r["costo"] - r["incassi"] - r["pagati"]).sum(1)
    somme = {"prezzo": prezzo, "spese": r["costo"].sum(1), "incassati": r["incassi"].sum(1), "pagati": r["pagati"].sum(1), "netto_somma": r["pnl"].sum(1)}
    per_anno = {n: {int(a): float(v[anni == a].sum()) for a in range(2016, 2025)} for n, v in somme.items()}
    medie = {n: float(v.sum() / len(x) * 260) for n, v in somme.items()}
    return e | {"per_anno_voci": per_anno, "medie_annue": medie, "oscillazione_annua": float(x.std() * np.sqrt(260)), "leva_media": float(r["leva"].mean()), "leva_massima": float(r["leva"].max()),
                "giorno_peggiore": [str(x.idxmin().date()), float(x.min())], "ordini": len(r["ordini"]), "saltati": r["saltati"].groupby(r["saltati"].index.year).sum().to_dict(),
                "rimandati": r["rimandati"].groupby(r["rimandati"].index.year).sum().to_dict()}


def registra(versione, descrizione, esito):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    commit = subprocess.run(["git", "log", "-1", "--format=%h"], capture_output=True, text=True, cwd=str(QUI)).stdout.strip()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "descrizione", "commit", "seme", "esito", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita"])
        e = esito or {}
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), versione, descrizione, commit, SEME, e.get("scritta", "avviata")]
                   + [e.get(k, "") for k in ["sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max"]] + [" ".join(map(str, e.get("anni_in_perdita", [])))])


DESCRIZIONI = {"A": "quote 1 per tutti (quella che si giudica)", "B": "quote imparate dal passato, mese per mese", "C": "solo con accordo fra i segnali"}


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    for v in "ABC":
        registra(v, DESCRIZIONI[v], None)
    d = carica()
    gg, P, I, S = segnali(d)
    m = motore.Mondo()
    w = pesi_b(m, P)
    XC, k, media_c, media_a = obiettivi_c(m, P, S)
    X = {"A": motore.obiettivi(P, S, np.ones(21)), "B": motore.obiettivi(P, S, w), "C": XC}
    conti = {v: motore.conto(m, X[v], registro=True) for v in "ABC"}
    sharpe_versioni = [esame.sharpe(conti[v]["netto"].to_numpy()) for v in "ABC"]
    tutto, valute = {}, []
    for v in "ABC":
        r = conti[v]
        controlla_serie(r["netto"])
        r["netto"].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv", float_format="%.10f")
        e = riassunto(m, r, sharpe_versioni)
        e["dentro_il_giorno"] = dentro_il_giorno(m, r)
        op = operazioni(m, r)
        op.to_csv(QUI / f"operazioni_{v}.csv.gz", index=False)
        e["operazioni"] = len(op)
        e["operazioni_in_guadagno"] = float((op["guadagno"] > 0).mean())
        tutto[v] = e
        registra(v, DESCRIZIONI[v], e)
        for j, c in enumerate(VAL):
            prezzo = (r["pnl"] + r["costo"] - r["incassi"] - r["pagati"])[:, j].sum()
            valute.append({"versione": v, "coppia": motore.COPPIE14[j], "valuta": c, "netto_somma": r["pnl"][:, j].sum(), "prezzo": prezzo, "spese": r["costo"][:, j].sum(),
                           "interessi_incassati": r["incassi"][:, j].sum(), "interessi_pagati": r["pagati"][:, j].sum(), "quota_media": r["quote"][:, j].mean(),
                           "quota_media_assoluta": np.abs(r["quote"][:, j]).mean(), "quota_massima_assoluta": np.abs(r["quote"][:, j]).max()})
    pd.DataFrame(valute).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    tutto["C"]["moltiplicatore"] = [k, media_c, media_a]
    dal = gg >= "2016-01-01"
    tutto["B"]["quote_medie_2016_2024"] = dict(zip(NOMI, np.round(w[dal].mean(0), 2).tolist()))
    (PASSAGGI / "versioni.json").write_text(json.dumps(tutto, indent=1, default=str))
    for v in "ABC":
        e = tutto[v]
        print(v, e["scritta"])
        print("  rend %.4f disc %.4f sharpe %.2f t %.2f p %.2f mesi %.1f" % (e["rendimento_annuo"], e["discesa_max"], e["sharpe"], e["t_robusto"], e["probabilita"], e["mesi_in_guadagno"]))
        print("  anni", {a: round(x * 100, 2) for a, x in e["per_anno"].items()})
        print("  medie", {a: round(x * 100, 2) for a, x in e["medie_annue"].items()}, "leva %.2f/%.2f" % (e["leva_media"], e["leva_massima"]), "ordini", e["ordini"], "oper", e["operazioni"])


if __name__ == "__main__":
    main()
