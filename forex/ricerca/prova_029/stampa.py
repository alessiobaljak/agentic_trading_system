"""Stampa a schermo, a pezzi, i numeri salvati (argomento: il pezzo)."""
import json, sys
n = json.load(open("forex/ricerca/prova_029/numeri.json"))
k = sys.argv[1]
def f(x):
    if isinstance(x, float): return round(x * 100, 4)
    if isinstance(x, dict): return {a: f(b) for a, b in x.items()}
    if isinstance(x, list): return [f(b) for b in x]
    return x
def g(x):
    if isinstance(x, float): return round(x, 3)
    return x
if k == "cond":
    for v in ("A", "B", "A, 62 coppie-anno"):
        c = n[v]["condizioni"]
        print(v, "1", c["uno"]["vale"], "netto%", round(c["uno"]["netto_somma"]*100, 2), "conto", round(c["uno"]["conto_finale"], 4),
              "| 2", c["due"]["vale"], "lordo%", round(c["due"]["lordo_unita"]*100, 4), "altri%", round(c["due"]["altri"]*100, 4), "t", round(c["due"]["t"], 2),
              "| 3", c["tre"]["vale"], c["tre"]["anni_in_perdita"])
elif k == "gen":
    for v in [x for x in n if x != "misura_differenza"]:
        d = n[v]
        print(v, {a: g(d[a]) for a in ("operazioni", "netto_somma", "rendimento_annuo", "discesa_max", "sharpe", "t", "mesi_in_guadagno", "eventi", "eventi_con_prezzi", "eventi_in_guadagno")},
              "ev%", f({a: d[a] for a in ("evento_lordo_unita", "evento_netto_unita", "evento_lordo_conto", "evento_netto_conto", "evento_lordo_unita_solo_con_prezzi")}))
elif k == "anni":
    for v in ("A", "B", "A, spese triple", "A, triple di quelle raddoppiate", "A, 62 coppie-anno"):
        print(v, " ".join(f"{a}:{x*100:+.2f}" for a, x in n[v]["per_anno"].items()), "perdita", n[v]["anni_in_perdita"])
    for a, x in n["A"]["per_anno_eventi"].items():
        print(a, f'riun {x["con_prezzi"]}/{x["riunioni"]} coppie {x["coppie"]:.1f} lordo {x["lordo_unita"]*100:+.3f} netto {x["netto_unita"]*100:+.3f} altri {n["A"]["altri_giorni"]["per_anno"][a]*100:+.3f}')
elif k == "altro":
    for v in ("A", "B"):
        d = n[v]
        print(v, "meta", f(d["meta"]), "prima/dopo", f([d["prima_annuncio_unita"], d["dopo_annuncio_unita"]]), "dentro", d["dentro_il_giorno"], "notti+", d["notti_in_piu"], "ritardi", d["uscite_in_ritardo_oltre_5_minuti"])
        print("  migliori", f(d["cinque_migliori"]))
        print("  peggiori", f(d["cinque_peggiori"]))
        print("  somme", f({a: d[a] for a in d if a.startswith("somma_") or a.startswith("notte_")}))
        print("  altri", d["altri_giorni"]["giorni"], {a: (f(x["riunioni"]), f(x["altri"]), f(x["differenza"]), round(x["t"], 2)) for a, x in d["altri_giorni"].items() if isinstance(x, dict) and "t" in x})
    print("misure", f(n["misura_differenza"]))
