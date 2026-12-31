"""Prova 265, solo lettura: la differenza di secondo ordine promessa nel controllo (AMBIGUITA.md, punto 1) e il riepilogo di risultati.json.
Lancio: python3 -m stock.ricerca.prova_265.accanto  (non aggiunge versioni, non scrive nel registro)."""
import json

from stock.ricerca.prova_050 import prova as p50
from stock.ricerca.prova_265 import prova as P

import pandas as pd

dati = P.carica()
salvata = pd.read_csv(p50.RIS / "serie_nette.csv.gz", usecols=["Date", "B3_VIX9D_sopra_VIX_fuori"], index_col=0, parse_dates=True).iloc[:, 0].dropna()
salvata = salvata[salvata.index <= P.FINE]
cal = dati["cal"]
giorni = cal[cal.get_loc(salvata.index[0]) - 1:cal.get_loc(salvata.index[-1]) + 1]
P.CAT = P.ASTA = P.TAF = 0.0
x = P.conto(dati, giorni, dati["bersaglio"].reindex(giorni).to_numpy(), None, 1.0, scarto=p50.LATO, intere=False, rendi_contanti=False)["x"]
print("secondo ordine: differenza massima", float((x - salvata).abs().iloc[1:-1].max()))

o = json.loads((P.RIS / "risultati.json").read_text(encoding="utf-8"))
for n, r in o["versioni"].items():
    print(n, f"2022 {r['2022']:.3f} cambi/anno {r['cambi_anno']:.1f} fuori {r['giorni_fuori']} rif {r.get('rifugio_media_annua_fuori', 0):.4f}/{r.get('rifugio_media_annua_fuori_oltre_contanti', 0):.4f}"
          f" scarto0 {r['annuo_scarto_zero']:.4f} forzate {r['chiusure_forzate']} finale {r['finale']:.0f} costi {r['costi_dollari']:.0f} int {r['interessi_debito']:.0f}")
print("2022 SPY", round(o["SPY"]["anni"]["2022"], 3))
print("V0-orig", {a: round(v * 100, 1) for a, v in o["differenze_V0_originale_per_anno"].items()})
print("V0", {a: round(v * 100, 1) for a, v in o["versioni"]["V0"]["anni"].items()})
print("SPY", {a: round(v * 100, 1) for a, v in o["SPY"]["anni"].items()})
print("prima", json.dumps({k: ({kk: round(vv, 3) for kk, vv in v.items()} if isinstance(v, dict) else v) for k, v in o["prima_del_2016"].items()}))
r = o["rimescolato"]
print("rimescolato mediana", round(r["mediana"], 4), "massimo", round(r["massimo"], 4), "giudizio", o["versioni"]["V0"]["giudizio"]["scritta"])
