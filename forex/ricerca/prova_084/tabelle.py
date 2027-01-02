"""Unisce le misure in giudizio.csv (senza prezzi) e ne stampa i pezzi. PYTHONPATH=. python3 -m forex.ricerca.prova_084.tabelle PEZZO"""
import sys
from pathlib import Path
import pandas as pd
QUI = Path(__file__).parent; D = QUI.parent / "dati" / "p084"
nomi = ["esame", "misure_1", "misure_2", "misure_3", "buchi", "differenza_vera"]
t = pd.concat([pd.read_csv(D / f"giudizio_{n}.csv").assign(tavola=n) for n in nomi]); t.to_csv(QUI / "giudizio.csv", index=False)
m = t[t.tavola.str.startswith("misure")]; m = m.assign(ricetta=m.ricetta.astype(int))
ANNI = [str(a) for a in range(2016, 2025)]
pd.set_option("display.width", 250)


def tab(sel, indice, colonne, voci=None, cifre=1, per=1):
    s = sel if voci is None else sel[sel.voce.isin(voci)]
    p = s.assign(v=pd.to_numeric(s.valore, errors="coerce") * per).pivot_table(index=indice, columns=colonne, values="v", aggfunc="first")
    print((p if voci is None else p.reindex(columns=voci) if colonne == "voce" else p).round(cifre).to_string())


b = m[m.caso == "base"]; a = sys.argv[1]
if a == "anni":
    for v, c in [("netto", 100), ("lordo_somma", 100), ("differenza", 100), ("scarto", 100), ("interessi_incassati", 100), ("interessi_pagati", 100), ("discesa", 100), ("mesi_in_guadagno", 1), ("peggio_nel_giorno", 100), ("punti_base_giro_prima", 1), ("punti_base_giro_dopo", 1), ("ordini", 1), ("leva_media", 1), ("leva_massima", 1)]:
        print(v); tab(b[(b.voce == v) & b.periodo.isin(ANNI)], "ricetta", "periodo", cifre=2 if v.startswith("leva") else 1, per=c)
elif a == "casi":
    for v, c in [("rendimento_annuo", 100), ("t_robusto", 1), ("sharpe", 1), ("discesa", 100), ("mesi_in_guadagno", 1)]:
        print(v); tab(m[(m.voce == v)], ["ricetta", "caso"], "periodo", cifre=2 if c == 1 else 1, per=c)
    print("netto per anno"); tab(m[(m.voce == "netto") & m.periodo.isin(ANNI)], ["ricetta", "caso"], "periodo", per=100)
elif a == "valute":
    for pref, c in [("lordo_valuta_", 100), ("lordo_coppia_", 100)]:
        s = b[b.voce.str.startswith(pref) & b.periodo.isin(["2016-2024", "2021-2024"])].assign(voce=lambda z: z.voce.str[len(pref):]); tab(s, ["ricetta", "periodo"] if "valuta" in pref else "voce", "voce" if "valuta" in pref else ["ricetta", "periodo"], per=c)
    tab(b[b.periodo.isin(["2016-2024", "2021-2024"]) & b.voce.isin(["punti_base_giro_prima", "punti_base_giro_dopo", "ordini", "leva_media", "leva_massima", "differenza", "scarto", "interessi_netti", "lordo_somma"])], ["ricetta", "periodo"], "voce", cifre=3)
elif a == "giorni":
    for r in (1, 2, 3):
        for v in b[(b.ricetta == r) & (b.voce.str.startswith(("somma_", "rendimento_senza", "t_senza", "anni_senza", "date_")))][["periodo", "voce", "valore"]].itertuples(index=False): print(r, v.periodo, v.voce, str(v.valore)[:220])
    for d in ("2016-06-24", "2016-10-07", "2019-01-03", "2024-08-02", "2024-08-05", "2024-08-06"):
        print(d); tab(b[(b.periodo == d)], "ricetta", "voce", per=100)
elif a == "buchi":
    tab(t[t.tavola == "buchi"], "periodo", "voce", cifre=2); print(t[t.tavola == "esame"][["ricetta", "caso", "voce", "valore"]].to_string())
    print(m[m.voce == "distanza_dalla_serie_lanciata"][["ricetta", "valore"]].to_string())
