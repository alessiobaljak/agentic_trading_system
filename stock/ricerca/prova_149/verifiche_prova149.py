"""Verifiche della prova 149. python3 -W ignore -m stock.ricerca.prova_149.verifiche_prova149  (non scrive serie né varianti)."""
import gzip
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_149 import lega as L, prova as P, segnali as G

esiti = []


def vero(nome, ok, nota=""):
    esiti.append(bool(ok))
    print("OK " if ok else "NO ", nome, nota)


def finto():
    """Un titolo su un mercato finto: entra il 1° febbraio all'apertura, sale del 10%, esce dopo 5 sedute."""
    cal = pd.DatetimeIndex(pd.bdate_range("2016-01-04", "2016-03-31"))
    n, i0 = len(cal), cal.get_loc(P.INIZIO)
    C = np.ones(n)
    C[i0 + 1:] = 1.1
    O = C.copy()
    O[i0 + 1] = 1.0
    mk = {1: {"C": C, "O": O, "Cf": C, "ultimo": n - 1, "grezzo": C * 10}}
    sig = pd.DataFrame({"cik": [1], "T": [cal[i0 - 1]], "rapporto": [0.5]})
    uno = (np.ones(n), np.ones(n))
    p = {**P.BASE, "fondo": 0.0, "parte": 1.0, "tenuta": 5}
    sim, ops, _ = P.simula(p, cal, mk, sig, {"SPY": uno, "SSO": uno, "XBI": uno}, np.zeros(n))
    c, t = P.COSTO_AZIONE, P.TASSA_SEC
    atteso = 1 - 0.03 * c + 0.03 * 0.1
    atteso -= 0.03 * 1.1 * (c + t)
    vero("mercato finto: conto finale", abs(float((1 + sim["netto"]).prod()) - atteso) < 1e-12, f"{float((1 + sim['netto']).prod()):.8f} {atteso:.8f}")
    vero("mercato finto: un'operazione di 5 sedute", len(ops) == 1 and ops["giorni"].iloc[0] == 5)


def main():
    finto()
    cal, serie, sig, mk, fo, cont = P.carica()
    tutti = pd.read_csv(L.DATI / "segnali.csv.gz", parse_dates=["T", "filed", "fine"])
    vero("nessuna data dal 2025", max(cal.max(), tutti["T"].max(), tutti["filed"].max()) <= pd.Timestamp("2024-12-31")
         and pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0).index.max() <= "2024-12-31"
         and max(d["c"].dropna().index.max() for d in serie.values()) <= pd.Timestamp("2024-12-31"))
    eta = (sig["T"] - pd.to_datetime(sig["filed"])).dt.days
    vero("bilancio depositato entro la decisione e da non più di 120 giorni", eta.min() >= 0 and eta.max() <= 120, f"{eta.min()}..{eta.max()}")
    vero("data di bilancio prima del deposito", (pd.to_datetime(sig["fine"]) <= pd.to_datetime(sig["filed"])).all())
    # ricalcolo indipendente di cassa netta e valore di borsa su 200 segnali
    s = sig[sig["rapporto"] < 0.75].sample(200, random_state=149)
    male = []
    for r in s.itertuples():
        j = json.load(gzip.open(L.DATI / "fatti" / f"{r.cik}.json.gz", "rt"))
        f, fine = str(r.filed)[:10], str(r.fine)[:10]

        def v(tag):
            x = [y["val"] for y in j["usgaap"].get(tag, []) if y["filed"] == f and y["end"] == fine and "start" not in y]
            return x[0] if x else None
        liq = v("Liabilities")
        if liq is None:
            pn = v("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest") or v("StockholdersEquity")
            liq = (v("Assets") or v("LiabilitiesAndStockholdersEquity")) - pn
        cassa = r.cassa_netta + liq
        grandi = [v(t) or 0 for t in G_TAG]
        if not (0 < cassa <= sum(grandi) + 1) or abs(r.prezzo * r.azioni / r.cassa_netta - r.rapporto) > 1e-6:
            male.append((r.cik, f, cassa, sum(grandi)))
    vero("200 segnali: cassa netta coerente con companyfacts e rapporto rifatto", not male, str(male[:3]))
    sim, ops, _ = P.simula(P.BASE, cal, mk, sig, fo, cont)
    salvata = pd.read_csv(P.RIS / "rendimenti_giornalieri.csv", index_col=0)["V1"].dropna()
    vero("V1 ripetibile", np.allclose(sim["netto"].to_numpy(), salvata.to_numpy(), atol=1e-12))
    primi = set(pd.Series(cal, index=cal).groupby([cal.year, cal.month]).min())
    vero("ingressi solo alla prima seduta del mese", set(pd.to_datetime(ops["ingresso"])) <= primi)
    vero("tenuta non oltre 252 sedute (salvo giorni senza barra)", ops["giorni"].max() <= 260, str(ops["giorni"].max()))
    doppie = 0
    for _, g in ops.sort_values("ingresso").groupby("cik"):
        doppie += sum(b < a for a, b in zip(g["uscita"].iloc[:-1], g["ingresso"].iloc[1:]))
    vero("una posizione per società", doppie == 0)
    vero("ogni ingresso ha il segnale il mese prima", all(
        ((sig["cik"] == o.cik) & (sig["T"] == cal[cal.get_loc(pd.Timestamp(o.ingresso)) - 1]) & (sig["rapporto"] < 0.75)).any() for o in ops.itertuples()))
    vero("nessun debito in V1", sim["cassa"].min() > -0.02, f"{sim['cassa'].min():.4f}")
    # niente sguardo avanti: dati tagliati al 30/6/2020
    k = int(cal.searchsorted(pd.Timestamp("2020-07-01")))
    mk2 = {c: {"C": m["C"][:k], "O": m["O"][:k], "Cf": m["Cf"][:k], "grezzo": m["grezzo"][:k],
               "ultimo": int(np.where(~np.isnan(m["C"][:k]))[0].max()) if (~np.isnan(m["C"][:k])).any() else -1} for c, m in mk.items()}
    sim2, _, _ = P.simula(P.BASE, cal[:k], mk2, sig[sig["T"] < cal[k - 1]], {n: (a[:k], b[:k]) for n, (a, b) in fo.items()}, cont[:k])
    j = int(cal.searchsorted(pd.Timestamp("2020-05-01"))) - int(cal.searchsorted(P.INIZIO))
    scarto = float(np.abs(sim2["netto"].to_numpy()[:j] - sim["netto"].to_numpy()[:j]).max())
    vero("motore senza sguardo avanti fino al 30/4/2020", scarto < 1e-12, f"{scarto:.1e}")
    # 12 operazioni rifatte con barre riscaricate (solo quelle senza dividendi né raggruppamenti corretti a mano)
    corr = set(pd.read_csv(P.RIS / "raggruppamenti_corretti.csv")["cik"])
    leg = pd.read_csv(P.RIS / "legami.csv", dtype={"al": str, "simbolo": str}, keep_default_na=False)
    leg = leg[leg["confermato"] & ~leg["scartato_conteso"]]
    unici = leg.groupby("cik").size()
    c = ops[(ops["motivo"] == "scadenza") & ~ops["cik"].isin(corr) & ops["cik"].isin(unici[unici == 1].index)]
    scarti = []
    for o in c.sample(12, random_state=149).itertuples():
        r = leg[leg["cik"] == o.cik].iloc[0]
        a = f"{r['al'][:4]}-{r['al'][4:6]}-{r['al'][6:]}"
        b = pd.DataFrame(L.barre(r["simbolo"], a, "all"))
        b.index = pd.to_datetime(b["t"].str[:10])
        resa = b.at[pd.Timestamp(o.uscita), "o"] * (1 - P.COSTO_AZIONE - P.TASSA_SEC) / (b.at[pd.Timestamp(o.ingresso), "o"] * (1 + P.COSTO_AZIONE)) - 1
        scarti.append((r["simbolo"], round(float(resa), 4), round(float(o.resa), 4)))
    peggio = max(abs(a - b) / (1 + abs(b)) for _, a, b in scarti)
    vero("12 operazioni rifatte con barre riscaricate", peggio < 0.01, f"scarto massimo {peggio:.4f} {scarti[:4]}")
    var = pd.read_csv(P.QUI / "varianti.csv")
    vero("varianti registrate", {"V1", "V2", "V3", "V4", "V5", "V6"} <= set(var["variante"]), f"{len(var)} righe")
    print(f"{sum(esiti)} passate, {len(esiti) - sum(esiti)} fallite")


G_TAG = ["CashAndCashEquivalentsAtCarryingValue", "Cash", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents",
         "CashCashEquivalentsAndShortTermInvestments", "ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesCurrent",
         "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent",
         "HeldToMaturitySecuritiesCurrent", "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent"]

if __name__ == "__main__":
    main()
