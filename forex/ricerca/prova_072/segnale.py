"""Prova 72: cedole, segnale, giri, ore e prezzi. Solo 2016-2024."""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
from forex.ricerca import dati  # noqa: E402

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_072")
TMP = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p072/tmp")
LISTE = {
    "CHF": "NESN.SW NOVN.SW RO.SW UBSG.SW ZURN.SW ABBN.SW CFR.SW SIKA.SW LONN.SW HOLN.SW GIVN.SW SREN.SW SLHN.SW SCMN.SW GEBN.SW PGHN.SW UHR.SW SOON.SW BAER.SW ADEN.SW".split(),
    "SEK": "VOLV-B.ST INVE-B.ST ATCO-A.ST ASSA-B.ST ERIC-B.ST SEB-A.ST SHB-A.ST SWED-A.ST NDA-SE.ST HM-B.ST SAND.ST HEXA-B.ST EVO.ST ESSITY-B.ST TELIA.ST SKF-B.ST ABB.ST AZN.ST ALFA.ST EQT.ST BOL.ST SCA-B.ST SKA-B.ST TEL2-B.ST ELUX-B.ST".split(),
    "EUR": "SAP.DE SIE.DE ALV.DE DTE.DE MBG.DE BMW.DE VOW3.DE BAS.DE BAYN.DE MUV2.DE DHL.DE IFX.DE EOAN.DE RWE.DE DBK.DE TTE.PA MC.PA SAN.PA OR.PA AIR.PA SU.PA AI.PA BNP.PA CS.PA DG.PA EL.PA RMS.PA KER.PA SGO.PA BN.PA ORA.PA ENGI.PA GLE.PA VIV.PA SAN.MC BBVA.MC IBE.MC ITX.MC TEF.MC ENEL.MI ENI.MI ISP.MI UCG.MI G.MI".split(),
}
RITARDO = {"CHF": 2, "SEK": 4, "EUR": 2}
PRINCIPALE = {"CHF": "USDCHF", "SEK": "USDSEK", "EUR": "EURUSD"}
GIORNI = pd.bdate_range("2014-01-01", "2024-12-31")
SVILUPPO = GIORNI[GIORNI >= "2016-01-01"]
VERSIONI = {"A": (0.95, 1), "B": (0.90, 1), "C": (0.95, 5)}


def leggi(simbolo):
    r = json.loads((TMP / f"div_{simbolo}.json").read_text())["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    p = pd.DataFrame({"c": q["close"], "v": q["volume"]}, index=pd.to_datetime(r["timestamp"], unit="s").normalize(), dtype=float)
    p = p[~p.index.duplicated()].sort_index()
    d = sorted((pd.to_datetime(int(v["date"]), unit="s").normalize(), v["amount"]) for v in r.get("events", {}).get("dividends", {}).values())
    assert p.index.max() <= pd.Timestamp("2024-12-31") and (not d or d[-1][0] <= pd.Timestamp("2024-12-31"))
    return p, d


def pagamenti(valuta):
    """Una riga per ogni cedola: tenuta o scartata, con il motivo."""
    righe = []
    for s in LISTE[valuta]:
        p, d = leggi(s)
        taglia = (p.c * p.v).rolling(252, min_periods=60).median()
        for ex, a in d:
            r = {"simbolo": s, "stacco": ex, "motivo": "", "resa": np.nan, "taglia": np.nan, "paga": pd.NaT}
            prima = p.index[p.index < ex]
            if not len(prima) or np.isnan(taglia[prima[-1]]):
                r["motivo"] = "senza storia"
            else:
                r["resa"], r["taglia"] = a / p.c[prima[-1]], taglia[prima[-1]]
                if np.isnan(r["resa"]):
                    r["motivo"] = "chiusura mancante"
                elif not 0 < r["resa"] < 0.25:
                    r["motivo"] = "resa fuori"
            i = GIORNI.searchsorted(ex) + RITARDO[valuta]
            if i < len(GIORNI):
                r["paga"] = GIORNI[i]
            elif not r["motivo"]:
                r["motivo"] = "paga dopo il 2024"
            righe.append(r)
    return pd.DataFrame(righe)


def segnale(valuta, percentile):
    x = pagamenti(valuta)
    x = x[x.motivo == ""]
    D = (x.resa * x.taglia).groupby(x.paga).sum().reindex(GIORNI, fill_value=0.0)
    S = D + D.shift(1).fillna(0)
    return ((S > 0) & (S >= S.rolling(252).quantile(percentile))).reindex(SVILUPPO)


def londra16(giorno):
    return (pd.Timestamp(giorno) + pd.Timedelta(hours=16)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)


class Prezzi:
    """Minuti di una coppia (ora di Greenwich), in vettori."""

    def __init__(self, coppia):
        d = dati.minuti(coppia)
        self.t = d.index.values.astype("datetime64[ns]")
        self.o, self.h, self.l, self.c = (d[k].to_numpy() for k in "ohlc")

    def primo(self, ts):
        i = int(np.searchsorted(self.t, np.datetime64(ts, "ns")))
        return i if i < len(self.t) else None

    def c_e(self, ts):
        i = self.primo(ts)
        return i is not None and self.t[i] < np.datetime64(ts, "ns") + np.timedelta64(5, "m")

    def prima_di(self, ts):
        return float(self.c[int(np.searchsorted(self.t, np.datetime64(ts, "ns"))) - 1])


def giri(lato, tenuta, prezzi):
    """lato: serie -1/0/+1 sui giorni feriali. Ritorna (giri, tentativi di entrata con esito)."""
    giorni = lato.index
    tutti = pd.bdate_range(giorni[0], giorni[-1] + pd.Timedelta(days=30))
    aperto, fatti, tentativi = None, [], []
    for i, t in enumerate(tutti):
        s = int(lato.iloc[i]) if i < len(giorni) else 0
        if aperto:
            if s == aperto["lato"]:
                aperto["fine"] = i + tenuta
                aperto["segnali"] += 1
                continue
            if i < aperto["fine"]:
                continue
            aperto["uscita"] = t
            fatti.append(aperto)
            aperto = None
        if s:
            ok = prezzi.c_e(londra16(t))
            tentativi.append((t, ok))
            if ok:
                aperto = {"lato": s, "entrata": t, "fine": i + tenuta, "segnali": 1}
    assert aperto is None
    return fatti, tentativi
