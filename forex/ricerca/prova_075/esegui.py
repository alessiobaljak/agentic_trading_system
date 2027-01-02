"""Il calcolo intero: versioni A, B, C sulle 28, la A sulle altre 20 e su ogni coppia da sola, conti a parte. Registra ogni versione in varianti.csv."""
import json
import time
import traceback
import numpy as np
import pandas as pd
from pathlib import Path
from forex.ricerca import esame as es
from forex.ricerca.prova_075 import motore as mo
from forex.ricerca.prova_075 import segnali as sg

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_075")
REG = QUI / "varianti.csv"


def registra(versione, coppie, r=None, e=None, errore=""):
    riga = {"ora_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), "versione": versione, "coppie": coppie}
    for k in ("sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "mesi_in_guadagno"):
        riga[k] = "" if e is None else round(e[k], 5)
    riga["operazioni"] = "" if r is None else len(r["operazioni"])
    riga["anni_in_perdita"] = "" if e is None else " ".join(map(str, e["anni_in_perdita"]))
    riga["errore"] = errore
    pd.DataFrame([riga]).to_csv(REG, mode="a", header=not REG.exists(), index=False)


def main():
    d = mo.Dati()
    lati_A = {c: sg.decisioni_A(sg.carica(c)) for c in sg.TUTTE}
    ob_A = {c: mo.obiettivi_settimana(lati_A[c]) for c in sg.TUTTE}
    B = sg.decisioni_B()
    ob = {"A": ({c: ob_A[c] for c in sg.GRUPPO}, 3 / 28),
          "B": ({c: mo.obiettivi_settimana(B[c]) for c in sg.GRUPPO}, 0.75),
          "C": ({c: mo.obiettivi_giorno(sg.decisioni_C(sg.carica(c))) for c in sg.GRUPPO}, 3 / 28),
          "A_altre20": ({c: ob_A[c] for c in sg.ALTRE}, 3 / 20)}
    ris = {}
    for nome, (o, peso) in ob.items():
        ris[nome] = mo.simula(d, o, peso, dettaglio=nome in "ABC")
    sh = [es.sharpe(ris[v]["serie"]["netto"]) for v in "ABC"]
    out = {}
    for nome, r in ris.items():
        x = r["serie"]["netto"]
        e = es.esame(x, sh if nome in "ABC" else [es.sharpe(x)])
        registra(nome, "altre 20" if nome == "A_altre20" else "28 del gruppo", r, e)
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{nome}.csv", float_format="%.9f")
        r["serie"].rename_axis("giorno").to_csv(mo.sg.FUORI / f"componenti_{nome}.csv", float_format="%.9f")
        r["coppie"].rename_axis("giorno").to_csv(mo.sg.FUORI / f"gruppo_coppie_{nome}.csv.gz", float_format="%.8f")
        r["operazioni"].to_csv(QUI / f"operazioni_{nome}.csv.gz", index=False, float_format="%.7f")
        out[nome] = {"esame": e, "leva_apertura": r["leva_apertura"], "leva_sera": r["leva_sera"], "forti": int(r["forti"]), "ordini": r["ordini"], "finale": r["finale"]}

    # conti a parte (non sono versioni): differenza doppia, lira
    for nome in ("A", "B", "C", "A_altre20"):
        o, peso = ob[nome]
        r = mo.simula(d, o, peso, molt_diff=2.0)
        x = r["serie"]["netto"]
        e = es.esame(x, sh if nome in "ABC" else [es.sharpe(x)])
        registra(nome + " differenza doppia", "conto a parte", r, e)
        out[nome]["doppia"] = e
    o, peso = ob["A_altre20"]
    r = mo.simula(d, o, peso, lira_extra=0.20)
    x = r["serie"]["netto"]
    e = es.esame(x, [es.sharpe(x)])
    registra("A_altre20 lira +20 punti", "conto a parte", r, e)
    out["A_altre20"]["lira20"] = e

    # ogni coppia da sola, 1 volta il conto
    soli, ops = {}, {}
    for c in sg.TUTTE:
        r = mo.simula(d, {c: ob_A[c]}, 1.0)
        soli[c] = r["serie"]["netto"]
        ops[c] = r
    sh48 = [es.sharpe(soli[c]) for c in sg.TUTTE]
    righe = []
    for c in sg.TUTTE:
        r, x = ops[c], soli[c]
        e = es.esame(x, sh48)
        registra("A coppia " + c, c, r, e)
        o = r["operazioni"]
        comp = r["serie"]
        riga = {"coppia": c, "gruppo": c in sg.GRUPPO, "sharpe": e["sharpe"], "t_robusto": e["t_robusto"], "probabilita_48": e["probabilita"],
                "rendimento_annuo": e["rendimento_annuo"], "discesa_max": e["discesa_max"], "passa": e["passa"], "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])),
                "operazioni": len(o), "lordo_medio_op": o["lordo"].mean(), "netto_medio_op": o["netto"].mean(),
                "differenza_anno": comp["differenza"].sum() / 9, "scarto_anno": comp["scarto"].sum() / 9, "tassi_anno": comp["tassi"].sum() / 9,
                "margine_anno": comp["margine"].sum() / 9}
        if c in sg.GRUPPO:
            g = ris["A"]
            og = g["operazioni"][g["operazioni"]["coppia"] == c]
            riga["netto_nel_gruppo_A"] = g["coppie"][c].sum()
            riga["operazioni_nel_gruppo_A"] = len(og)
        if c in mo.LIRA:
            r2 = mo.simula(d, {c: ob_A[c]}, 1.0, lira_extra=0.20)
            e2 = es.esame(r2["serie"]["netto"], sh48)
            registra("A coppia " + c + " lira +20 punti", c, r2, e2)
            riga["rendimento_annuo_lira20"] = e2["rendimento_annuo"]
        righe.append(riga)
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.6f")
    pd.DataFrame(soli).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz", float_format="%.7f")
    (QUI / "esiti.json").write_text(json.dumps(out, indent=1, default=float))
    import pickle
    with open(mo.sg.FUORI / "stati.pkl", "wb") as f:
        pickle.dump({v: ris[v]["stati"] for v in "ABC"}, f)
    for v, o in out.items():
        print(v, o["esame"]["scritta"])


if __name__ == "__main__":
    try:
        main()
    except Exception as err:
        registra("interrotta", "", errore=f"{type(err).__name__}: {err}"[:200])
        traceback.print_exc()
        raise SystemExit(1)
