"""Prova 27: scrive risultati/tabella.md dalle misure di risultati/risultati.json. Lancio: python3 -I stock/ricerca/prova_027/scrivi.py"""
import json
from pathlib import Path

QUI = Path(__file__).parent
o = json.loads((QUI / "risultati/risultati.json").read_text())
V = o["variabili"]
r = ["| variante | famiglia | eventi grezzi | entrati | giorni con posizione | rendimento annuo composto | discesa max | Sharpe | t robusto | prob. con sconto (N=36) | prob. famiglie | batte SPY | beta | Sharpe senza costi | Sharpe prestito 3% | costo (punti base/giorno) | anni non positivi | candidata |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for vn, m in V.items():
    r.append(f"| {vn} | {m['famiglia']} | {m['eventi_grezzi']} | {m['eventi_entrati']}{' (pochi)' if m['pochi_eventi'] else ''} | {m['giorni_con_posizione']} | "
             f"{m['annuo_composto']*100:.2f}% | {m['discesa_max']*100:.1f}% | {m['sharpe']:.2f} | {m['t_robusto']:.2f} | {m['p_sconto']:.2f} | {m['p_famiglie']:.2f} | "
             f"{m['p_batte_spy']:.2f} | {m['beta']:.2f} | {m['sharpe_senza_costi']:.2f} | {m['sharpe_prestito_3']:.2f} | {m['costo_bp_giorno']:.2f} | "
             f"{','.join(map(str, m['anni_non_positivi']))} | {'SI' if m['candidata'] else 'no'} |")
(QUI / "risultati/tabella.md").write_text("\n".join(r) + "\n", encoding="utf-8")
print(len(V), "righe")
