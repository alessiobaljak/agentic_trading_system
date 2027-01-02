"""Prova 61: stampa a schermo il riepilogo salvato."""
import json
import pandas as pd
Q = "/home/user/agentic_trading_system/forex/ricerca/prova_061"
r = json.load(open(Q + "/riepilogo.json"))
for v in "ABC":
    x = r[v]
    print("==", v, json.dumps({k: (round(y, 4) if isinstance(y, float) else y) for k, y in x["esame"].items() if k != "per_anno"}, ensure_ascii=False))
    print(" anni %", {a: round(c * 100, 2) for a, c in x["esame"]["per_anno"].items()})
    print(" op", x["operazioni"], "spese/anno %", {k: round(c * 100, 3) for k, c in x["spese_anno"].items()}, "leva", round(x["leva_apertura"], 2), round(x["leva_sera"], 2))
    print(" ritardi entr", x["entrate_in_ritardo"], "usc", x["uscite_in_ritardo"], "triple", x["esecuzioni_con_spesa_tripla"], "brutti %", {g: round(c * 100, 2) for g, c in x["giorni_brutti"].items()})
    print(" dentro", x["dentro_il_giorno"])
    for n in ("senza_spese", "senza_interessi", "differenza_doppia"):
        y = x[n]; print(" ", n, "ann %.2f%% sharpe %.2f t %.2f anni neg %s" % (y["rendimento_annuo"] * 100, y["sharpe"], y["t_robusto"], y["anni_in_perdita"]))
    print(" per coppia %", {k: round(c * 100, 2) for k, c in x["per_coppia_somma"].items()}, x["per_coppia_operazioni"])
p = pd.read_csv(Q + "/per_coppia.csv")
print("coppie in guadagno", int((p.rendimento_annuo > 0).sum()), "su", len(p), "passano", int((p.esame == "esame intero: passa").sum()), "min anni neg", p.anni_in_perdita.min())
print("prime", [(a, round(b * 100, 2), c) for a, b, c in zip(p.coppia[:5], p.rendimento_annuo[:5], p.anni_in_perdita[:5])])
print("ultime", [(a, round(b * 100, 2), c) for a, b, c in zip(p.coppia[-5:], p.rendimento_annuo[-5:], p.anni_in_perdita[-5:])])
print("t max", p.t_robusto.max(), "prob max", p.probabilita.max())
