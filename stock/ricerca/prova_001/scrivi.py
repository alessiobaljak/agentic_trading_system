"""Prova 1: scrive RISULTATI.md dai numeri di risultati/risultati.json."""
import json
from pathlib import Path

QUI = Path(__file__).parent
J = json.load(open(QUI / "risultati/risultati.json"))
V, C = J["varianti"], J["controlli"]


def p(x):
    return f"{x*100:.2f}%"


CON = [k for k in V if k.endswith("con costi")]
L = ["# Prova 1: la notte su SPY e QQQ, risultati (periodo di sviluppo, fino al 31 dicembre 2024)", "",
     "Codice: `scarica.py`, `esame.py`, `prova.py`, `scrivi.py` in questa cartella; numeri completi in `risultati/risultati.json`; "
     "registro delle varianti `varianti.csv`. Non giudico la credibilità: scrivo i numeri e l'esame delle regole. "
     "Famiglie = 1: nessuno sconto per il numero delle prove (probabilità = Sharpe contro zero sui giorni efficaci). "
     "Sharpe su 252 giorni, senza togliere il tasso senza rischio (come nelle prove crypto).", "",
     "## Esito secondo l'esame delle regole (con i costi)"]
for k in CON:
    r = V[k]
    e = r["esame"]
    L.append(f"* {k.split(' |')[0]}: {'PASSA' if e['passa_esame_e_confronto'] else 'NON PASSA'}"
             + (": " + "; ".join(e["motivi"]) if e["motivi"] else "")
             + f"; confronto con lo SPY tenuto: Sharpe {'più alto' if r['confronto_spy']['sharpe_piu_alto'] else 'NON più alto'}")
L += ["", "## Tabella (ogni variante, con e senza costi; rendimento annuo composto)", "",
      "| Variante | Costi | Giorni | Rend. annuo | Sharpe | Discesa max | t robusto (20 rit.) | t robusto (65 rit.) | Prob. non fortuna | Guad. medio/notte | Giorni in guadagno | Anni non positivi |",
      "|---|---|---|---|---|---|---|---|---|---|---|---|"]
for k, r in V.items():
    n, c = k.split(" | ")
    m = r["misure"]
    L.append(f"| {n} | {c} | {m['giorni']} | {p(m['annuo_composto'])} | {m['sharpe']:.2f} | {p(m['discesa_max'])} | "
             f"{r['in_vigore']['t_robusto']:.2f} | {r['controllo_65_ritardi']['t_robusto']:.2f} | {r['in_vigore']['probabilita']:.3f} | "
             f"{m['media_per_notte']*100:.4f}% | {p(m['giorni_in_guadagno'])} | {','.join(map(str, r['esame']['anni_non_positivi'])) or '-'} |")
L += ["", "## Confronto con lo SPY comprato e tenuto (stessi giorni)", "",
      "| Variante | Sharpe variante (con costi) | Sharpe SPY | Rend. SPY | Discesa SPY | Prob. di battere lo SPY (con costi) |",
      "|---|---|---|---|---|---|"]
for k in CON:
    r = V[k]
    s = r["confronto_spy"]
    L.append(f"| {k.split(' |')[0]} | {r['misure']['sharpe']:.2f} | {s['misure']['sharpe']:.2f} | {p(s['misure']['annuo_composto'])} | "
             f"{p(s['misure']['discesa_max'])} | {s['probabilita_di_battere_lo_spy']:.3f} |")
L += ["", "## Il giorno (per confronto: dall'apertura alla chiusura, senza costi)", ""]
for k in CON:
    g = V[k]["giorno_per_confronto"]
    L.append(f"* {k.split(' |')[0]}: annuo composto {p(g['annuo_composto'])}, Sharpe {g['sharpe']:.2f}, discesa max {p(g['discesa_max'])}")
L += ["", "## Gli ultimi 5 anni (2020-2024) a parte", "",
      "| Variante | Costi | Rend. annuo | Sharpe | Discesa max | Sharpe SPY tenuto | Rend. SPY |", "|---|---|---|---|---|---|---|"]
for k, r in V.items():
    n, c = k.split(" | ")
    q = r["ultimi5_2020_2024"]
    m = q["misure"]
    L.append(f"| {n} | {c} | {p(m['annuo_composto'])} | {m['sharpe']:.2f} | {p(m['discesa_max'])} | "
             f"{q['confronto_spy']['misure']['sharpe']:.2f} | {p(q['confronto_spy']['misure']['annuo_composto'])} |")
L += ["", "## Anni uno per uno (rendimento composto dell'anno, con costi)", ""]
anni = sorted({a for k in CON for a in V[k]["per_anno_composto"]}, key=int)
L += ["| Anno | " + " | ".join(k.split(" |")[0] for k in CON) + " |", "|---|---|---|---|"]
for a in anni:
    L.append(f"| {a} | " + " | ".join(p(V[k]["per_anno_composto"][a]) if a in V[k]["per_anno_composto"] else "-" for k in CON) + " |")
L += ["", "## I 5 anni peggiori (con costi, rendimento composto)", ""]
for k in CON:
    L.append(f"* {k.split(' |')[0]}: " + ", ".join(f"{a} {p(v)}" for a, v in V[k]["cinque_anni_peggiori"].items()))
L += ["", "## Controlli sui dati", "", "```", json.dumps(C, ensure_ascii=False, indent=1)[:3000], "```"]
(QUI / "RISULTATI.md").write_text("\n".join(L) + "\n")
