"""Tabelle per il rapporto (tabelle.txt) e controllo delle operazioni estreme e delle uscite senza barra."""
import json, pickle
import mattoni as MT
import numpy as np, pandas as pd
import conto

QUI = "/home/user/agentic_trading_system/stock/ricerca/prova_369/"
J = json.load(open(QUI + "risultati.json"))
V = json.load(open(QUI + "regole.json"))["regole"]
B = pickle.load(open(MT.D + "p369/tmp/blocco_S.pkl", "rb"))
L = []
for v, x in J["versioni"].items():
    L.append(f"{v}: oper {x['operazioni']} annuo {100*x['annuo']:.2f} discesa {100*x['discesa']:.1f} sharpe {x['sharpe']:.2f}/{x['sharpe_oltre']:.2f} finale {x['finale']:.0f} mesi {x['mesi_guadagno']:.1f} "
             f"P>spy {x['prob_sharpe_sopra_spy']:.3f} Pdiff {x['prob_differenza_scontata']:.3f} t {x['t_robusto']:.2f}/{x['t_cappato']:.2f} P {x['probabilita_scontata']:.3f} Pcap {x['prob_cappata']:.3f} "
             f"spese {({k: round(a) for k, a in x['spese'].items()})} lordo_max {x['massimo_lordo']:.2f} quota {x['quota_azioni_media']:.2f} op.guad {x['operazioni_in_guadagno']:.3f} ecc {100*x['eccesso_medio_lordo']:.3f}")
    L.append("   " + x["esame"] + f" | anni composti in perdita {x['anni_in_perdita_composto']}")
    L.append("   anni " + " ".join(f"{a}:{100*y:.1f}" for a, y in x["per_anno"].items()))
    L.append("   " + str({k: (round(100 * a['annuo'], 2), round(100 * a['discesa'], 1), len(a['anni_in_perdita'])) for k, a in x["altre"].items()}))
s = J["spy"]
L.append(f"SPY annuo {100*s['annuo']:.2f} discesa {100*s['discesa']:.1f} sharpe {s['sharpe']:.2f} finale {s['finale']:.0f} mesi {s['mesi_guadagno']:.1f}")
L.append(str(J["rimescolato"]))
for r in J["regole_anno_dopo"]:
    L.append(f"{r['scelta']} {r['anno']}: positive {r['positive']}/{r['con_casi']} casi {r['casi']} media regole {100*r['media_regole']:.3f} sui casi {100*r['media_casi']:.3f}")
# operazioni estreme e uscite senza barra della A
cand = conto.segnali(B, {a: V[str(a)] for a in range(2016, 2025)})
r, D = conto.simula(B, cand)
g, col = B["giorni"], B["colonne"]
T = sorted(D["trade"], key=lambda t: t[5])
for t in T[:3] + T[-3:]:
    gi, i, s_, pi, pu = t[0], t[1], t[2], t[3], t[4]
    L.append(f"estrema {col[s_]} {g[gi].date()}->{g[i].date()} entrata {pi:.4f} uscita {pu:.4f} grezzo prima {B['R'][gi-1, s_]:.2f} grezzo fine {B['R'][i, s_]:.2f} netto {100*t[5]:.1f}")
L.append("uscite senza barra " + str([(col[t[2]], str(g[t[1]].date())) for t in D["trade"] if not np.isfinite(B["R"][t[1], t[2]])]))
somma = sorted((t[5] for t in D["trade"]), reverse=True)
L.append(f"media netta per operazione {100*np.mean(somma):.3f}; senza le 20 migliori {100*np.mean(somma[20:]):.3f}")
regole = pd.read_csv(QUI + "regole_per_anno.csv")
m = pd.Series([n for r_ in regole.regola for n in r_.split(" + ")])
L.append("mattoni piu' usati " + str(m.value_counts().head(8).to_dict()))
L.append("uscite scelte " + str(regole.uscita.value_counts().to_dict()))
open(QUI + "tabelle.txt", "w").write("\n".join(L) + "\n")
print("\n".join(L))
