"""Prova 008: segnale, conto e registro delle versioni. Uso: python3 -m forex.ricerca.prova_008.calcola [prepara|tutto]."""
from __future__ import annotations
import subprocess, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.vault import controlla_serie

QUI = Path(__file__).parent
D = QUI.parent / "dati" / "p008"
VALUTE = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
COPPIA = {c: (c + "USD" if c in ("EUR", "GBP", "AUD", "NZD") else "USD" + c) for c in VALUTE}
VERSO = {c: (1 if COPPIA[c].startswith(c) else -1) for c in VALUTE}     # comprare la valuta = comprare (+1) o vendere (-1) la coppia
BIS = {"USD": "US", "EUR": "XM", "GBP": "GB", "JPY": "JP", "CHF": "CH", "AUD": "AU", "NZD": "NZ", "CAD": "CA", "SEK": "SE", "NOK": "NO"}
OCSE = {"USD": "USA", "EUR": "EA", "GBP": "GBR", "JPY": "JPN", "CHF": "CHE", "AUD": "AUS", "NZD": "NZL", "CAD": "CAN", "SEK": "SWE", "NOK": "NOR"}
TRIMESTRALI = {"inflazione": {"AUD", "NZD"}, "disoccupazione": {"CHF", "NZD"}}
MESI = pd.period_range("2013-01", "2024-12", freq="M")
LEVA, CONTO, FORTE, SEME = 4.0, 10000.0, 3.0, 8


# ---------------------------------------------------------------- dati macroeconomici
def _grezzi():
    c = pd.read_csv(D / "cpi.csv"); c = c[c["FREQ"] == "M"].set_index("REF_AREA")
    t = [x for x in c.columns if len(x) == 7 and x[4] == "-"]
    prezzi = {v: pd.Series(c.loc[a, t].astype(float).to_numpy(), index=pd.PeriodIndex(t, freq="M")).dropna() for v, a in BIS.items()}
    u = pd.concat([pd.read_csv(D / "une.csv"), pd.read_csv(D / "ea.csv")]); u = u[u["ADJUSTMENT"] == "Y"]
    disocc = {}
    for v, a in OCSE.items():
        f = "Q" if v in TRIMESTRALI["disoccupazione"] else "M"
        g = u[(u["REF_AREA"] == a) & (u["FREQ"] == f)].set_index("TIME_PERIOD")["OBS_VALUE"].sort_index()
        i = pd.PeriodIndex(g.index.str.replace("-Q", "Q"), freq=f)
        disocc[v] = pd.Series(g.to_numpy(float), index=i)
    return prezzi, disocc


def tabelle(ritardo_gbr: int = 4) -> dict:
    """Il valore NOTO in ogni mese del segnale (indice = mese d'uso); più alto = meglio."""
    prezzi, disocc = _grezzi(); out = {"inflazione": {}, "disoccupazione": {}}
    for nome, serie in (("inflazione", prezzi), ("disoccupazione", disocc)):
        for v, s in serie.items():
            trim = v in TRIMESTRALI[nome]
            if nome == "inflazione":
                if trim: s = s.groupby(s.index.asfreq("Q")).last()
                x = (s / s.shift(4 if trim else 12) - 1).dropna()
            else:
                x = -s / 100
            if trim:                                            # dal quarto mese dopo la fine del trimestre
                x.index = x.index.asfreq("M", how="end") + 4; lim = None
            else:
                ritardo = ritardo_gbr if (nome == "disoccupazione" and v == "GBP") else 3
                x.index = x.index + ritardo; lim = 6 - ritardo  # oltre 6 mesi di età la valuta esce
            u = x.reindex(MESI)
            out[nome][v] = u.ffill() if lim is None else u.ffill(limit=lim)
    return {k: pd.DataFrame(v) for k, v in out.items()}


def pesi(versione: str, ritardo_gbr: int = 4) -> pd.DataFrame:
    """Pesi delle nove valute (somma dei valori assoluti 4), una riga per mese del segnale 2016-2024."""
    t = tabelle(ritardo_gbr)
    quali = {"A": ["inflazione", "disoccupazione"], "B": ["inflazione"], "C": ["disoccupazione"]}[versione]
    tutti = []
    for nome in quali:
        for k in (1, 3, 6, 12):
            d = (t[nome] - t[nome].shift(k)).round(10).loc["2016-01":"2024-12"]
            r = d.rank(axis=1, method="average"); w = r.sub(r.mean(axis=1), axis=0)
            tutti.append(w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0))
    w = (sum(tutti) / len(tutti))[VALUTE]
    return w.div(w.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0) * LEVA


# ---------------------------------------------------------------- prezzi
def giorni_di_ribilanciamento() -> pd.DatetimeIndex:
    c = dati.calendario(); return pd.DatetimeIndex(pd.Series(c, index=c).groupby(c.to_period("M")).first())


def alle_10(giorni) -> pd.DatetimeIndex:
    return (pd.DatetimeIndex(giorni) + pd.Timedelta(hours=10)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)


def prepara():
    """Dollari per unità di valuta: alle 10:00 (apertura del primo minuto entro 15) e alle 17:00 di ogni giorno."""
    rib = giorni_di_ribilanciamento(); t10 = alle_10(rib); chiusure, dieci, ore = {}, {}, {}
    for v, c in COPPIA.items():
        m = dati.minuti(c); p, q = [], []
        for t in t10:
            f = m.loc[t:t + pd.Timedelta(minutes=14, seconds=59)]
            p.append(float(f["o"].iloc[0]) if len(f) else np.nan); q.append(f.index[0] if len(f) else pd.NaT)
        del m
        g = dati.giorni(c)["c"]
        dieci[v] = pd.Series(p, index=rib) ** VERSO[v]; ore[v] = pd.Series(q, index=rib); chiusure[v] = g ** VERSO[v]
    pd.DataFrame(chiusure).to_parquet(D / "chiusure.parquet"); pd.DataFrame(dieci).to_parquet(D / "alle10.parquet")
    pd.DataFrame(ore).to_parquet(D / "ore10.parquet")


def prezzi():
    return (pd.read_parquet(D / "chiusure.parquet"), pd.read_parquet(D / "alle10.parquet"), pd.read_parquet(D / "ore10.parquet"))


# ---------------------------------------------------------------- il conto
def costo_ordine(c: str, istante, valore: float, forte: float, doppia: float):
    """(differenza, scarto) in dollari di un ordine a mercato del valore dato."""
    d = float(spese.differenza(COPPIA[c], [istante])[0]) / 2 * doppia
    return valore * d * forte, valore * spese.scarto(COPPIA[c]) * forte


def simula(w: pd.DataFrame, doppia: float = 1.0, inizio=None, fine="2024-12-31"):
    chiuse, dieci, ore = prezzi(); cal = set(dati.calendario())
    rib = giorni_di_ribilanciamento(); inizio = pd.Timestamp(inizio or rib[0]); fine = pd.Timestamp(fine)
    tutti = pd.bdate_range(inizio, fine)                       # anche 25/12 e 1/1: le notti contano
    notte = {(c, s): pd.Series(spese.notte(COPPIA[c], tutti, s * VERSO[c]), index=tutti) for c in VALUTE for s in (1, -1)}
    E = prima = CONTO; q = dict.fromkeys(VALUTE, 0.0); S = dict.fromkeys(VALUTE, np.nan)
    voci = ("cambio", "incassati", "pagati", "differenza", "scarto")
    conto = {c: dict.fromkeys(voci, 0.0) for c in VALUTE}; righe, ops, aperte = [], [], {}
    ordini, leva_max, saltati, leva_apertura = 0, 0.0, 0, 0.0

    def muovi(c, voce, x):
        nonlocal E
        E += x; conto[c][voce] += x
        if c in aperte: aperte[c][voce] += x

    def segna(c, prezzo):
        if np.isfinite(prezzo):
            if q[c]: muovi(c, "cambio", q[c] * (prezzo - S[c]))
            S[c] = prezzo

    def chiudi_righe(istante):
        for c, a in aperte.items():
            netto = sum(a[v] for v in voci)
            ops.append({"apertura_utc": a["ora"], "chiusura_utc": istante, "coppia": COPPIA[c], "lato": "comprata" if a["lato"] > 0 else "venduta",
                        "peso": a["valore"] / a["conto"], "netto": netto / a["conto"], **{v: a[v] / a["conto"] for v in voci}})
        aperte.clear()

    for g in tutti:
        if g in rib:
            t10 = alle_10([g])[0]
            for c in VALUTE: segna(c, dieci.at[g, c])
            chiudi_righe(t10)
            base = E
            for c in VALUTE:
                p = dieci.at[g, c]; lavoro = w.loc[g.to_period("M"), c]
                presa = not np.isfinite(p)
                if presa: saltati += 1
                voluta = q[c] if presa else lavoro * base / p
                diff = voluta - q[c]; q[c] = voluta
                if q[c]:
                    aperte[c] = dict(dict.fromkeys(voci, 0.0), ora=t10, conto=base, valore=abs(q[c]) * S[c], lato=np.sign(q[c]) * VERSO[c])
                if abs(diff) * (S[c] if np.isfinite(S[c]) else 0) > 1e-6:
                    ordini += 1
                    dc, sc = costo_ordine(c, ore.at[g, c], abs(diff) * p, FORTE, doppia)
                    muovi(c, "differenza", -dc); muovi(c, "scarto", -sc)
            leva_apertura = max(leva_apertura, sum(abs(q[c]) * S[c] for c in VALUTE if q[c]) / E)
        for c in VALUTE:
            if g in chiuse.index: segna(c, chiuse.at[g, c])
            if q[c]:
                x = float(notte[c, int(np.sign(q[c]))].at[g]) * abs(q[c]) * S[c]
                muovi(c, "incassati" if x > 0 else "pagati", x)
        leva_max = max(leva_max, sum(abs(q[c]) * S[c] for c in VALUTE if q[c]) / E)
        if g == fine:                                          # chiusura di tutto l'ultimo giorno
            t17 = (g + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
            for c in VALUTE:
                if q[c]:
                    dc, sc = costo_ordine(c, t17, abs(q[c]) * S[c], 1.0, doppia); ordini += 1
                    muovi(c, "differenza", -dc); muovi(c, "scarto", -sc)
            chiudi_righe(t17)
        if g in cal:
            r = {"giorno": g, "netto": E / prima - 1}
            for c in VALUTE:
                for v in voci: r[f"{c}_{v}"] = conto[c][v] / prima; conto[c][v] = 0.0
            righe.append(r); prima = E
    d = pd.DataFrame(righe).set_index("giorno")
    return {"serie": d, "operazioni": pd.DataFrame(ops), "ordini": ordini, "leva_max": leva_max, "leva_apertura": leva_apertura, "saltati": saltati, "finale": E}


# ---------------------------------------------------------------- versioni e registro
def registra(riga: dict):
    f = QUI / "varianti.csv"
    colonne = "data_ora_utc versione ritardo_gbr differenza_x commit seme giorni rendimento_annuo sharpe t_robusto probabilita discesa_max ordini esito errore".split()
    pd.DataFrame([riga]).reindex(columns=colonne).to_csv(f, mode="a", header=not f.exists(), index=False)


def tutto():
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    giri = [("A", 4, 1.0), ("B", 4, 1.0), ("C", 4, 1.0), ("A_doppia", 4, 2.0), ("B_doppia", 4, 2.0), ("C_doppia", 4, 2.0), ("A_alla_lettera", 3, 1.0)]
    fatti = {}
    for nome, gbr, x in giri:
        base = {"data_ora_utc": pd.Timestamp.now(tz="UTC").strftime("%F %T"), "versione": nome, "ritardo_gbr": gbr, "differenza_x": x, "commit": commit, "seme": SEME}
        try:
            r = simula(pesi(nome[0], gbr), x); s = r["serie"]["netto"]; controlla_serie(s)
            fatti[nome] = (r, s, base)
        except Exception as e:
            registra(dict(base, errore=f"{type(e).__name__}: {e}")); traceback.print_exc(); raise
    tre = [sharpe(fatti[v][1]) for v in "ABC"]
    for nome, (r, s, base) in fatti.items():
        e = esame(s, tre)
        registra(dict(base, giorni=e["giorni"], rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t_robusto=e["t_robusto"], probabilita=e["probabilita"],
                      discesa_max=e["discesa_max"], ordini=r["ordini"], esito=e["scritta"]))
        s.rename("netto").to_csv(QUI / f"serie_{nome}.csv", float_format="%.10f")
        r["operazioni"].to_csv(QUI / f"operazioni_{nome}.csv", index=False, float_format="%.8f")
        r["serie"].to_parquet(D / f"dettaglio_{nome}.parquet")
        pd.Series({k: r[k] for k in ("ordini", "leva_max", "leva_apertura", "saltati", "finale")}).to_json(D / f"altro_{nome}.json")
        pd.Series(e).to_json(D / f"esame_{nome}.json")


if __name__ == "__main__":
    {"prepara": prepara, "tutto": tutto}[sys.argv[1]]()
