"""Prova 157: controllo dei dati prima di ogni rendimento della prova (date, volumi, simboli, salti di prezzo di un giorno).
    python3 -m stock.ricerca.prova_157.controllo_dati"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_067 import eventi as V67
from stock.ricerca.prova_157 import dati_prova as D, eventi as V

RIS = Path(__file__).resolve().parent / "risultati"


def principale():
    RIS.mkdir(exist_ok=True)
    cal = D.calendario()
    ev = D.eventi(cal)
    oggi = D.barre_oggi()
    _, tutte = V.candidati()
    vol_e, vol_a, diverso, nome, vicino, salti = [], [], [], [], [], []
    for i, r in ev.iterrows():
        b = D.barre(r["entra"], str(r["E"].date()), "raw"); a = D.barre(r["entra"], str(r["E"].date()), "all")
        iA, iE = int(r["iA"]), int(r["iE"])
        ve = va = np.nan; dv = nm = False
        if r["esito"] == "tenuto":
            base = b[b.index <= cal[iA]]["Volume"].iloc[-20:].median()
            ve = float(b["Volume"].reindex([cal[iE - 1]]).iloc[0] / base)
            va = float(b["Volume"].reindex([cal[iA + 1]]).iloc[0] / base)
            o = oggi.get(r["entra"])
            fin = cal[max(iA - 20, 0):min(iE + 15, len(cal))]
            if o is None:
                dv = True
            else:
                z = pd.concat([b["Close"].reindex(fin), o["Close"].reindex(fin)], axis=1)
                dv = bool(((z.iloc[:, 0] - z.iloc[:, 1]).abs() > 1e-6).any() or (z.iloc[:, 0].notna() != z.iloc[:, 1].notna()).any())
            p = V67.prima_parola(r["nome_entra"])
            nomi = [re.sub(r"[^a-z0-9]", "", n.lower()) for n in V67.nomi_alpaca(r["entra"]) if n.strip()]
            nm = bool(nomi) and not all(p in n for n in nomi)
            # salti di un giorno oltre 35% nella finestra di tenuta e in quella del controllo (prezzi rettificati), e salti del rapporto grezzo/rettificato
            for nome_f, i0, i1 in (("tenuta", iA + 1, max(iE - 1, iA + 1)), ("controllo", iE + 20, iE + 20 + max(iE - 2 - iA, 0))):
                if i1 >= len(cal):
                    continue
                g = cal[i0 - 1:i1 + 1]
                c = a["Close"].reindex(g); cr = b["Close"].reindex(g)
                ret = c / c.shift(1) - 1
                fatt = (cr / c) / (cr / c).shift(1) - 1
                for d in g[1:]:
                    if abs(ret.get(d, 0)) > 0.35 or abs(fatt.get(d, 0)) > 0.05:
                        salti.append((r["entra"], str(r["E"].date()), nome_f, str(d.date()), round(float(ret[d]), 3), round(float(fatt[d]), 3), float(cr[d])))
            c = tutte[(tutte["esce"] == r["entra"]) & (tutte["indice"] != r["indice"]) & ((tutte["E"] - r["E"]).abs() > pd.Timedelta(days=1)) & ((tutte["E"] - r["E"]).abs() <= pd.Timedelta(days=15))]
            if len(c) and r["classe"] == "pura":
                vicino.append((r["entra"], r["indice"], str(r["E"].date()), [(x, str(y.date())) for x, y in zip(c["indice"], c["E"])]))
        vol_e.append(ve); vol_a.append(va); diverso.append(dv); nome.append(nm)
    ev["vol_E1"], ev["vol_A1"], ev["diverso_da_oggi"], ev["nome_oggi_diverso"] = np.round(vol_e, 2), np.round(vol_a, 2), diverso, nome
    ev[["indice", "E", "A", "fonte_A", "n", "iA", "iE", "entra", "nome_entra", "classe", "da", "sedute_prima", "chiusura_A", "volume20", "vol_A1", "vol_E1", "diverso_da_oggi",
        "nome_oggi_diverso", "esito", "motivo"]].assign(motivo=ev["motivo"].str.slice(0, 80), nome_entra=ev["nome_entra"].str.slice(0, 40)).to_csv(RIS / "eventi.csv", index=False)
    t = ev[ev["esito"] == "tenuto"]
    righe = [f"candidati {len(ev)}, tenuti {len(t)}", ""]
    righe += ["scartati:"] + [f"  {k}: {v}" for k, v in ev.loc[ev.esito != "tenuto", "esito"].value_counts().items()]
    righe += ["", "tenuti per indice, classe e anno:", t.groupby(["indice", "classe", t["E"].dt.year]).size().unstack(2, fill_value=0).to_string(),
              "", f"n = E-A: {t['n'].value_counts().sort_index().to_dict()}",
              f"volume a E-1 / mediana: quantili 10/50/90 {t.vol_E1.quantile([.1, .5, .9]).round(2).tolist()}; sotto 2: {int((t.vol_E1 < 2).sum())}",
              f"volume ad A+1 / mediana: quantili 10/50/90 {t.vol_A1.quantile([.1, .5, .9]).round(2).tolist()}; sotto 1,5: {int((t.vol_A1 < 1.5).sum())}",
              f"tenuti con barre diverse da quelle chieste oggi: {int(t.diverso_da_oggi.sum())}: {t.loc[t.diverso_da_oggi, 'entra'].tolist()}",
              f"tenuti con nome di oggi diverso: {int(t.nome_oggi_diverso.sum())}",
              f"con volume a E-1 sotto 2: {[(r.entra, str(r.E.date()), r.indice, r.vol_E1) for r in t[t.vol_E1 < 2].itertuples()]}",
              "", f"salti: {len(salti)}"] + [str(s) for s in salti] + ["", f"pure con uscita da un altro indice a 2-15 giorni: {len(vicino)}"] + [str(v) for v in vicino]
    (RIS / "controllo_dati.txt").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe))


if __name__ == "__main__":
    principale()
