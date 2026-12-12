"""Revisione avversariale della prova 13 delle azioni (12 dicembre 2026): rifà la parte B senza scrivere nulla nella cartella della prova.
Lanciare dalla radice:  python3 -I stock/revisioni/repro_prova013.py  (stampa al massimo una ventina di righe; esito in stock/revisioni/repro_prova013_esito.json)
Non chiama prova_013.parte_a/parte_b (riscrivono varianti.csv e i risultati): usa solo le funzioni di calcolo."""
import json
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))

import numpy as np
import pandas as pd

from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_001.esame import esame, misure, per_anno

ESITO = Path(__file__).with_name("repro_prova013_esito.json")


def riassunto(x, spy_cc):
    e = esame(x, spy_cc.reindex(x.index))
    m = e["misure"]
    return {"giorni": m["giorni"], "primo": str(x.index[0].date()), "ultimo": str(x.index[-1].date()), "annuo": m["annuo_composto"],
            "sharpe": m["sharpe"], "discesa": m["discesa_max"], "t": e["in_vigore"]["t_robusto"], "p": e["in_vigore"]["probabilita"],
            "anni_media252": e["per_anno"], "anni_composto": e["per_anno_composto"], "neg": e["esame"]["anni_non_positivi"],
            "spy_sharpe": e["confronto_spy"]["misure"]["sharpe"], "p_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"]}


def main():
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    tassi = p13.tassi_da_costi()
    out = {"tassi": tassi}
    serie = {}
    for nome, tt in tassi.items():
        s, salt = p13.serie_notte(tt, notte, elig, scambi)
        serie[nome] = s
        out[nome] = riassunto(s["netto"], spy_cc)
        out[nome]["saltati"] = salt
        # confronto con la serie salvata dalla prova
        f = p13.RIS / f"serie_{nome.split()[0]}.csv"
        if f.exists():
            v = pd.read_csv(f, index_col=0, parse_dates=True)["netto"]
            out[nome]["differenza_max_con_salvata"] = float((v - s["netto"].reindex(v.index)).abs().max())
    lordo = serie["1 C_posizioni"]["lordo"]
    tasse = serie["1 C_posizioni"]["tasse"]
    out["lordo"] = riassunto(lordo, spy_cc)
    out["solo_tasse"] = riassunto(tasse, spy_cc)
    # sensibilità: costo uguale per lato su tutti, in punti base (0,01% = 1 pb)
    sens = {}
    for pb in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0):
        c = pb / 1e4
        s, _ = p13.serie_notte({"top100": (c, c), "altre": (c, c)}, notte, elig, scambi)
        r = riassunto(s["netto"], spy_cc)
        sens[pb] = {k: r[k] for k in ("annuo", "sharpe", "t", "neg")}
    out["sensibilita_costo_per_lato_pb"] = sens
    # variante 1 con i costi ricalcolati usando il prezzo d'asta giornaliero (A = Close / Open giornaliero, regola senza scambio col minuto)
    c = pd.read_csv(p13.RIS / "casi_asta.csv.gz", parse_dates=["giorno"])
    alt = {}
    for nome_rif, finestre in (("come_prova", {"top100": {"ap": "due", "ch": "prima"}, "altre": {"ap": "dopo", "ch": "prima"}}),
                               ("prima_per_tutti", {"top100": {"ap": "prima", "ch": "prima"}, "altre": {"ap": "prima", "ch": "prima"}})):
        tt = {}
        for g in ("top100", "altre"):
            v = {}
            for a in ("ch", "ap"):
                x = c[(c["gruppo"] == g) & (c["asta"] == a) & (c["lato"] != 0) & (c["A"] > 0)].copy()
                modo = finestre[g][a]
                if modo == "due":
                    x = x[(x["n_prima"] >= 2) & (x["n_dopo"] >= 2)]; R = (x["prima"] + x["dopo"]) / 2
                else:
                    x = x[x["n_" + modo] >= 2]; R = x[modo]
                x["v"] = x["lato"] * np.log(x["A"] / R)
                v[a] = max(0.0, float(x.groupby("simbolo")["v"].mean().median()))
            tt[g] = (v["ch"], v["ap"])
        s, _ = p13.serie_notte(tt, notte, elig, scambi)
        alt[nome_rif] = {"tassi": tt, **{k: riassunto(s["netto"], spy_cc)[k] for k in ("annuo", "sharpe", "t", "neg")}}
    out["variante1_A_giornaliero"] = alt
    # concentrazione della variante 1
    x = serie["1 C_posizioni"]["netto"]
    tot = x.sum()
    mesi = x.groupby(x.index.to_period("M")).sum().sort_values(ascending=False)
    out["concentrazione"] = {"quota_5_giorni_migliori": float(x.nlargest(5).sum() / tot), "quota_3_mesi_migliori": float(mesi.iloc[:3].sum() / tot),
                             "mesi_migliori": [str(m) for m in mesi.index[:3]], "senza_2020": riassunto(x[x.index.year != 2020], spy_cc)["sharpe"]}
    # discesa più lunga (giorni di borsa sotto il massimo)
    eq = (1 + x).cumprod(); sotto = eq < eq.cummax()
    lung, cur = 0, 0
    for b in sotto:
        cur = cur + 1 if b else 0; lung = max(lung, cur)
    out["durata_discesa_giorni"] = lung
    # titoli nei corti che oggi Alpaca segna non vendibili allo scoperto o non facili da prendere in prestito (indicatore debole: stato di oggi)
    tit = pd.read_csv(p13.dc.DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False).set_index("simbolo")
    cols = np.array(notte.columns); conteggi = {"corti": 0, "non_vendibili_oggi": 0, "non_facili_oggi": 0, "non_attivi_oggi": 0}
    for i in range(0, len(cal) - 1):
        p = p13.posizioni_di(i, el, sc, sg)
        if not p:
            continue
        for j in p[1]:
            s_ = cols[j]; conteggi["corti"] += 1
            if s_ in tit.index:
                r = tit.loc[s_]
                conteggi["non_vendibili_oggi"] += str(r["vendibile_scoperto"]) != "True"
                conteggi["non_facili_oggi"] += str(r["facile_prestito"]) != "True"
                conteggi["non_attivi_oggi"] += r["stato"] != "active"
    out["corti_prestito"] = conteggi
    ESITO.write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
    for k in ("1 C_posizioni", "2 C_assoluto", "3 controllo metà costi prova 6", "lordo", "solo_tasse"):
        r = out[k]
        print(k, r["giorni"], r["primo"], f"ann {r['annuo']*100:.2f}% Sh {r['sharpe']:.3f} t {r['t']:.2f} p {r['p']:.3f} neg {r['neg']} spy {r['spy_sharpe']:.2f} pspy {r['p_spy']:.2f}",
              "diff", r.get("differenza_max_con_salvata"))
    print("sens", {k: (round(v["sharpe"], 2), len(v["neg"])) for k, v in sens.items()})
    print("A giornaliero", {k: (v["tassi"], round(v["sharpe"], 2), v["neg"]) for k, v in alt.items()})
    print("conc", out["concentrazione"], "durata", lung, "corti", conteggi)


if __name__ == "__main__":
    main()
