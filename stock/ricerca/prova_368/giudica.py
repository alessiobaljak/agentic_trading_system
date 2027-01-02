"""Prova 368: la lettura scritta prima e l'esame intero. Legge i file del passo 5 e scrive esito.json."""
import json, math, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio

DATI = Path(__file__).resolve().parents[1] / "dati"
OUT = DATI / "p368"
warnings.filterwarnings("ignore")


def base(s, cont):
    eq = (1 + s).cumprod(); ex = s - cont
    mesi = s.groupby([s.index.year, s.index.month]).apply(lambda x: (1 + x).prod() - 1 if len(x) >= 10 else np.nan).dropna()
    return dict(annuo=float(eq.iloc[-1] ** (252 / len(s)) - 1), totale=float(eq.iloc[-1] - 1),
                discesa=float((eq / np.maximum(eq.cummax(), 1) - 1).min()), sharpe_252=float(ex.mean() / ex.std() * math.sqrt(252)),
                mesi_in_guadagno_su_100=float(100 * (mesi > 0).mean()), mesi=len(mesi),
                per_anno={int(a): float((1 + x).prod() - 1) for a, x in s.groupby(s.index.year)},
                per_anno_oltre_contanti_composto={int(a): float((1 + x).prod() - (1 + cont[x.index]).prod()) for a, x in s.groupby(s.index.year)})


def capati(r, n, sharpe_versioni):
    """t e probabilità con i giorni efficaci mai sopra i giorni veri."""
    m, iv = r["misure"], r["in_vigore"]
    ne = min(iv["giorni_efficaci"], n)
    out = dict(giorni=n, giorni_efficaci_esame=iv["giorni_efficaci"], t=float(m["sharpe"] * math.sqrt(ne / 252)),
               probabilita_senza_sconto=E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]),
               probabilita_con_sconto=r["esame"]["sconto"]["probabilita"])
    if "confronto_spy" in r:
        out["probabilita_di_battere_lo_spy"] = E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"],
                                                                  soglia_annua=r["confronto_spy"]["misure"]["sharpe"])
    return out


def main():
    s = pd.read_csv(QUI / "serie_giornaliere.csv", parse_dates=["data"]).set_index("data")
    cont, spy = s.contanti, s.SPY
    conti = json.loads((OUT / "conti.json").read_text())
    esito = dict(periodo=[str(s.index[0].date()), str(s.index[-1].date())], sedute=len(s))
    esito["misure"] = {k: base(s[k], cont) for k in ["A", "B", "C", "SPY"] + [c for c in s.columns if c.startswith(("A ", "C "))]}
    sh = [E.sharpe(s[v] - cont) for v in "ABC"]
    sh_d = [E.sharpe(s[v] - spy) for v in "ABC"]
    for v in "ABC":
        r = E.esame(s[v], confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(r)
        esito[f"esame_{v}"] = dict(giudizio=g, t_robusto=r["in_vigore"]["t_robusto"], t_65=r["controllo_65_ritardi"]["t_robusto"],
                                   probabilita_con_sconto=r["esame"]["sconto"]["probabilita"], probabilita_senza=r["in_vigore"]["probabilita"],
                                   probabilita_di_battere_lo_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"],
                                   sharpe=r["misure"]["sharpe"], sharpe_spy=r["confronto_spy"]["misure"]["sharpe"],
                                   capati=capati(r, len(s), sh), per_anno_esame=r["per_anno"], per_anno_composto_esame=r["per_anno_composto"])
        rd = E.esame(s[v] - spy, sharpe_versioni=sh_d, n_versioni=3)
        esito[f"differenza_{v}"] = dict(sharpe=rd["misure"]["sharpe"], probabilita_con_sconto=rd["esame"]["sconto"]["probabilita"],
                                        capati=capati(rd, len(s), sh_d))
    esito["criterio_1"] = {v: bool(esito["misure"][v]["annuo"] > esito["misure"]["SPY"]["annuo"]
                                   and esito["misure"][v]["discesa"] >= esito["misure"]["SPY"]["discesa"]) for v in "ABC"}
    if (QUI / "nulli.csv").exists():
        n = pd.read_csv(QUI / "nulli.csv")
        shA = esito["esame_A"]["sharpe"]
        for tipo, g in n.groupby("tipo"):
            esito[f"nulli_{tipo}"] = dict(giri=len(g), passano_criterio_1=int(g.batte_spy.sum()), sharpe_sotto_A=int((g.sharpe < shA).sum()),
                                          sharpe_mediano=float(g.sharpe.median()), sharpe_max=float(g.sharpe.max()),
                                          annuo_mediano=float(g.annuo.median()), annuo_max=float(g.annuo.max()), ricambio_mediano=float(g.ricambio.median()))
    x = s.A - cont; y = spy - cont
    esito["beta_A"] = float(np.cov(x, y)[0, 1] / y.var()); esito["correlazione_A_SPY"] = float(x.corr(y))
    esito["conti"] = conti
    pnl = np.load(OUT / "pnl_A.npy"); tot = pnl.sum(); ordinati = np.sort(pnl)[::-1]
    esito["primi_10_titoli"] = dict(guadagno_totale=float(tot), primi_10=float(ordinati[:10].sum()), ultimi_10=float(ordinati[-10:].sum()),
                                    titoli_toccati=int((pnl != 0).sum()))
    op = pd.read_csv(QUI / "operazioni_A.csv.gz", parse_dates=["apertura", "chiusura"])
    op["netto"] = op.guadagno - op.spese
    esito["operazioni_A"] = dict(posizioni=len(op), lunghe=int((op.lato > 0).sum()), corte=int((op.lato < 0).sum()),
                                 netto_lunghe=float(op.netto[op.lato > 0].sum()), netto_corte=float(op.netto[op.lato < 0].sum()),
                                 durata_media_giorni=float((op.chiusura - op.apertura).dt.days.mean()), quota_in_guadagno=float((op.netto > 0).mean()))
    esito["dieci_posizioni"] = dieci(op)
    (QUI / "esito.json").write_text(json.dumps(esito, indent=1, default=float))
    print("scritto esito.json")


def dieci(op):
    """10 posizioni a caso senza ritocchi, rifatte sui prezzi d'apertura del file delle barre."""
    rit = op.ritocchi if "ritocchi" in op else pd.Series(0, index=op.index)
    q = op[rit.fillna(0).eq(0) & op.chiusura.notna()]
    q = q.sample(10, random_state=368)
    p = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "dollari"])
    nomi = np.sort(p.col.unique())
    cols = np.load(OUT / "conto.npz")["cols"]
    out = []
    for x in q.itertuples():
        s = p[(p.col == nomi[cols[x.j]]) & (p.dollari > 0)].set_index("data")
        a, c = s.loc[x.apertura], s.loc[x.chiusura]
        atteso = x.valore_apertura * (c.o_a / a.o_a - 1) * x.lato
        out.append(dict(simbolo=x.simbolo, lato=int(x.lato), apertura=str(x.apertura.date()), chiusura=str(x.chiusura.date()),
                        guadagno=float(x.guadagno), rifatto=float(atteso), prezzo_apertura=float(x.prezzo_apertura), grezzo_file=float(a.c_r * a.o_a / a.c_a),
                        spese=float(x.spese), differenza=float(x.guadagno - atteso)))
    return out


if __name__ == "__main__":
    main()
