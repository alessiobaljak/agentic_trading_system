"""Prova 071: lati obiettivo a ogni entrata e conto. Quantità fissa finché il lato non cambia; chiusure alle 17:00 di New York."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
from forex.ricerca import spese
from forex.ricerca.coppie import TUTTE
from segnale import VALUTE, segnali
from prepara import COPPIE, FUORI, PRINCIPALI_A

cal_e = pd.read_parquet(FUORI / "calendario.parquet")
PREZZI = pd.read_parquet(FUORI / "entrate.parquet")
ORE = pd.read_parquet(FUORI / "ore.parquet")
CHIUSURE = pd.read_parquet(FUORI / "chiusure.parquet")
GIORNI = CHIUSURE.index
FINE = (GIORNI[-1] + pd.Timedelta(hours=16, minutes=59)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
D_ENTRATA = {c: spese.differenza(c, pd.DatetimeIndex(cal_e.istante)) for c in COPPIE}
D_FINE = {c: spese.differenza(c, [FINE])[0] for c in COPPIE}
NOTTE = {c: {l: spese.notte(c, GIORNI, l) for l in (1, -1)} for c in COPPIE}


def cambio(valuta: str, riga) -> float:
    """Dollari per un'unità della valuta, da una riga di prezzi di coppie."""
    if valuta == "USD":
        return 1.0
    if valuta + "USD" in riga:
        return riga[valuta + "USD"]
    return 1 / riga["USD" + valuta]


# cambi a ogni entrata (se manca il prezzo, la chiusura del giorno prima) e a ogni chiusura
PREC = CHIUSURE.shift(1).bfill().reindex(cal_e.giorno).set_axis(PREZZI.index)
MARCA = PREZZI.fillna(PREC)
Q_ENTRATA = {v: np.array([cambio(v, r) for r in MARCA.to_dict("records")]) for v in VALUTE + ["USD"]}
Q_CHIUSURA = {v: np.array([cambio(v, r) for r in CHIUSURE.to_dict("records")]) for v in VALUTE + ["USD"]}


def ordine_valute(versione: str) -> pd.DataFrame:
    """Peso +0,5 / -0,5 di ogni valuta (dollaro compreso) a ogni entrata; zero nelle settimane senza segnale."""
    z = segnali(versione).reindex(cal_e.rapporto)
    out = pd.DataFrame(0.0, index=cal_e.index, columns=VALUTE + ["USD"])
    for i, (r, senza) in enumerate(zip(z.to_dict("records"), cal_e.senza)):
        if senza or any(np.isnan(x) for x in r.values()):
            continue
        ordinate = sorted(r, key=lambda v: (-r[v], v))
        for v in ordinate[:3]:
            out.at[i, v] = 0.5
        for v in ordinate[-3:]:
            out.at[i, v] = -0.5
    return out


def lati_gruppo(versione: str) -> pd.DataFrame:
    w = ordine_valute(versione)
    return pd.DataFrame({c: np.sign(w[c[:3]]) if c[3:] == "USD" else -np.sign(w[c[3:]]) for c in PRINCIPALI_A})


def lati_coppia(c: str) -> pd.DataFrame:
    z = segnali("A").reindex(cal_e.rapporto)
    s = np.sign(z[c[:3]] - z[c[3:]]).fillna(0).to_numpy()
    return pd.DataFrame({c: np.where(cal_e.senza, 0.0, s)})


def conto(lati: pd.DataFrame, frazione: float, doppia: float = 1.0, spese_accese: bool = True) -> dict:
    coppie = list(lati.columns)
    L = lati.to_numpy(); acceso = 1.0 if spese_accese else 0.0
    P = PREZZI[coppie].to_numpy(); M = MARCA[coppie].to_numpy(); C = CHIUSURE[coppie].to_numpy(); O = ORE[coppie].to_numpy()
    dent = {c: D_ENTRATA[c] * doppia * acceso for c in coppie}
    sc = {c: spese.scarto(c) * acceso for c in coppie}
    qe = [Q_ENTRATA[c[3:]] for c in coppie]; qc = [Q_CHIUSURA[c[3:]] for c in coppie]
    be = [Q_ENTRATA[c[:3]] for c in coppie]
    n = len(coppie)
    posizioni = [None] * n; cassa = 1.0
    chiuso = np.zeros((n, 5)); prima = np.zeros((n, 5)); prima_conto = 1.0   # lordo, differenza, scarto, tassi, margine
    netti = np.zeros(len(GIORNI)); parti = np.zeros((len(GIORNI), n, 5)); esp = np.zeros((len(GIORNI), len(VALUTE) + 1))
    operazioni, stati = [], []
    saltate = 0; leva_max = 0.0; tassi_pagati = tassi_incassati = 0.0
    entrate_per_giorno = {g: i for i, g in enumerate(cal_e.giorno)}
    nomi = VALUTE + ["USD"]

    def parti_di(p, prezzo, q):
        """Componenti (dollari del conto) di una posizione aperta al prezzo dato, senza i costi di uscita."""
        u, l, pe = p["unita"], p["lato"], p["pe"]
        return np.array([l * (prezzo - pe) * u * q, -(u * pe * p["d"] * q if l > 0 else 0.0), -u * pe * p["s"] * q, p["tassi"], p["margine"]])

    def chiudi(k, prezzo, d_uscita, q, quando):
        p = posizioni[k]; x = parti_di(p, prezzo, q)
        if p["lato"] < 0:
            x[1] -= p["unita"] * prezzo * d_uscita * q
        x[2] -= p["unita"] * prezzo * p["s"] * q
        chiuso[k] += x
        e = p["conto_apertura"]
        operazioni.append({"entrata": p["quando"], "uscita": quando, "coppia": coppie[k], "lato": p["lato"], "quantita": p["nozionale"] / e,
                           "lordo": x[0] / e, "differenza": x[1] / e, "scarto": x[2] / e, "tassi": x[3] / e, "margine": x[4] / e,
                           "netto": x.sum() / e, "notti": p["notti"]})
        posizioni[k] = None
        return x[:3].sum()          # tassi e margine sono già in cassa

    def apri(k, lato, prezzo, d, q, valore, quando):
        nozionale = frazione * valore
        posizioni[k] = {"lato": lato, "unita": nozionale / (prezzo * q), "pe": prezzo, "d": d, "s": sc[coppie[k]], "tassi": 0.0, "margine": 0.0,
                        "nozionale": nozionale, "conto_apertura": valore, "quando": quando, "notti": 0}

    def uscita_di(p, prezzo, q):
        """Prezzo e costi per il valore non ancora realizzato."""
        return parti_di(p, prezzo, q)[:3].sum()

    for j, g in enumerate(GIORNI):
        i = entrate_per_giorno.get(g)
        if i is not None:
            istante = cal_e.istante.iat[i]
            stati.append((istante - pd.Timedelta(microseconds=1), cassa, [dict(p) if p else None for p in posizioni]))
            valore = cassa + sum(uscita_di(p, M[i, k], qe[k][i]) for k, p in enumerate(posizioni) if p)
            da_cambiare = []
            for k in range(n):
                ora_lato = posizioni[k]["lato"] if posizioni[k] else 0
                if L[i, k] == ora_lato:
                    continue
                if np.isnan(P[i, k]):
                    saltate += 1
                    continue
                da_cambiare.append(k)
            for k in da_cambiare:
                if posizioni[k]:
                    cassa += chiudi(k, P[i, k], dent[coppie[k]][i], qe[k][i], pd.Timestamp(O[i, k]))
            for k in da_cambiare:
                if L[i, k] != 0:
                    apri(k, int(L[i, k]), P[i, k], dent[coppie[k]][i], qe[k][i], valore, pd.Timestamp(O[i, k]))
            if da_cambiare:
                lorda = sum(p["unita"] * M[i, k] * qe[k][i] for k, p in enumerate(posizioni) if p)
                dopo = cassa + sum(uscita_di(p, M[i, k], qe[k][i]) for k, p in enumerate(posizioni) if p)
                leva_max = max(leva_max, lorda / dopo)
            stati.append((istante, cassa, [dict(p) if p else None for p in posizioni]))
        for k, p in enumerate(posizioni):           # notte delle 17:00
            if not p or j == len(GIORNI) - 1:
                continue
            c = coppie[k]; val = p["unita"] * C[j, k] * qc[k][j] * acceso
            marg = (NOTTE[c][1][j] + NOTTE[c][-1][j]) / 2; tasso = NOTTE[c][p["lato"]][j] - marg
            p["tassi"] += val * tasso; p["margine"] += val * marg; p["notti"] += int(round(-marg * 360 / spese.MARGINE.get(c[3:], spese.MARGINE.get(c[:3], spese.MARGINE_BASE))))
            cassa += val * (tasso + marg)
            totale = val * (tasso + marg); tassi_pagati += min(totale, 0) / prima_conto; tassi_incassati += max(totale, 0) / prima_conto
        if j == len(GIORNI) - 1:
            for k, p in enumerate(posizioni):
                if p:
                    cassa += chiudi(k, C[j, k], D_FINE[coppie[k]] * doppia * acceso, qc[k][j], FINE)
        attuale = chiuso.copy()
        for k, p in enumerate(posizioni):
            if p:
                attuale[k] += parti_di(p, C[j, k], qc[k][j])
        valore = cassa + sum(uscita_di(p, C[j, k], qc[k][j]) for k, p in enumerate(posizioni) if p)
        parti[j] = (attuale - prima) / prima_conto
        netti[j] = valore / prima_conto - 1
        for k, p in enumerate(posizioni):
            if p:
                c = coppie[k]; espo = p["lato"] * p["unita"] * C[j, k] * qc[k][j] / valore
                esp[j, nomi.index(c[:3])] += espo; esp[j, nomi.index(c[3:])] -= espo
        stati.append(((g + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None), cassa, [dict(p) if p else None for p in posizioni]))
        prima, prima_conto = attuale, valore
    return {"netto": pd.Series(netti, index=GIORNI), "parti": parti, "coppie": coppie, "operazioni": pd.DataFrame(operazioni),
            "esposizione": pd.DataFrame(esp, index=GIORNI, columns=nomi), "saltate": saltate, "leva_max": leva_max,
            "pagati": tassi_pagati, "incassati": tassi_incassati, "stati": stati}
