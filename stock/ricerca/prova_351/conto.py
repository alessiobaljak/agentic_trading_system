"""Prova 351: il conto da 10.000 $, l'esame e il rimescolato. Uso: python3 -m stock.ricerca.prova_351.conto operazioni | calcola

operazioni: le operazioni di A (servono a scaricare il pozzo del rimescolato), senza stampare rendimenti.
calcola:    versioni A, B, C, informazioni accanto, 100 giri rimescolati, esame; scrive varianti.csv e risultati/."""
import hashlib
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_351.comune import DATI, D, PROVA

INIZIO = pd.Timestamp("2016-04-01")
CAPITALE, QUOTA, POSTI, SEME = 10000.0, 0.40, 5, 351
SPESA_ENTRATA, PER_AZIONE, DEBITO, PRESTITO = 0.0010, 0.0043, 0.0675, 0.03


def tasse(azioni, valore):
    return valore * 20.60e-6 + min(azioni * 0.000166, 8.30)


def calendario():
    g = pd.read_parquet(D / "giornaliere.parquet")
    d = pd.DatetimeIndex(sorted(g[g.simbolo == "SPY"].data))
    return d[d >= INIZIO]


def spy_totale(cal):
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    return s.pct_change().reindex(cal)


def societarie():
    d = pd.read_parquet(D / "societarie.parquet")
    return {k: v for k, v in d.groupby("simbolo")}


def eventi(soc, simbolo, dopo, fino):
    """Per un'azione tenuta dalla sera di `dopo` all'asta di `fino`: (quante azioni diventano, dividendi per azione, società scorporate)."""
    m, div, scorpori = 1.0, 0.0, []
    v = soc.get(simbolo)
    if v is None:
        return m, div, scorpori
    for x in v[(v.ex > dopo) & (v.ex <= fino)].itertuples():
        if x.tipo.startswith("cash_dividend"):
            div += float(x.rate)
        elif x.tipo.startswith(("forward_split", "reverse_split", "unit_split")) and x.old_rate and x.new_rate:
            m *= float(x.new_rate) / float(x.old_rate)
        elif x.tipo.startswith("stock_dividend"):
            m *= 1 + float(x.rate)
        elif x.tipo.startswith("spin_off"):
            scorpori.append((x.nuovo, float(x.new_rate or 0) / float(x.source_rate or 1), x.ex))
    return m, div, scorpori


def zero_se_mai(a):
    """AMBIGUITA 30: nessuna asta mai disponibile (titolo sospeso e uscito dalla borsa) -> valore zero alla seduta dopo."""
    cal = calendario()
    a = a.copy()
    m = a.fonte == "nessuna"
    a.loc[m, "uscita"] = [cal[cal.searchsorted(g, side="right")] for g in a.loc[m, "giorno"]]
    a.loc[m, "prezzo"] = 0.0
    return a


def prepara(s, aste):
    a = zero_se_mai(aste.drop_duplicates(["giorno", "simbolo"]))
    return s.merge(a[["giorno", "simbolo", "uscita", "prezzo"]], on=["giorno", "simbolo"], how="left")


def simula(s, soc, cal, contanti, spesa_entrata=SPESA_ENTRATA, prestito=PRESTITO, scorp=None):
    """s = segnali «ordine» con sotto, limite, lato, uscita, prezzo. Rende (serie giornaliera, operazioni, conteggi)."""
    per_giorno = {}
    s = s.assign(_forza=-(s.lato * s.relativa)).sort_values(["giorno", "t", "_forza", "simbolo"], ascending=[True, True, False, True])
    for r in s.itertuples():
        per_giorno.setdefault(r.giorno, []).append(r)
    conto, aperte, esposto = CAPITALE, [], 0.0
    serie, ops = [], []
    n = {"ordini": 0, "eseguiti": 0, "non_eseguiti": 0, "posti_pieni": 0, "quota_zero": 0, "senza_uscita": 0, "margine_min": np.inf,
         "spese": 0.0, "interessi_debito": 0.0, "prestito": 0.0, "dividendi": 0.0, "scorpori": 0}
    for g in cal:
        prima = conto
        conto += prima * float(contanti.get(g, 0.0)) * max(0.0, 1.0 - esposto)
        chiuse = [p for p in aperte if p["uscita"] <= g]
        aperte = [p for p in aperte if p["uscita"] > g]
        for p in chiuse:
            m, div, sc = eventi(soc, p["simbolo"], p["giorno"], g)
            azioni = p["azioni"] * m
            valore = azioni * p["prezzo_uscita"]
            for nuovo, quota, ex in sc:
                prezzo = (scorp or {}).get((nuovo, ex))
                if prezzo:
                    valore += p["azioni"] * quota * prezzo
                n["scorpori"] += 1
            spese = PER_AZIONE * azioni + (tasse(azioni, valore) if p["lato"] == 1 else 0.0)
            notti = (g - p["giorno"]).days
            debito = p["debito"] * DEBITO * notti / 360
            fitto = p["azioni"] * p["limite"] * prestito * notti / 360 if p["lato"] == -1 else 0.0
            lordo = p["lato"] * (valore - p["azioni"] * p["limite"] + p["azioni"] * div)
            conto += lordo - spese - debito - fitto
            n["spese"] += spese
            n["interessi_debito"] += debito
            n["prestito"] += fitto
            n["dividendi"] += p["lato"] * p["azioni"] * div
            netto = lordo - spese - debito - fitto - p["spese_entrata"]
            ops.append({"giorno": p["giorno"], "t": p["t"], "simbolo": p["simbolo"], "lato": p["lato"], "azioni": p["azioni"],
                        "entrata": p["limite"], "uscita_giorno": g, "uscita": p["prezzo_uscita"], "dividendo": div,
                        "controvalore": p["azioni"] * p["limite"], "spese": p["spese_entrata"] + spese + debito + fitto,
                        "netto": netto, "quota_conto": netto / p["conto_entrata"], "rientro": p["lato"] * (valore / p["azioni"] / p["limite"] - 1),
                        "notti": notti})
        # la sera: ordini nell'ordine in cui arrivano i segnali
        occupati = len(aperte)
        nuove = []
        for r in per_giorno.get(g, []):
            if occupati >= POSTI:
                n["posti_pieni"] += 1
                continue
            azioni = math.floor(QUOTA * conto / r.limite) if conto > 0 else 0
            if azioni < 1:
                n["quota_zero"] += 1
                continue
            occupati += 1
            n["ordini"] += 1
            if r.sotto < 3 * azioni * r.limite:
                n["non_eseguiti"] += 1
                continue
            if pd.isna(r.prezzo):
                n["senza_uscita"] += 1
                continue
            valore = azioni * r.limite
            spese = spesa_entrata * valore + PER_AZIONE * azioni + (tasse(azioni, valore) if r.lato == -1 else 0.0)
            conto -= spese
            n["spese"] += spese
            n["eseguiti"] += 1
            nuove.append({"giorno": g, "t": r.t, "simbolo": r.simbolo, "lato": r.lato, "azioni": azioni, "limite": r.limite,
                          "uscita": r.uscita, "prezzo_uscita": r.prezzo, "spese_entrata": spese, "conto_entrata": conto + spese, "debito": 0.0})
        aperte += nuove
        lunghi = sum(p["azioni"] * p["limite"] for p in aperte if p["lato"] == 1)
        corti = sum(p["azioni"] * p["limite"] for p in aperte if p["lato"] == -1)
        esposto = (lunghi + corti) / conto if aperte else 0.0
        if nuove:
            eccesso = max(0.0, lunghi - conto)
            tot = sum(p["azioni"] * p["limite"] for p in nuove if p["lato"] == 1)
            for p in nuove:
                p["debito"] = eccesso * p["azioni"] * p["limite"] / tot if p["lato"] == 1 and tot else 0.0
            richiesto = 0.25 * lunghi
            for p in aperte:
                if p["lato"] == -1:
                    v, az = p["azioni"] * p["limite"], p["azioni"]
                    richiesto += max(2.5 * az, v) if p["limite"] < 5 else max(5 * az, 0.30 * v)
            n["margine_min"] = min(n["margine_min"], conto / richiesto)
        serie.append(conto / prima - 1)
    return pd.Series(serie, index=cal), pd.DataFrame(ops), n


def mesi(x, c):
    d = pd.DataFrame({"x": x, "c": c.reindex(x.index)}).dropna()
    g = d.groupby(d.index.to_period("M"))
    pieni = [k for k, v in g if len(v) >= 10]
    a = np.array([(1 + g.get_group(k).x).prod() - 1 for k in pieni])
    b = np.array([(1 + g.get_group(k).c).prod() - 1 for k in pieni])
    return {"mesi": len(pieni), "in_guadagno_su_100": round(100 * float((a > 0).mean()), 1), "oltre_interessi_su_100": round(100 * float((a > b + 1e-12).mean()), 1)}


def anni_composti(x, c):
    d = pd.DataFrame({"x": x, "c": c.reindex(x.index)})
    return {int(a): float((1 + v.x).prod() - (1 + v.c).prod()) for a, v in d.groupby(d.index.year)}


def riga(x, ops, n, spy, cont):
    m, ms = E.misure(x), E.misure(spy)
    per = ops.groupby(ops.giorno.dt.year).size() if len(ops) else pd.Series(dtype=int)
    return {"operazioni": len(ops), "annuo": m["annuo_composto"], "annuo_spy": ms["annuo_composto"], "discesa": m["discesa_max"], "discesa_spy": ms["discesa_max"],
            "sharpe": m["sharpe"], "sharpe_spy": ms["sharpe"], "sharpe_oltre_contanti": E.sharpe(x - cont), "finale": float(CAPITALE * (1 + x).prod()),
            "criterio": bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]),
            "operazioni_per_anno": {int(a): int(per.get(a, 0)) for a in range(2016, 2025)},
            "spese_dollari": n["spese"] + n["interessi_debito"] + n["prestito"], **{k: n[k] for k in n if k != "margine_min"},
            "margine_min": None if not np.isfinite(n["margine_min"]) else n["margine_min"],
            "mesi": mesi(x, cont), "mesi_spy": mesi(spy, cont),
            "per_anno": {int(a): [float((1 + v).prod() - 1), float((1 + spy[v.index]).prod() - 1)] for a, v in x.groupby(x.index.year)},
            "per_anno_oltre_contanti_composto": anni_composti(x, cont),
            "rientro_mediano": float(ops.rientro.median()) if len(ops) else None, "rientro_medio": float(ops.rientro.mean()) if len(ops) else None,
            "spese_per_operazione": float((ops.spese / ops.controvalore).mean()) if len(ops) else None,
            "netto_medio_per_operazione": float((ops.netto / ops.controvalore).mean()) if len(ops) else None,
            "netto_senza_i_9_migliori": float(ops.quota_conto.sort_values().iloc[:-9].sum()) if len(ops) > 9 else None,
            "netto_totale_quote": float(ops.quota_conto.sum()) if len(ops) else None}


def scorpori_prezzi(soc, ops_simboli):
    """Prezzo d'apertura delle società scorporate durante una tenuta (di solito nessuna)."""
    from stock.ricerca.prova_351.comune import pagine
    out = {}
    for sim, giorno, fino in ops_simboli:
        for nuovo, _, ex in eventi(soc, sim, giorno, fino)[2]:
            if nuovo and (nuovo, ex) not in out:
                j = pagine("/v2/stocks/bars", {"symbols": nuovo, "timeframe": "1Day", "start": f"{ex:%Y-%m-%d}", "end": f"{ex:%Y-%m-%d}",
                                               "adjustment": "raw", "feed": "sip"}, "bars")
                out[(nuovo, ex)] = j[nuovo][0]["o"] if nuovo in j else None
    return out


def carica():
    s = pd.read_parquet(D / "segnali.parquet")
    s = s[s.stato == "ordine"]
    s = prepara(s, pd.read_parquet(D / "aste.parquet"))
    soc = societarie()
    cal = calendario()
    scorp = scorpori_prezzi(soc, [(r.simbolo, r.giorno, r.uscita) for r in s.itertuples() if pd.notna(r.uscita)])
    return s, soc, cal, contanti_giornalieri(cal), spy_totale(cal).fillna(0.0), scorp


def insiemi(s):
    return {"A": s[s.a & (s.lato == 1)], "B": s[s.a], "C": s[s.lato == 1]}


def operazioni():
    s, soc, cal, cont, spy, scorp = carica()
    _, ops, n = simula(insiemi(s)["A"], soc, cal, cont, scorp=scorp)
    ops[["giorno", "t", "simbolo"]].to_csv(PROVA / "operazioni_A.csv", index=False)
    print("operazioni di A", len(ops), "sere", ops.giorno.nunique(), "ordini", n["ordini"], "non eseguiti", n["non_eseguiti"])


def rimescolato(s, soc, cal, cont, spy, scorp, ops, giri=100):
    pozzo = pd.read_parquet(D / "pozzo.parquet")
    uscite = pd.read_parquet(D / "aste_pozzo.parquet")
    uscite = zero_se_mai(uscite)
    pozzo = pozzo.merge(uscite[["giorno", "simbolo", "uscita", "prezzo"]], on=["giorno", "simbolo"]).dropna(subset=["prezzo"])
    pozzo = pozzo.sort_values(["giorno", "n", "simbolo"])
    casi = [(g, v.to_records(index=False)) for (g, _), v in pozzo.groupby(["giorno", "n"])]
    rng = np.random.default_rng(SEME)
    ms = E.misure(spy)
    righe = []
    for giro in range(giri):
        scelti = []
        for g, v in casi:
            r = v[rng.integers(len(v))]
            scelti.append((g, pd.Timestamp(r["t"]), str(r["simbolo"]), 1, float(r["prezzo_entrata"]), 1e18, -0.03, pd.Timestamp(r["uscita"]), float(r["prezzo"])))
        z = pd.DataFrame(scelti, columns=["giorno", "t", "simbolo", "lato", "limite", "sotto", "relativa", "uscita", "prezzo"])
        x, o, n = simula(z, soc, cal, cont, scorp=scorp)
        m = E.misure(x)
        righe.append({"giro": giro, "annuo": m["annuo_composto"], "discesa": m["discesa_max"], "operazioni": len(o),
                      "rientro_medio": float(o.rientro.mean()), "criterio": bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"])})
    return pd.DataFrame(righe)


def esame_di(x, spy, cont, sh, sh_diff):
    r = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
    diff = x - spy
    rd = E.esame(diff, sharpe_versioni=sh_diff, n_versioni=3)
    iv = r["in_vigore"]
    n = len(x)
    eff = min(iv["giorni_efficaci"], n)
    m, mc = r["misure"], r["confronto_spy"]["misure"]
    capped = {"giorni_efficaci_veri": eff, "t_robusto": m["sharpe"] * math.sqrt(eff / 252),
              "probabilita": E.prob_non_fortuna(m["sharpe"], eff, m["asimmetria"], m["curtosi"]),
              "battere_spy": E.prob_non_fortuna(m["sharpe"], eff, m["asimmetria"], m["curtosi"], soglia_annua=mc["sharpe"])}
    return {"giudizio": giudizio(r), "giorni": n, "giorni_efficaci": iv["giorni_efficaci"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
            "probabilita_con_sconto": r["esame"]["sconto"]["probabilita"], "battere_spy_sharpe": r["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "differenza_con_sconto": rd["esame"]["sconto"]["probabilita"], "sharpe_differenza": rd["misure"]["sharpe"], "con_giorni_veri": capped}


def calcola():
    s, soc, cal, cont, spy, scorp = carica()
    V = insiemi(s)
    prove = {"A": (V["A"], {}), "B": (V["B"], {}), "C": (V["C"], {}),
             "informazione: A con entrata 0,30%": (V["A"], {"spesa_entrata": 0.0030}),
             "informazione: A solo segnali 16:05-16:59": (V["A"][V["A"].t.dt.hour == 16], {}),
             "informazione: B prestito zero": (V["B"], {"prestito": 0.0}),
             "informazione: B prestito 15%": (V["B"], {"prestito": 0.15})}
    ris, serie, opers = {}, {}, {}
    (PROVA / "risultati").mkdir(exist_ok=True)
    for nome, (z, kw) in prove.items():
        x, ops, n = simula(z, soc, cal, cont, scorp=scorp, **kw)
        serie[nome], opers[nome] = x, ops
        ris[nome] = riga(x, ops, n, spy, cont)
        ris[nome]["lati"] = {int(k): int(v) for k, v in ops.lato.value_counts().items()} if len(ops) else {}
    sh = [E.sharpe(serie[k] - cont) for k in "ABC"]
    shd = [E.sharpe(serie[k] - spy) for k in "ABC"]
    for nome in prove:
        ris[nome]["esame"] = esame_di(serie[nome], spy, cont, sh, shd)
    for k in "ABC":
        opers[k].to_csv(PROVA / "risultati" / f"operazioni_{k}.csv", index=False)
    pd.DataFrame({"A": serie["A"], "B": serie["B"], "C": serie["C"], "SPY": spy, "contanti": cont}).to_csv(PROVA / "risultati" / "serie.csv")
    r = rimescolato(s, soc, cal, cont, spy, scorp, opers["A"])
    r.to_csv(PROVA / "risultati" / "rimescolato.csv", index=False)
    ris["rimescolato"] = {"giri": len(r), "criterio_passa": int(r.criterio.sum()), "annuo_mediano": float(r.annuo.median()), "annuo_massimo": float(r.annuo.max()),
                          "rientro_medio_mediano": float(r.rientro_medio.median()), "giri_che_rendono_piu_di_A": int((r.annuo >= ris["A"]["annuo"]).sum())}
    (PROVA / "risultati" / "risultati.json").write_text(json.dumps(ris, indent=1, default=float))
    registra(ris)
    for k in "ABC":
        v = ris[k]
        print(k, "op", v["operazioni"], "annuo %.2f%% spy %.2f%% discesa %.1f%% spy %.1f%% sharpe %.2f" % (100 * v["annuo"], 100 * v["annuo_spy"],
              100 * v["discesa"], 100 * v["discesa_spy"], v["sharpe"]), v["esame"]["giudizio"]["scritta"])
    print("rimescolato:", ris["rimescolato"])


def registra(ris):
    """Registro delle versioni: solo aggiunta."""
    f = PROVA / "varianti.csv"
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    codice = hashlib.sha256(open(__file__, "rb").read() + (PROVA / "segnali.py").read_bytes()).hexdigest()[:12]
    nuovo = not f.exists()
    with open(f, "a") as out:
        if nuovo:
            out.write("ora_utc,versione,codice,seme,operazioni,annuo,annuo_spy,discesa,discesa_spy,sharpe,finale,criterio,esame\n")
        for nome, v in ris.items():
            if nome == "rimescolato":
                continue
            out.write(f'{ora},"{nome}",{codice},{SEME},{v["operazioni"]},{v["annuo"]:.5f},{v["annuo_spy"]:.5f},{v["discesa"]:.5f},'
                      f'{v["discesa_spy"]:.5f},{v["sharpe"]:.4f},{v["finale"]:.2f},{v["criterio"]},"{v["esame"]["giudizio"]["scritta"]}"\n')


if __name__ == "__main__":
    {"operazioni": operazioni, "calcola": calcola}[sys.argv[1]]()
