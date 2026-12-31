"""Prova 312: conto, esame, rimescolato. Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_312/prova.py [--controllo]
--controllo si ferma ai dati (mancanti, sospesi), senza nessun rendimento."""
import json
import math
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca import vault  # noqa: E402
from stock.ricerca.contanti import contanti_giornalieri  # noqa: E402
from stock.ricerca.giudizio import giudizio  # noqa: E402
from stock.ricerca.prova_001 import esame as E  # noqa: E402

DATI = QUI.parent / "dati"
P = DATI / "p312"
SEC, TAF, TAF_MAX, CAT, AZIONE = 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
ENTRA, ESCI, PRESTITO = 0.0030, 0.0005, 0.03
INIZIALE = 10000.0
warnings.filterwarnings("ignore", category=FutureWarning)


def prepara():
    """Una riga per caso: prezzi d'entrata, uscita, stato del dato."""
    c = pd.read_csv(P / "casi.csv", keep_default_na=False)
    c = c[c.scaffale | (c.salto >= 0.20)].copy()
    c["giorno"] = c.data.str[:10]
    m = pd.read_parquet(P / "minuti.parquet")
    m = m[m.simbolo != ""]
    assert m.giorno.max() <= "2024-12-31"
    k = ["simbolo", "giorno"]
    rif = None
    if (P / "minuti_ripiego.parquet").exists():
        rif = set(zip(*[pd.read_parquet(P / "minuti_ripiego.parquet")[z] for z in k]))
    def unisci(base, nome):
        """Per i casi rifatti senza asof valgono solo i dati rifatti (AMBIGUITA.md, punto 12)."""
        if rif is None:
            return base
        base = base[[z not in rif for z in zip(base.simbolo, base.giorno)]]
        return pd.concat([base, pd.read_parquet(P / nome)], ignore_index=True)
    m = unisci(m, "minuti_ripiego.parquet")
    c = c.join(m.groupby(k).size().rename("barre"), on=k)
    for hm, nome in (("09:31", "e931"), ("09:35", "e935"), ("10:00", "e1000")):
        c = c.join(m[m.ora == hm].drop_duplicates(k).set_index(k).o.rename(nome), on=k)
    a = unisci(pd.read_parquet(P / "aste.parquet"), "aste_ripiego.parquet").set_index(k).chiusura_asta
    c = c.join(a, on=k)
    u = unisci(pd.read_parquet(P / "ultimi.parquet"), "ultimi_ripiego.parquet")
    u = u[u.simbolo != ""].sort_values("ora").groupby(k).c.last().rename("ultimo")
    c = c.join(u, on=k)
    # primo prezzo successivo per i sospesi
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "dollari"],
                        filters=[("data", "<=", pd.Timestamp("2024-12-31")), ("col", "in", list(c.col.unique()))])
    b = b[b.dollari > 0].sort_values(["col", "data"])
    g = b.groupby("col")
    b["dopo"] = b.c_r * g.o_a.shift(-1) / b.c_a
    b["giorno_dopo"] = g.data.shift(-1)
    b["giorno"] = b.data.dt.strftime("%Y-%m-%d")
    c = c.merge(b[["col", "giorno", "dopo", "giorno_dopo"]], on=["col", "giorno"], how="left")
    asta = c.chiusura_asta.notna()
    scambia = ~asta & c.ultimo.notna()
    c["uscita"] = np.where(asta, c.chiusura_asta, np.where(scambia, c.c_r, c.dopo))
    c["come"] = np.where(asta, "asta", np.where(scambia, "chiusura del giorno", "sospeso"))
    c["giorni_prestito"] = 1
    s = c.come == "sospeso"
    c.loc[s, "giorni_prestito"] = (pd.to_datetime(c.loc[s, "giorno_dopo"]) - pd.to_datetime(c.loc[s, "giorno"])).dt.days.fillna(1).astype(int) + 1
    altro = (asta & ((c.chiusura_asta / c.c_r - 1).abs() > 0.25)) | (scambia & ((c.ultimo / c.c_r - 1).abs() > 0.25))
    c["stato"] = np.where(c.barre.isna(), "senza barre", np.where(altro, "altro titolo", np.where(c.uscita.isna(), "senza uscita", "buono")))
    return c


def conto(casi, giorni, cassa, col="e935", entra=ENTRA, esci=ESCI, prestito=PRESTITO):
    """casi: righe buone di una versione. Rende serie giornaliera totale e tabella delle operazioni."""
    casi = casi[casi[col].notna()].sort_values(["giorno", "med"], ascending=[True, False]).groupby("giorno").head(10)
    per = {}
    for r in zip(casi.giorno, casi[col].to_numpy(float), casi.uscita.to_numpy(float), casi.giorni_prestito.to_numpy(float), casi.facile, casi.index):
        per.setdefault(r[0], []).append(r[1:])
    eq, x, op, margine, pieno = INIZIALE, [], [], 0, []
    for g, rf in zip(giorni, cassa.to_numpy(float)):
        pnl = mantenimento = venduto = 0.0
        for p, q, gg, facile, i in per.get(g.strftime("%Y-%m-%d"), []):
            n = math.floor(0.1 * eq / p) if eq > 0 else 0
            if n < 1:
                continue
            ricavo = n * p * (1 - entra)
            v = ricavo - n * q * (1 + esci) - 2 * n * (AZIONE + CAT) - ricavo * SEC - min(TAF * n, TAF_MAX) - n * p * prestito * gg / 360
            pnl += v
            venduto += n * p
            mantenimento += max(5.0 * n if q >= 5 else 2.5 * n, (0.30 if q >= 5 else 1.0) * n * q)
            op.append((i, g, v / eq, v / (n * p), 1 - q / p, facile))
        r = rf + pnl / eq if eq > 0 else 0.0
        r = max(r, -1.0)
        margine += int(mantenimento > 0 and eq * (1 + r) < mantenimento)
        if venduto:
            pieno.append(venduto / eq)
        eq *= 1 + r
        x.append(r)
    o = pd.DataFrame(op, columns=["i", "giorno", "sul_conto", "netto", "lordo", "facile"])
    o.attrs.update(margine=margine, venduto=float(np.mean(pieno)) if pieno else 0.0, finale=eq)
    return pd.Series(x, index=giorni), o


def misure(x):
    eq = np.cumprod(1 + x.to_numpy())
    pieno = np.concatenate([[1.0], eq])
    return float(eq[-1] ** (252 / len(x)) - 1), float((pieno / np.maximum.accumulate(pieno) - 1).min())


def criterio(x, spy):
    a, d = misure(x)
    sa, sd = misure(spy)
    return bool(a > sa and d >= sd)


def riga(x, o, spy, cassa):
    a, d = misure(x)
    anni = sorted(set(x.index.year))
    somma = {y: float((x - cassa)[x.index.year == y].mean() * 252) for y in anni}
    comp = {y: float((1 + x[x.index.year == y]).prod() - (1 + cassa[cassa.index.year == y]).prod()) for y in anni}
    return {"operazioni": len(o), "annuo": a, "discesa": d, "sharpe": E.sharpe(x - cassa), "sharpe_grezzo": E.sharpe(x), "finale": o.attrs["finale"],
            "criterio": criterio(x, spy), "anni_somma": somma, "anni_composto": comp, "venduto_medio": o.attrs["venduto"], "margine": o.attrs["margine"],
            "medio_lordo": float(o.lordo.mean()) if len(o) else 0.0, "medio_netto": float(o.netto.mean()) if len(o) else 0.0}


def main():
    c = prepara()
    v1 = c[c.scaffale & (c.salto >= 0.20)]
    stati = v1.stato.value_counts().to_dict()
    manca = 1 - stati.get("buono", 0) / len(v1)
    senza935 = int(((v1.stato == "buono") & v1.e935.isna()).sum())
    print("V1 casi", len(v1), stati, "quota mancante", round(manca, 4), "senza barra 9:35", senza935,
          "uscite", v1[v1.stato == "buono"].come.value_counts().to_dict())
    print("per anno mancanti", v1[v1.stato != "buono"].giorno.str[:4].value_counts().sort_index().to_dict())
    print("controllo entrata/apertura, percentili", v1.e935.div(v1.apertura_vera).quantile([0, .01, .5, .99, 1]).round(2).tolist())
    c.to_csv(P / "casi_prezzi.csv", index=False)
    if "--controllo" in sys.argv:
        return
    if manca > 0.05:
        print("FERMO: mancano oltre il 5% dei casi")
        return
    buoni = c[c.stato == "buono"]
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    spy = vault.taglia(y).pct_change().loc["2016-02-01":"2024-12-31"]
    giorni = spy.index
    cassa = contanti_giornalieri(giorni)
    sh = buoni[buoni.scaffale]
    V = {"V1": sh[sh.salto >= 0.20], "V2": sh[sh.salto >= 0.15], "V3": sh[sh.salto >= 0.30]}
    X = {k: conto(v, giorni, cassa) for k, v in V.items()}
    fuori = {"giorni": len(giorni), "spy": dict(zip(("annuo", "discesa"), misure(spy)), sharpe=E.sharpe(spy - cassa), sharpe_grezzo=E.sharpe(spy),
                                                anni={a: float((1 + spy[spy.index.year == a]).prod() - 1) for a in sorted(set(giorni.year))}),
             "dati": {"v1": len(v1), "stati": stati, "mancanti": manca, "senza935": senza935, "uscite": v1[v1.stato == "buono"].come.value_counts().to_dict()}}
    fuori["versioni"] = {k: riga(x, o, spy, cassa) for k, (x, o) in X.items()}
    sv = [E.sharpe(x - cassa) for x, _ in X.values()]
    sd = [E.sharpe(x - spy) for x, _ in X.values()]
    for k, (x, _) in X.items():
        r = E.esame(x, confronto=spy, contanti=cassa, sharpe_versioni=sv, n_versioni=3)
        d = E.esame(x - spy, contanti=cassa * 0, sharpe_versioni=sd, n_versioni=3)
        n = min(r["in_vigore"]["giorni_efficaci"], len(x))
        m = r["misure"]
        t = m["sharpe"] * math.sqrt(n / 252)
        pb = E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"])
        fuori["versioni"][k]["esame"] = {"giudizio": giudizio(r), "t": r["in_vigore"]["t_robusto"], "t_tetto": t, "giorni_efficaci": r["in_vigore"]["giorni_efficaci"],
                                         "prob_scontata": r["esame"]["sconto"]["probabilita"], "prob_batte_sharpe": r["confronto_spy"]["probabilita_di_battere_lo_spy"],
                                         "prob_batte_sharpe_tetto": pb, "prob_differenza": d["esame"]["sconto"]["probabilita"]}
    # informazioni sulla V1
    base = V["V1"]
    info = {"spese README (0,05% e 0)": conto(base, giorni, cassa, entra=0.0005, esci=0.0),
            "spese doppie (0,60% e 0,10%)": conto(base, giorni, cassa, entra=0.006, esci=0.001),
            "entrata 0,10%": conto(base, giorni, cassa, entra=0.001), "entrata 1%": conto(base, giorni, cassa, entra=0.01),
            "prestito zero": conto(base, giorni, cassa, prestito=0.0), "prestito 15%": conto(base, giorni, cassa, prestito=0.15),
            "senza modulo di scaffale": conto(buoni[~buoni.scaffale & (buoni.salto >= 0.20)], giorni, cassa),
            "solo facili da prestare": conto(base[base.facile], giorni, cassa),
            "entrata 9:31": conto(base, giorni, cassa, col="e931"), "entrata 10:00": conto(base, giorni, cassa, col="e1000")}
    o1 = X["V1"][1]
    info["senza i cinque casi migliori"] = conto(base.drop(index=o1.nlargest(5, "sul_conto").i), giorni, cassa)
    fuori["informazioni"] = {k: riga(x, o, spy, cassa) for k, (x, o) in info.items()}
    fuori["v1_non_facili"] = {"operazioni": int((~o1.facile).sum()), "su": len(o1), "medio_netto_facili": float(o1[o1.facile].netto.mean()), "medio_netto_non_facili": float(o1[~o1.facile].netto.mean())}
    fuori["v1_per_anno"] = {int(a): {"operazioni": len(z), "medio_lordo": float(z.lordo.mean()), "medio_netto": float(z.netto.mean())} for a, z in o1.groupby(o1.giorno.dt.year)}
    fuori["v1_peggiori"] = o1.netto.nsmallest(5).round(3).tolist()
    # rimescolato
    u = pd.read_parquet(P / "universo.parquet")
    u = u[u.scaffale & (u.salto < 0.20) & (u.apertura_vera > 0)].copy()
    u["uscita"] = u.apertura_vera * u.c_a / u.o_a
    u["giorno"] = u.data.dt.strftime("%Y-%m-%d")
    u["mese"] = u.giorno.str[:7]
    mesi = {k: (z.giorno.to_numpy(), z.apertura_vera.to_numpy(), z.uscita.to_numpy(), z.med.to_numpy(), z.facile.to_numpy()) for k, z in u.groupby("mese")}
    per_giorno = {k: {g: np.flatnonzero(v[0] == g) for g in np.unique(v[0])} for k, v in mesi.items()}
    veri = base.loc[o1.i].giorno.str[:7].to_numpy()
    rng = np.random.default_rng(312)
    passa, annui = 0, []
    for _ in range(100):
        R = []
        for me in veri:
            gg = list(per_giorno[me])
            g = gg[rng.integers(len(gg))]
            j = per_giorno[me][g][rng.integers(len(per_giorno[me][g]))]
            v = mesi[me]
            R.append((g, v[1][j], v[2][j], v[3][j], 1, v[4][j]))
        x, _o = conto(pd.DataFrame(R, columns=["giorno", "e935", "uscita", "med", "giorni_prestito", "facile"]), giorni, cassa)
        passa += criterio(x, spy)
        annui.append(misure(x)[0])
    fuori["rimescolato"] = {"passa": int(passa), "annuo_mediano": float(np.median(annui)), "annuo_massimo": float(max(annui))}
    (P / "esiti.json").write_text(json.dumps(fuori, indent=1, ensure_ascii=False, default=float))
    pd.DataFrame({k: x for k, (x, _) in X.items()}).assign(spy=spy, contanti=cassa).to_csv(QUI / "serie.csv")
    registro(fuori)
    print("fatto")


def registro(f):
    """Sola aggiunta."""
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S")
    soglie = {"V1": 0.20, "V2": 0.15, "V3": 0.30}
    R = [(k, "versione", soglie[k], v) for k, v in f["versioni"].items()] + [(k, "informazione (V1)", 0.20, v) for k, v in f["informazioni"].items()]
    d = pd.DataFrame([{"ora": ora, "nome": k, "tipo": t, "soglia": s, "operazioni": v["operazioni"], "annuo": round(v["annuo"], 4), "discesa": round(v["discesa"], 4),
                       "sharpe_oltre_contanti": round(v["sharpe"], 3), "spy_annuo": round(f["spy"]["annuo"], 4), "criterio": v["criterio"],
                       "esame": v.get("esame", {}).get("giudizio", {}).get("scritta", "")} for k, t, s, v in R])
    file = QUI / "varianti.csv"
    d.to_csv(file, mode="a", header=not file.exists(), index=False)


if __name__ == "__main__":
    main()
