"""Versione e conti accanto della prova 043. python3 -m forex.ricerca.prova_043.corri; registro in varianti.csv (solo aggiunta)."""
from __future__ import annotations
import csv, datetime as dt, subprocess, traceback
import numpy as np
import pandas as pd
from forex.ricerca import vault
from forex.ricerca.esame import esame, sharpe
from forex.ricerca.prova_043.motore import C10, DATI, QUI, VOCI, Dati, simula

CONTI = {"A": {}, "accanto_senza_freno": dict(con_freno=False), "accanto_margini_doppi": dict(km=2.0), "accanto_spese_non_raddoppiate": dict(k=1.0),
         "accanto_dieci_valute": dict(gruppo=C10)}


def registra(nome, stato, extra):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    campi = ["ora_utc", "commit", "variante", "tipo", "stato", "sharpe", "t_robusto", "probabilita", "rendimento_annuo", "discesa_max", "anni_in_perdita", "nota"]
    with f.open("a", newline="") as h:
        w = csv.DictWriter(h, campi, restval="")
        if nuovo: w.writeheader()
        w.writerow(dict(ora_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S"), commit=commit, variante=nome, tipo="versione" if nome == "A" else "conto accanto", stato=stato, **extra))


def giudica(e):
    c = {"1_netto_positivo": bool(np.prod([1 + v for v in e["per_anno"].values()]) > 1), "2_anni_in_perdita_max_3": len(e["anni_in_perdita"]) <= 3,
         "3_t_da_2": e["t_robusto"] >= 2.0, "4_discesa_max_19": e["discesa_max"] >= -0.19}
    return c, "confermata" if all(c.values()) else "non confermata"


def misure(x: pd.Series) -> str:
    e = esame(x, [sharpe(x)], periodo_di_sviluppo=False); conto = (1 + x).cumprod(); giu = conto / np.maximum(1, conto.cummax()) - 1
    return (f"totale {conto.iloc[-1] - 1:+.4f} annuo {e['rendimento_annuo']:+.4f} sharpe {e['sharpe']:.3f} t {e['t_robusto']:.3f} p {e['probabilita']:.3f} "
            f"discesa {e['discesa_max']:.4f} (fondo {giu.idxmin().date()}) anni_in_perdita {len(e['anni_in_perdita'])} {e['anni_in_perdita']} mesi_in_guadagno {e['mesi_in_guadagno']:.1f}")


def main():
    D = Dati(); R = {}
    for nome, opt in CONTI.items():
        try:
            R[nome] = simula(D, **opt); vault.controlla_serie(R[nome]["serie"])
            x = R[nome]["serie"].netto; e = esame(x, [sharpe(x)], periodo_di_sviluppo=False); R[nome]["esame"] = e
        except Exception as err:
            registra(nome, "errore", dict(nota=repr(err)[:200])); traceback.print_exc(); raise
        registra(nome, "calcolata", dict(sharpe=round(e["sharpe"], 4), t_robusto=round(e["t_robusto"], 4), probabilita=round(e["probabilita"], 4), rendimento_annuo=round(e["rendimento_annuo"], 5),
                 discesa_max=round(e["discesa_max"], 5), anni_in_perdita=" ".join(map(str, e["anni_in_perdita"])), nota=giudica(e)[1] if nome == "A" else "informa, non decide"))
    r = R["A"]; s = r["serie"]; x = s.netto; out = []
    s.netto.to_csv(QUI / "serie_A.csv", float_format="%.10f")
    r["episodi"].drop(columns="conto").to_csv(QUI / "operazioni_A.csv.gz", index=False, float_format="%.8f")
    pv = r["percur"].groupby(["anno", "valuta", "voce"])[["frazione", "dollari"]].sum(); pv.to_csv(QUI / "per_valuta.csv", float_format="%.8f")
    cond, esito = giudica(r["esame"])
    out.append(f"ESITO {esito} {cond}")
    for nome, z in R.items():
        out.append(f"[{nome}] {misure(z['serie'].netto)} | conto finale {z['finale']:.0f} | ordini {z['ordini']} operazioni {len(z['episodi'])} | settimane chiuse {z['settimane'][0]}/{z['settimane'][1]}")
        out.append("   voci (somma sui 15 anni, frazione del conto): " + " ".join(f"{v} {z['serie'][v].sum():+.4f}" for v in VOCI))
        out.append("   anni: " + " ".join(f"{a}:{v:+.4f}" for a, v in z["esame"]["per_anno"].items()))
    a = s.groupby(s.index.year)[list(VOCI)].sum()
    a["netto_composto"] = (1 + x).groupby(x.index.year).prod() - 1; a["netto_somma"] = x.groupby(x.index.year).sum()
    a["cambi"] = a["prezzo"]; a["interessi"] = a["int_incassati"] + a["int_pagati"]; a["spese"] = a["differenza"] + a["scarto"]
    a["giorni_chiusi"] = s["chiuso"].groupby(s.index.year).sum()
    senza = (1 + R["accanto_senza_freno"]["serie"].netto).groupby(x.index.year).prod() - 1; a["senza_freno"] = senza
    a.to_csv(QUI / "per_anno_A.csv", float_format="%.6f")
    out.append("PER ANNO A\n" + a[["netto_composto", "cambi", "interessi", "spese", "giorni_chiusi"]].round(4).to_string())
    for da, fino in (("2001", "2007"), ("2008", "2015")): out.append(f"META {da}-{fino} {misure(x.loc[da:fino])}")
    m = (1 + x.loc["2008"]).groupby(x.loc["2008"].index.month).prod() - 1
    out.append("2008 per mese " + " ".join(f"{k}:{v:+.4f}" for k, v in m.items()))
    out.append("2008 giorni chiusi per mese " + " ".join(f"{k}:{int(v)}" for k, v in s.loc["2008", "chiuso"].groupby(s.loc["2008"].index.month).sum().items()))
    g = s.loc["2015-01-15"]; out.append(f"15/1/2015 netto {g.netto:+.4f} prezzo {g.prezzo:+.4f} chiuso {g.chiuso}")
    d15 = r["composizioni"].set_index("giorno").loc["2015-01-02"]; out.append(f"composizione gennaio 2015 comprate {d15.comprate} vendute {d15.vendute}")
    out.append("giorni peggiori " + " ".join(f"{d.date()}:{v:+.4f}" for d, v in x.nsmallest(5).items()))
    tot = pv.groupby("valuta")[["frazione", "dollari"]].sum()
    tot["quota"] = tot.frazione / tot.frazione.sum(); tot["quota_dollari"] = tot.dollari / tot.dollari.sum()
    out.append("PER VALUTA\n" + pv.frazione.groupby(["valuta", "voce"]).sum().unstack().join(tot).round(4).to_string())
    out.append("ingresso valute " + " ".join(f"{v}:{d.date()}" for v, d in r["ingressi"].items()))
    out.append(f"leva massima all'ordine {r['lordo_ordine']:.4f} massima a fine giorno {s.lordo.max():.4f}; storia del freno al primo giorno {r['storia_primo']}")
    vol = r["composizioni"]
    conta = lambda col: pd.Series(" ".join(vol[col]).split()).value_counts()
    out.append("mesi comprata " + conta("comprate").to_dict().__repr__() + "\nmesi venduta " + conta("vendute").to_dict().__repr__())
    (DATI / "uscita.txt").write_text("\n".join(out) + "\n"); print("\n".join(out[:1]))


if __name__ == "__main__":
    main()
