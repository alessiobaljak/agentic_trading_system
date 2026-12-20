"""Prova 117, correzione di tipo (E): la serie è GIÀ oltre i contanti (lunghe e corte in pari). Rifà l'esame sulle serie salvate."""
import json, shutil
import pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, misure, per_anno
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.prova_117 import prova as Q

RIS = Q.RIS


def main():
    P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna(); spy_n = (spy["Open"] / spy["Close"].shift(1) - 1).dropna()
    c = contanti_giornalieri(cal)
    if not (RIS / "risultati_tipoD_errato.json").exists():
        shutil.copy(RIS / "risultati.json", RIS / "risultati_tipoD_errato.json")
    out = {}
    for n in Q.VARIANTI:
        df = pd.read_csv(RIS / f"serie_{n}.csv", index_col=0, parse_dates=True); r = {}
        for lab, L, deb in (("L1.0", 1, 0), ("L1.5", 1.5, 0), ("L2.0", 2, 0), ("L1.5_debito", 1.5, 1), ("L2.0_debito", 2, 1)):
            x = L * df["netto"] - (Q.DEBITO * df["gc"] * 0.5 * L if deb else 0.0)
            cc = c.reindex(x.index)
            e = esame(x, spy_cc.reindex(x.index) - cc)          # serie già oltre i contanti: niente sottrazione, confronto oltre i contanti
            e["beta_spy_giorno"] = p6.regressione(x, spy_cc); e["beta_spy_notte"] = p6.regressione(x, spy_n)
            e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_notte")))
            e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
            conto = x + cc
            e["annuo_sul_conto"] = misure(conto)["annuo_composto"]; e["discesa_conto"] = misure(conto)["discesa_max"]
            e["conto"] = Q.controllo_conto(conto)
            e["peggiori_5_anni"] = sorted(per_anno(x)[0].items(), key=lambda t: t[1])[:5]; e["dal_2020"] = misure(x[x.index.year >= 2020])
            r[lab] = e
        xs = df["lordo"]; r["senza_costi"] = esame(xs, spy_cc.reindex(xs.index) - c.reindex(xs.index))
        r["spy_stessi_giorni"] = misure(spy_cc.reindex(df.index)); r["spy_oltre_contanti"] = misure(spy_cc.reindex(df.index) - c.reindex(df.index))
        out[n] = r
        e = r["L1.0"]; m = e["misure"]
        Q.registra(n, json.dumps({"tipo": "E (serie già oltre i contanti)", "leve": [1, 1.5, 2]}), m["giorni"], round(m["sharpe"], 3), round(e["annuo_sul_conto"], 4),
                   "PASSA" if e["passa_tutto"] else "NON PASSA: " + "; ".join(e["esame"]["motivi"] + ([] if e["beta_ok"] else ["beta"]) + ([] if e["confronto_spy"]["sharpe_piu_alto"] else ["Sharpe non più alto dello SPY"])
                                                                          + ([] if e["confronto_spy"]["probabilita_di_battere_lo_spy"] >= 0.8 else ["probabilità di battere lo SPY sotto 0,80"])),
                   "SOSTITUISCE la riga precedente di questa variante: errore di tipo (contanti tolti due volte, la serie è già oltre i contanti)")
    json.dump(out, open(RIS / "risultati.json", "w"), indent=1, default=str)
    print("SPY conto", round(out["V1"]["spy_stessi_giorni"]["annuo_composto"], 4), "SPY sharpe oltre contanti", round(out["V1"]["spy_oltre_contanti"]["sharpe"], 2))
    for n, r in out.items():
        e = r["L1.0"]; m = e["misure"]
        print(n, f"Sh {m['sharpe']:.2f} t {e['in_vigore']['t_robusto']:.2f} p {e['in_vigore']['probabilita']:.2f} pSPY {e['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} neg {e['esame']['anni_non_positivi']} beta {e['beta_ok']}",
              "conto", [round(r[k]["annuo_sul_conto"] * 100, 1) for k in ("L1.0", "L1.5", "L2.0", "L1.5_debito", "L2.0_debito")],
              "Sh/t L2", round(r["L2.0"]["misure"]["sharpe"], 2), round(r["L2.0"]["in_vigore"]["t_robusto"], 2), "neg L2", r["L2.0"]["esame"]["anni_non_positivi"],
              "mai<0", all(r[k]["conto"]["mai_sotto_zero"] for k in r if k.startswith("L")), r["L1.0"]["esito"] if "esito" in r["L1.0"] else "", "PASSA" if e["passa_tutto"] else "NO")


if __name__ == "__main__":
    main()
