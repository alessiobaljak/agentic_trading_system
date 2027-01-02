"""Prova 357: le tre versioni, le informazioni accanto e l'esame. Ogni giro si aggiunge a varianti.csv (anche se finisce con un errore)."""
import json, math, sys, time, traceback
from pathlib import Path
import numpy as np
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_357")
sys.path.insert(0, str(QUI))
sys.path.insert(0, "/home/user/agentic_trading_system")
import conto as C
from stock.ricerca.prova_001.esame import esame, prob_non_fortuna, sharpe
from stock.ricerca.giudizio import giudizio

REG = QUI / "varianti.csv"
CAMPI = ["ora_utc", "versione", "tipo", "tenuta", "prestito", "titoli", "operazioni", "annuo", "discesa", "sharpe_252", "annuo_spy", "discesa_spy", "esito"]


def registra(**k):
    if not REG.exists():
        REG.write_text(",".join(CAMPI) + "\n")
    with REG.open("a") as f:
        f.write(",".join(str(k.get(c, "")).replace(",", ";") for c in CAMPI) + "\n")


def ora():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def main():
    casi, iwm = C.carica_casi()
    elenco = pd.read_csv(C.RIC / "dati" / "titoli_alpaca.csv")
    si = set(elenco[elenco.vendibile_scoperto].simbolo)
    prestabili = [k for k in casi if k["sim"] in si]
    spy = C.spy_misure()
    giri = [(n, "versione", t, 0.03, casi, "tutti") for n, t in C.TENUTE.items()]
    for n, t in C.TENUTE.items():
        giri += [(n, "informazione", t, 0.0, casi, "tutti"), (n, "informazione", t, 0.15, casi, "tutti"), (n, "informazione", t, 0.03, prestabili, "solo vendibili oggi")]
    out = {"spy": {k: v for k, v in spy.items() if k != "r"}, "casi": len(casi), "prestabili": len(prestabili), "giri": []}
    ris = {}
    for nome, tipo, tenuta, prest, L, quali in giri:
        try:
            z = C.conto(L, iwm, tenuta, prest)
            m = C.misure(z["E"])
        except Exception as e:
            registra(ora_utc=ora(), versione=nome, tipo=tipo, tenuta=tenuta, prestito=prest, titoli=quali, esito=f"errore: {type(e).__name__}")
            raise
        riga = dict(versione=nome, tipo=tipo, prestito=prest, titoli=quali, operazioni=len(z["fatte"]), annuo=m["annuo"], discesa=m["discesa"],
                    sharpe=m["sharpe"], sharpe_oltre=m["sharpe_oltre"], mesi=m["mesi"], salta=z["salta"], spese=z["spese"], interessi=z["interessi"],
                    forzate=z["forzate"], vend_medio=float(z["vend"].mean()), vend_max=float(z["vend"].max()),
                    lordo_max=float((z["vend"] + z["comp"]).max()), comp_medio=float(z["comp"].mean()),
                    criterio=bool(m["annuo"] > spy["annuo"] and m["discesa"] >= spy["discesa"]), finale=float(z["E"].iloc[-1]))
        out["giri"].append(riga)
        if tipo == "versione":
            ris[nome] = (z, m)
        registra(ora_utc=ora(), versione=nome, tipo=tipo, tenuta=tenuta, prestito=prest, titoli=quali, operazioni=len(z["fatte"]), annuo=round(m["annuo"], 5),
                 discesa=round(m["discesa"], 5), sharpe_252=round(m["sharpe"], 3), annuo_spy=round(spy["annuo"], 5), discesa_spy=round(spy["discesa"], 5),
                 esito="passa il criterio" if riga["criterio"] else "non passa il criterio")

    sh_v = [m["sharpe_oltre"] for _, m in ris.values()]
    diff = {n: m["r"] - C.SPY for n, (_, m) in ris.items()}
    sh_d = [sharpe(d) for d in diff.values()]
    out["esame"] = {}
    for n, (z, m) in ris.items():
        e = esame(m["r"], confronto=C.SPY, contanti=C.TASSO, sharpe_versioni=sh_v, n_versioni=3)
        d = esame(diff[n], sharpe_versioni=sh_d, n_versioni=3)
        iv = e["in_vigore"]; ne = min(iv["giorni_efficaci"], len(m["r"])); ms = e["confronto_spy"]["misure"]; x = e["misure"]
        comp = (1 + m["r"]).groupby(m["r"].index.year).prod() - (1 + C.TASSO).groupby(C.TASSO.index.year).prod()
        anni = {}
        for a in comp.index:
            s = m["r"].index.year == a
            anni[int(a)] = dict(conto=float((1 + m["r"][s]).prod() - 1), spy=float((1 + C.SPY[s]).prod() - 1), oltre=e["per_anno_composto"][a],
                                somma=e["per_anno"][a], conto_meno_interessi=float(comp[a]),
                                venduti=float(z["pnl_v"][s].iloc[-1] - (z["pnl_v"][z["pnl_v"].index.year < a].iloc[-1] if a > 2016 else 0)),
                                iwm=float(z["pnl_i"][s].iloc[-1] - (z["pnl_i"][z["pnl_i"].index.year < a].iloc[-1] if a > 2016 else 0)),
                                chiuse=sum(1 for f in z["fatte"] if C.CAL[f["uscita"]].year == a))
        out["esame"][n] = dict(
            giudizio=giudizio(e), t=iv["t_robusto"], t_capato=x["sharpe"] * math.sqrt(ne / 252), giorni_eff=iv["giorni_efficaci"], giorni=len(m["r"]),
            t_65=e["controllo_65_ritardi"]["t_robusto"], prob_sconto=e["esame"]["sconto"]["probabilita"],
            prob_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            prob_spy_capata=prob_non_fortuna(x["sharpe"], ne, x["asimmetria"], x["curtosi"], soglia_annua=ms["sharpe"]),
            prob_diff=d["esame"]["sconto"]["probabilita"], sharpe_oltre=x["sharpe"], sharpe_spy_oltre=ms["sharpe"], anni=anni,
            anni_composti_in_perdita=[a for a, q in anni.items() if not q["oltre"] > 0],
            anni_conto_meno_interessi=[a for a, q in anni.items() if not q["conto_meno_interessi"] > 0])
    z = ris["A"][0]
    out["operazioni_A"] = [dict(sim=f["sim"], entrata=str(C.CAL[f["entrata"]].date()), uscita=str(C.CAL[f["uscita"]].date()),
                                titolo=f["reso_titolo"], iwm=f["reso_iwm"], forzata=f["forzata"]) for f in z["fatte"]]
    (C.DATI / "risultati.json").write_text(json.dumps(out, indent=1, default=str))
    for g in out["giri"]:
        print(g["versione"], g["prestito"], g["titoli"][:4], g["operazioni"], f'{g["annuo"]:.4f} {g["discesa"]:.4f} {g["sharpe"]:.2f}', g["criterio"])
    print("SPY", f'{spy["annuo"]:.4f} {spy["discesa"]:.4f} {spy["sharpe"]:.2f}')


main()
