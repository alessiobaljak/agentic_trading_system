"""La simulazione dal 2021 a oggi con 1.000 e 10.000 USDT al 300%, il guadagno reinvestito e lo stop del conto vero (richiesta del proprietario del
20 dicembre 2026: «deve anche calcolare ogni volta che le strategie hanno toccato lo stop che chiudeva tutto»).

Serie già calcolate dal motore orario delle prove con lo stop del conto vero (−35% dal massimo: chiude tutto, poi riparte come nel motore): G1, G1 con la
tendenza e a metà dalle prove 257/275 e dal periodo chiuso della 275; F5 e F5 con la tendenza dalla 278 e dal suo periodo chiuso; F5 con la tendenza e il
tetto (stop al minuto, prova 282) quando c'è anche il suo periodo chiuso. Lo stop qui è controllato sulle chiusure orarie (al minuto solo per la 282). I minimi
degli ordini di Binance non ci sono: la prova 283 ha misurato che tolgono dallo 0% al 5% del guadagno a 1.000 USDT e niente a 10.000.

Uso: python3 -m research.programma7.analisi_tendenza.simulazione_con_stop   (scrive simulazione_con_stop.json e .md qui accanto)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
P7 = QUI.parent
SERIE = {
    "G1": ("risultati_duecentocinquantasettesima/base_G1.csv.gz", "risultati_duecentosettantacinquesima_chiuso/giorni_G1_tocco.csv.gz", "ora"),
    "G1 con la tendenza": ("risultati_duecentosettantacinquesima/giorni_T1_s.csv.gz", "risultati_duecentosettantacinquesima_chiuso/giorni_T1_s_tocco.csv.gz", "ora"),
    "G1 con la tendenza a metà": ("risultati_duecentosettantacinquesima/giorni_T1_m.csv.gz", "risultati_duecentosettantacinquesima_chiuso/giorni_T1_m_tocco.csv.gz",
                                  "ora"),
    "F5": ("risultati_duecentocinquantasettesima/base_F5.csv.gz", "risultati_duecentosettantottesima_chiuso/giorni_F5_base_tocco.csv.gz", "ora"),
    "F5 con la tendenza": ("risultati_duecentosettantottesima/giorni_F5_T1_s.csv.gz", "risultati_duecentosettantottesima_chiuso/giorni_F5_T1_s_tocco.csv.gz", "ora"),
    "F5 con la tendenza, stop al minuto": ("risultati_duecentottantaduesima/giorni_F5T_A.csv.gz",
                                           "risultati_duecentottantaduesima_chiuso/giorni_F5T_A_chiuso.csv.gz", "minuto"),
    "F5 con la tendenza e il tetto 50%": ("risultati_duecentottantaduesima/giorni_F5T_B.csv.gz", "risultati_duecentottantaduesima_chiuso/giorni_F5T_B_chiuso.csv.gz",
                                          "minuto"),
    "F5 con la tendenza e il tetto 30%": ("risultati_duecentottantaduesima/giorni_F5T_C.csv.gz", "risultati_duecentottantaduesima_chiuso/giorni_F5T_C_chiuso.csv.gz",
                                          "minuto"),
}
CAPITALI = (1000.0, 10000.0)


def stop_della_serie(r: pd.Series) -> list:
    """Gli stop: il giorno prima di ogni corsa di giorni a zero (il conto fermo dopo lo stop), con la discesa dal massimo a fine di quel giorno."""
    cap = (1 + r).cumprod()
    dd = cap / cap.cummax() - 1
    v, idx, out, i = r.to_numpy(), r.index, [], 0
    while i < len(v):
        if v[i] == 0 and i > 0:
            j = i
            while j < len(v) and v[j] == 0:
                j += 1
            out.append({"giorno": str(idx[i - 1].date()), "giorni_fermo": int(j - i), "discesa_dal_massimo": float(dd.iloc[i - 1]),
                        "ripartenza": str(idx[j].date()) if j < len(v) else None})
            i = j
        else:
            i += 1
    return out


def main() -> None:
    out, righe = {}, []
    for nome, (a, b, stop) in SERIE.items():
        fa, fb = P7 / a, P7 / b
        if not (fa.exists() and fb.exists()):
            out[nome] = {"manca": [str(x) for x in (fa, fb) if not x.exists()]}
            continue
        s, c = pd.read_csv(fa).set_index("giorno")["rendimento"], pd.read_csv(fb).set_index("giorno")["rendimento"]
        assert s.index.max() < c.index.min()
        r = pd.concat([s, c])
        r.index = pd.to_datetime(r.index.astype(int) * 86400, unit="s")
        cap = (1 + r).cumprod()
        fine_anno = cap.groupby(cap.index.year).last()
        out[nome] = {"stop_controllato": stop, "dal": str(r.index[0].date()), "al": str(r.index[-1].date()),
                     "saldo_fine_anno_da_1000": {int(y): float(1000 * v) for y, v in fine_anno.items()},
                     "saldo_finale": {str(int(k)): float(k * cap.iloc[-1]) for k in CAPITALI},
                     "discesa_massima_fine_giorno": float((cap / cap.cummax() - 1).min()), "stop": stop_della_serie(r)}
    (QUI / "simulazione_con_stop.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for nome, v in out.items():
        if "manca" in v:
            print(f"{nome}: manca il periodo chiuso")
            continue
        st = "; ".join(f"{x['giorno']} ({x['discesa_dal_massimo']:.0%})" for x in v["stop"]) or "nessuno"
        print(f"{nome}: da 1.000 -> {v['saldo_finale']['1000']:,.0f}, da 10.000 -> {v['saldo_finale']['10000']:,.0f}; stop: {st}")


if __name__ == "__main__":
    main()
