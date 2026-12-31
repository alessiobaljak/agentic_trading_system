"""Motore della prova 311: conto giorno per giorno (V1/V3 con contanti, V2 con lo SPY sotto). Regole in REGOLE.md e AMBIGUITA.md."""
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_311.comune import RICERCA

SEC_TASSA, FINRA, FINRA_MAX, SPY_SCARTO = 20.60e-6, 0.000166, 8.30, 0.0002
CAPITALE, QUOTA, MASSIME, DURATA = 10_000.0, 0.10, 10, 252


def spy():
    s = pd.read_csv(RICERCA / "dati" / "SPY.csv", index_col=0, parse_dates=True)
    s = s[(s.index >= "2015-12-31") & (s.index <= "2024-12-31")]
    r = s["Adj Close"].pct_change()
    notte = (s.Open * s["Adj Close"] / s.Close) / s["Adj Close"].shift(1) - 1
    return pd.DataFrame(dict(r=r, notte=notte, giorno=(1 + r) / (1 + notte) - 1)).iloc[1:]


S = spy()
GIORNI = S.index
TASSO = contanti_giornalieri(GIORNI)
IDX = {g: i for i, g in enumerate(GIORNI)}


def scarto(dollari):
    return 0.0010 if dollari < 1e6 else 0.0005


class Serie:
    """Prezzi grezzi di una serie con dividendi e frazionamenti sulla riga del giorno di stacco (o la prima dopo)."""

    def __init__(self, x, ops):
        d = x.data.to_numpy(); self.giorno = [IDX.get(pd.Timestamp(g)) for g in d]
        tieni = np.array([g is not None for g in self.giorno])
        x = x[tieni]; self.giorno = np.array([g for g in self.giorno if g is not None])
        self.c = x.c_r.to_numpy(float); self.o = x.o_a.to_numpy(float) * self.c / x.c_a.to_numpy(float)
        self.ca = x.c_a.to_numpy(float)
        self.pos = {g: i for i, g in enumerate(self.giorno)}
        self.div = np.zeros(len(x)); self.fatt = np.ones(len(x)); date = x.data.to_numpy()
        self.scorpori = []
        for r in ops.itertuples():
            i = int(np.searchsorted(date, np.datetime64(r.ex_date)))
            if i == 0 or i >= len(x) or (pd.Timestamp(date[i]) - r.ex_date).days > 10:
                continue
            if r.tipo == "cash_dividends":
                self.div[i] += float(r.rate or 0)
            elif r.tipo in ("forward_splits", "reverse_splits", "unit_splits") and r.new_rate and r.old_rate:
                self.fatt[i] *= float(r.new_rate) / float(r.old_rate)
            elif r.tipo == "stock_dividends" and r.rate:
                self.fatt[i] *= 1 + float(r.rate)
            elif r.tipo == "spin_offs":
                self.scorpori.append(i)
        for i in self.scorpori:     # il valore scorporato, ricavato dai prezzi corretti di Alpaca, entra come somma in contanti
            self.div[i] += max(0.0, self.c[i - 1] * self.ca[i] / self.ca[i - 1] - self.c[i] - self.div[i])


def simula(casi, serie, fondo_spy=False):
    """casi: DataFrame con entrata (indice del giorno), col, dollari (mediana al segnale), cik. Rende rendimenti giornalieri e operazioni."""
    per_giorno = {g: x.sort_values("dollari", ascending=False) for g, x in casi.groupby("entrata")}
    cassa, fondo, aperte, fatte, rend, prima = CAPITALE, 0.0, [], [], [], CAPITALE
    conta = dict(saltate_pieno=0, non_aperte=0, senza_barra=0)
    pendenti = []
    for t in range(len(GIORNI)):
        if fondo_spy:
            if t == 0:
                fondo, cassa = cassa / (1 + SPY_SCARTO), 0.0
            else:
                fondo *= 1 + S.notte.iat[t]
        else:
            cassa *= 1 + TASSO.iat[t]
        dopo_apertura = 0.0
        pendenti += [r for r in per_giorno[t].itertuples()] if t in per_giorno else []
        restano = []
        for r in pendenti:
            s = serie[r.col]
            i = s.pos.get(t)
            if i is None:
                if t - r.entrata < 4:
                    restano.append(r)
                else:
                    conta["senza_barra"] += 1
                continue
            if len(aperte) >= MASSIME:
                conta["saltate_pieno"] += 1
                continue
            sc = scarto(r.dollari); px = s.o[i] * (1 + sc)
            disponibile = fondo * (1 - SPY_SCARTO) if fondo_spy else cassa
            n = int(min(QUOTA * prima, disponibile) // px)
            if n < 1:
                conta["non_aperte"] += 1
                continue
            if fondo_spy:
                fondo -= n * px / (1 - SPY_SCARTO) * (1 + SEC_TASSA)
            else:
                cassa -= n * px
            aperte.append(dict(col=r.col, cik=r.cik, n=float(n), costo=n * px, inizio=t, i=i, sc=sc, ultimo=s.c[i], somme=0.0, spese=n * s.o[i] * sc))
        pendenti = restano
        if fondo_spy:
            fondo *= 1 + S.giorno.iat[t]
        incassi = 0.0
        for p in list(aperte):
            s = serie[p["col"]]
            i = s.pos.get(t)
            if i is not None:
                for k in range(p["i"] + 1, i + 1):
                    p["n"] *= s.fatt[k]; q = p["n"] * s.div[k]; incassi += q; p["somme"] += q
                p["i"] = i; p["ultimo"] = s.c[i]
            finita = t >= s.giorno[-1] and s.giorno[-1] < len(GIORNI) - 5
            if t >= p["inizio"] + DURATA or finita:
                lordo = p["n"] * p["ultimo"]
                tasse = lordo * (1 - p["sc"]) * SEC_TASSA + min(p["n"] * FINRA, FINRA_MAX)
                netto = lordo * (1 - p["sc"]) - tasse
                incassi += netto
                fatte.append(dict(cik=p["cik"], col=p["col"], entrata=GIORNI[p["inizio"]], uscita=GIORNI[t], costo=p["costo"], incasso=netto, somme=p["somme"],
                                  rendimento=(netto + p["somme"]) / p["costo"] - 1, sedute=t - p["inizio"], motivo="lascia la borsa" if finita else "252 sedute", spese=p["spese"] + lordo * p["sc"] + tasse))
                aperte.remove(p)
        if fondo_spy:
            fondo += incassi / (1 + SPY_SCARTO) if incassi > 0 else 0.0
            fondo += cassa; cassa = 0.0
        else:
            cassa += incassi
        valore = cassa + fondo + sum(p["n"] * p["ultimo"] for p in aperte)
        rend.append(valore / prima - 1); prima = valore
    for p in aperte:
        v = p["n"] * p["ultimo"]
        fatte.append(dict(cik=p["cik"], col=p["col"], entrata=GIORNI[p["inizio"]], uscita=pd.NaT, costo=p["costo"], incasso=v, somme=p["somme"],
                          rendimento=(v + p["somme"]) / p["costo"] - 1, sedute=len(GIORNI) - 1 - p["inizio"], motivo="aperta a fine 2024", spese=p["spese"]))
    return pd.Series(rend, index=GIORNI), pd.DataFrame(fatte), conta
