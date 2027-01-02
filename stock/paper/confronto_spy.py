"""Le strategie del paper e dei due demo contro lo SPY, anno per anno, tutte da 10.000 $ (richiesta del proprietario, 30 dicembre 2026: «voglio una
tabella semplice del confronto con SPY quanti anni in positivo e quali negativi, se leva o no»).

Nessun dato nuovo: le serie giornaliere già calcolate (2016-2024 dalla scheda della 217, con ogni spesa del README; 2025-2026 dalle aperture già
fatte), rese uguali fra loro:
* spese dentro, commissione di 0,0043 $ per azione per lato anche nella 13 e nella 176;
* i soldi fermi rendono i buoni del Tesoro a 3 mesi (nella 13 e nella 176 metà del conto: di notte l'altra metà è nelle azioni comprate);
* un anno è in perdita se il conto finisce più basso di come è partito; «sopra lo SPY» sugli stessi giorni; un anno con meno di 200 giorni si salta;
* «mesi in guadagno su cento» (l'obiettivo del proprietario dal 1° gennaio 2027): mesi con almeno 10 sedute, guadagno composto; fra parentesi lo SPY negli stessi mesi. Per le righe a leva 2 i giorni sono ricostruiti
  (due volte il giorno a leva 1 meno il debito, quando è investita): il conto dei mesi è una buona stima, non il numero esatto;
* i numeri a leva 2 del secondo demo vengono da `prova_118/risultati/singole_leva2.csv` (debito al 6,75% l'anno);
* le feste (20) dal 2 gennaio 2027: la serie «completa», con le feste di fine 2024 (Natale e Capodanno) che l'esame fermo al 31/12/2024 lasciava fuori; a leva 2 il conto
  è lo stesso della dashboard (`azioni_dati.secondo_demo`), dove i soldi fermi non rendono, come sul demo: i mesi senza feste valgono zero e non contano come guadagno.
Scrive anche `passato_176.csv`: i giorni della notte con il modello con ogni spesa dentro, che la dashboard mostra mese per mese.
Il 2025-2026 della 13 è una stima: la commissione è quella media del 2024. Serve `stock/ricerca/dati/p217/` (`python3 -m stock.ricerca.prova_217.commissione`).

    python3 -W ignore -m stock.paper.confronto_spy          scrive confronto_spy.csv e CONFRONTO_SPY.md
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

QUI = Path(__file__).resolve().parent
RIC = QUI.parent / "ricerca"
BASE = 10_000.0
INI, FIN = pd.Timestamp("2025-01-02"), pd.Timestamp("2026-12-11")
MINIMO_GIORNI = 200
CHIUSO = "risultati/chiuso_2025_2026_giornaliero.csv"
# numero: (nome semplice, leva, serie 2025-2026, colonna). L'ordine è quello della tabella.
PAPER = {
    "20": ("Le feste di borsa", "no", "prova_020/risultati/chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),
    "35": ("Il rimbalzo del Nasdaq", "no", f"prova_035/{CHIUSO}", "netto"),
    "50": ("La paura a breve", "no", f"prova_050/{CHIUSO}", "netto"),
    "56": ("L'incertezza dai giornali", "no", f"prova_056/{CHIUSO}", "netto"),
    "60": ("Più borsa quando è calma", "fino a 1,5", "prova_060/risultati/chiuso_V1.csv", "netto"),
    "61": ("Borsa più tendenza", "fino a 2,5", "prova_061/risultati/chiuso_V1.csv", "insieme"),
    "88": ("Titoli di Stato a fine mese", "no", f"prova_088/{CHIUSO}", "netto"),
    "96": ("Fuori quando la borsa è agitata", "no", f"prova_096/{CHIUSO}", "netto"),
    "116": ("Gli acquisti nascosti", "fino a 1,25", "prova_116/risultati/chiuso_2025_2026_serie_completa.csv", "conto"),
    "153": ("SPY più titoli di Stato a fine mese", "2, tre giorni al mese", "prova_153/risultati/chiuso_2025_2026_V1.csv", "x"),
    "13": ("La notte fra azioni", "no", "prova_013/risultati/chiuso_2025_2026_serie.csv", "serie"),
    "176": ("La notte con il modello", "no", None, None),
}
VUOTI_A_ZERO = {"20", "34", "35", "50", "56"}            # fuori dal mercato la serie vale zero: si mettono gli interessi
NOTTE = {"13", "176"}
VIX = ("prova_034/risultati/serie_nette.csv.gz", f"prova_034/{CHIUSO}")
DEMO2 = {"20": "Le feste di borsa", "50": "La paura a breve", "88": "Titoli di Stato a fine mese", "96": "Fuori quando la borsa è agitata"}
# tolte dal proprietario il 31/12/2026: il confronto resta, ma non girano più
TOLTA_DAL_DEMO, NEL_PAPER = {"50", "88", "96"}, {"176"}


def leggi(f: str, colonna: str) -> pd.Series:
    return pd.read_csv(RIC / f, index_col=0, parse_dates=True)[colonna].astype(float).dropna().sort_index()


def sul_conto(k: str, x: pd.Series, c: pd.Series, chiuso: bool) -> pd.Series:
    c = c.reindex(x.index).fillna(0.0)
    if k in NOTTE:
        return x + c / 2
    if k in VUOTI_A_ZERO:
        return x.where(x != 0, c)
    return x + c if k == "88" and chiuso else x


def anni(x: pd.Series) -> pd.Series:
    g = (1 + x).groupby(x.index.strftime("%Y"))
    return (g.prod() - 1)[g.size() >= MINIMO_GIORNI]


def mesi_su_cento(x: pd.Series) -> int:
    g = (1 + x).groupby(x.index.strftime("%Y-%m"))
    return round(100 * float(((g.prod() - 1)[g.size() >= 10] > 0).mean()))


def leva_due(x: pd.Series, c: pd.Series) -> pd.Series:
    """I giorni a leva 2 da quelli a leva 1: fuori dal mercato (giorno uguale agli interessi) resta com'è."""
    dentro = (x - c.reindex(x.index).fillna(0.0)).abs() > 1e-9
    return x.where(~dentro, 2 * x - 0.0675 / 360 * 365 / 252)


def annuo(x: pd.Series) -> float:
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    v = (1 + x).cumprod()
    return float((v / v.cummax().clip(lower=1) - 1).min())


def serie() -> tuple[dict, pd.Series, pd.Series]:
    from stock.ricerca import chiuso_g1 as g1
    from stock.ricerca.prova_217 import dati as D
    p = D.carica()
    cal = p["cal"][p["cal"] >= "2016-01-01"]
    spy = pd.Series(p["spy"], index=p["cal"]).reindex(cal)
    s2 = pd.read_csv(RIC / "dati/p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change().loc[INI:FIN]
    c1, c2 = g1.contanti(cal), g1.contanti(s2.index)
    R = pd.DataFrame(p["R"], index=p["cal"], columns=p["nomi"])
    prima = {k: R[k][R.index >= max(p["cal"][j], pd.Timestamp("2016-01-01"))] for k, j in zip(p["nomi"], p["primo"])}
    colonne = pd.read_csv(RIC / VIX[0], index_col=0, nrows=1).columns
    prima["34"] = leggi(VIX[0], next(x for x in colonne if x.startswith("B premio") and "R=10" in x and "positivo" in x and "lungo_o_fuori" in x)).loc["2016-01-01":]
    dopo = {k: leggi(f, col).loc[INI:FIN] for k, (_, _, f, col) in PAPER.items() if f}
    dopo["34"] = leggi(VIX[1], "netto").loc[INI:FIN]
    prima["20"] = leggi(PAPER["20"][2], "netto").loc["2016-01-01":"2024-12-31"]
    # 13: nel 2025-2026 la commissione per azione è quella media del 2024
    senza, con = leggi("prova_013/risultati/serie_1.csv", "netto").loc["2024"], prima["13"].loc["2024"]
    dopo["13"] = dopo["13"] - float((senza - con).mean())
    fuori = {k: pd.concat([sul_conto(k, prima[k], c1, False), sul_conto(k, dopo[k], c2, True)]) for k in dopo}
    # 176: 2025-2026 dalla prova 194 (azioni intere, commissione e interessi su metà conto già dentro)
    z = pd.read_csv(RIC / "prova_194/risultati/serie.csv.gz", header=0, names=["periodo", "versione", "data", "rendimento"], dtype={"versione": str})
    z = z[(z["periodo"] == "chiuso") & (z["versione"] == "176")]
    y = pd.Series(z["rendimento"].to_numpy(float), index=pd.to_datetime(z["data"])).loc[INI:FIN]
    fuori["176"] = pd.concat([sul_conto("176", prima["176"], c1, False), y])
    return fuori, pd.concat([spy, s2]), pd.concat([c1, c2])


def feste_a_leva_due() -> pd.Series:
    """Le feste come girano sul secondo demo: la stessa serie della dashboard."""
    sys.path.insert(0, str(QUI.parents[1] / "dashboard" / "strumenti"))
    import azioni_dati as A
    x = A.secondo_demo(A.serie_passate(), A.contanti(), dal="2016-01-01", parti=("20-vigilia",))
    return pd.Series(list(x.values()), index=pd.to_datetime(list(x))).loc[:FIN]


def riga(posto: str, nome: str, leva: str, a: pd.Series, s: pd.Series, medio: float, spy_medio: float, giu: float, spy_giu: float, mesi: int, spy_mesi: int) -> dict:
    s = s.reindex(a.index)
    return {"posto": posto, "strategia": nome, "leva": leva, "anni": len(a), "in_guadagno": int((a >= 0).sum()), "in_perdita": " ".join(a.index[a < 0]) or "nessuno",
            "sopra_lo_spy": int((a > s).sum()), "annuo": medio, "spy_annuo": spy_medio, "discesa": giu, "spy_discesa": spy_giu, "mesi_su_cento": mesi, "spy_mesi_su_cento": spy_mesi, "da_10000": BASE,
            **{f"anno_{k}": round(float(v), 4) for k, v in a.items()}}


def tabella() -> pd.DataFrame:
    S, spy, interessi = serie()
    anni_spy, righe = anni(spy), []

    def una(posto, nome, leva, x):
        s = spy.reindex(x.index)
        assert s.notna().all(), nome
        righe.append(riga(posto, nome, leva, anni(x), anni(s).combine_first(anni_spy), annuo(x), annuo(s), discesa(x), discesa(s), mesi_su_cento(x), mesi_su_cento(s)))

    una("confronto", "SPY tenuto", "no", spy)
    una("demo 1", "La regola sul VIX", "no", S["34"])
    d = pd.read_csv(RIC / "prova_118/risultati/singole_leva2.csv")
    d = d[d["leva"] == 2]
    for k, nome in DEMO2.items():
        if k == "20":
            una("demo 2", nome, "2", feste_a_leva_due())
            continue
        r1, r2 = (d[(d["strategia"] == k) & (d["periodo"] == p)].iloc[0] for p in ("2016-2024", "2025-2026"))
        a = pd.Series({f"{y}": float(r1[f"anno_{y}"] if y < 2025 else r2[f"anno_{y}"]) for y in range(2016, 2027)})
        n1, n2 = r1["giorni"], r2["giorni"]
        medio, sm = (((1 + r1[q]) ** (n1 / 252) * (1 + r2[q]) ** (n2 / 252)) ** (252 / (n1 + n2)) - 1 for q in ("annuo", "spy_annuo"))
        righe.append(riga("tolta dal demo 2" if k in TOLTA_DAL_DEMO else "demo 2", nome, "2", a, anni_spy, medio, sm, min(r1["discesa"], r2["discesa"]), min(r1["spy_discesa"], r2["spy_discesa"]),
                          mesi_su_cento(leva_due(S[k], interessi)), mesi_su_cento(spy.reindex(S[k].index))))
    for k, (nome, leva, _, _) in PAPER.items():
        una("paper" if k in NEL_PAPER else "tolta dal paper", nome, leva, S[k])
    return pd.DataFrame(righe)


def main() -> None:
    serie()[0]["176"].rename("rendimento").rename_axis("data").to_csv(QUI / "passato_176.csv", float_format="%.8f")          # prima della tabella: la legge azioni_dati
    t = tabella()
    t.to_csv(QUI / "confronto_spy.csv", index=False, float_format="%.4f")
    p = lambda v: f"{v * 100:+.1f}%".replace(".", ",")          # noqa: E731
    L = ["# Paper e demo contro lo SPY, anno per anno (2016 - 11 dicembre 2026)", "", "Scritto da `stock/paper/confronto_spy.py` (come si conta: in testa al file). Ogni strategia parte da 10.000 $.", "",
         "| Dove | Strategia | Leva | Anni in guadagno | Anni in perdita | Anni sopra lo SPY | Mesi in guadagno su cento (SPY) | Guadagno l'anno (SPY) | Discesa peggiore (SPY) |", "|---|---|---|---|---|---|---|---|---|"]
    for r in t.itertuples():
        L.append(f"| {r.posto} | {r.strategia} | {r.leva} | {r.in_guadagno} su {r.anni} | {r.in_perdita.replace(' ', ', ')} | {'' if r.posto == 'confronto' else f'{r.sopra_lo_spy} su {r.anni}'} | "
                 f"{r.mesi_su_cento} ({r.spy_mesi_su_cento}) | {p(r.annuo)} ({p(r.spy_annuo)}) | {p(r.discesa)} ({p(r.spy_discesa)}) |")
    (QUI / "CONFRONTO_SPY.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
