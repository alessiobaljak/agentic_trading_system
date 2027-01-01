"""Prezzi di Alpaca corretti nel verso sbagliato (trovati il 25/12/2026 dalla prova 25 bis). In alcuni scorpori Alpaca usa il rapporto di distribuzione come se fosse un frazionamento:
UTX/RTX il 3/4/2020 (mezza Otis per azione) segna -71% invece di circa zero. Le barre «all» di quei giorni inventano un crollo o un balzo.
trova() cerca questi giorni nei file già scaricati e li scrive in rettifiche_sbagliate.csv; correggi() li rende neutri: chi teneva il titolo ha ricevuto le azioni scorporate, quindi la notte vale zero
(o, senza prezzi d'apertura, il giorno vale come il mercato). È un'approssimazione: il valore vero delle azioni ricevute non c'è nei dati.
Dal 1/1/2027 le righe con la nota «un giorno solo» sono un altro errore: Alpaca sbaglia la data di un frazionamento di un giorno (SWI il 30/7/2021: −51% e il giorno dopo +96%); si riscala solo quel giorno.
Attenzione: trova() riscrive l'elenco da capo; dopo si rimettono le righe di serie_piccole.py e quelle del 1/1/2027 (i test lo controllano).
Uso: python3 -m stock.ricerca.rettifiche   |   from stock.ricerca.rettifiche import correggi"""
import glob, re
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

DATI = Path(__file__).parent / "dati"; ELENCO = Path(__file__).with_name("rettifiche_sbagliate.csv")
MOSSA, FATTORE = 0.2, 0.1                                                                       # logaritmi: mossa corretta oltre il 20%, correzione oltre il 10%
A_MANO = [("BHVN", "2022-10-04", "comprata in contanti a 148,50 $; dal giorno dopo il simbolo è di un'altra società"),
          ("OPLN", "2019-06-28", "KAR Auction Services: scorporo di IAA, non corretto (-60%)"), ("KAR", "2019-06-28", "lo stesso titolo con il simbolo di allora"),
          ("PPLI", "2020-07-01", "IAC: separazione di Match, non corretta con il simbolo di oggi (con IAC è corretta)"),
          ("UHAL", "2022-11-10", "nove azioni UHAL.B per ogni UHAL, non corrette"),
          ("IAC", "2020-07-01", "separazione di Match: in alcune serie non corretta (-67%), dove è corretta la notte diventa zero e cambia poco"),
          ("TNL", "2018-06-01", "Wyndham Worldwide: scorporo degli alberghi, non corretto (-55%)"),
          ("UA", "2016-04-08", "Under Armour: una azione di classe C per ogni azione, non corretta (-49%)"),
          ("NTGR", "2019-01-02", "Netgear: distribuite 1,98 azioni Arlo per ogni azione, non corrette (-36%)")]


def sospetti(c, r):
    """c, r: chiusure corrette e grezze dello stesso titolo (stesso indice). Giorni in cui la correzione crea la mossa invece di toglierla."""
    a, g = np.log(c / c.shift()), np.log(r / r.shift()); k = a - g; m = (a.abs() > MOSSA) & (k.abs() > FATTORE) & (a.abs() > g.abs() + .02) & ~((k > 0) & (k < g / 2))          # l'ultima: dividendo vero in un giorno di balzo vero
    return [(str(i)[:10], round(float(np.expm1(a[i])), 3), round(float(np.expm1(g[i])), 3), round(float(np.exp(k[i])), 3)) for i in c.index[m]]


def _file(f):
    try: a, r = (pd.read_csv(x, usecols=["ora", "Close"]).set_index("ora").Close for x in (f, f.replace("_all.csv", "_raw.csv")))
    except (FileNotFoundError, ValueError): return []
    j = pd.concat([a, r], axis=1, keys="ar", join="inner"); j = j[(j > 0).all(axis=1)]; return [(re.search(r"alpaca_(.+)_1Day", f).group(1), *x) for x in sospetti(j.a, j.r)]


def trova():
    F = glob.glob(str(DATI / "alpaca_*_1Day_2015-01-01_*_all.csv.gz"))
    with Pool(3) as p: R = [x for L in p.imap_unordered(_file, F, chunksize=50) for x in L]
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "c_a", "c_r"]).sort_values(["col", "data"])
    for _, x in d[(d.c_a > 0) & (d.c_r > 0)].groupby("col"): x = x.set_index("data"); R += [(x.simbolo.iloc[0], *y) for y in sospetti(x.c_a, x.c_r)]
    a, r = (pd.concat([pd.read_parquet(f, columns=["sim", "g", "c"]) for f in glob.glob(str(DATI / "p025bis" / "barre" / f"{k}_*.parquet"))]).drop_duplicates(["sim", "g"]).set_index(["sim", "g"]).c for k in ("all", "raw"))
    j = pd.concat([a, r], axis=1, keys="ar", join="inner").sort_index(); j = j[(j > 0).all(axis=1)]
    for s, x in j.groupby(level=0): x = x.droplevel(0); R += [(s, *y) for y in sospetti(x.a, x.r)]
    d = pd.DataFrame(R, columns=["simbolo", "giorno", "corretto", "grezzo", "fattore"]).drop_duplicates(["simbolo", "giorno"]).assign(nota="")
    d = pd.concat([d, pd.DataFrame(A_MANO, columns=["simbolo", "giorno", "nota"])]).drop_duplicates(["simbolo", "giorno"]).sort_values(["giorno", "simbolo"]); d.to_csv(ELENCO, index=False); return d


def correggi(C, O=None, mercato=None, altri=()):
    """C, O e altri: tavole giorni x titoli di prezzi corretti (tipo «all»); mercato: rendimenti giornalieri dello SPY, solo se manca O. Restituisce le stesse tavole, con i prezzi PRIMA di ogni giorno sbagliato riscalati."""
    if O is None and mercato is None: raise ValueError("serve O (notte zero) o mercato (giorno come lo SPY)")
    T = [x.copy() for x in ([C] if O is None else [C, O]) + list(altri)]; n = 0
    for s, g, k, nota in pd.read_csv(ELENCO, keep_default_na=False)[["simbolo", "giorno", "fattore", "nota"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if s not in C.columns or g not in C.index: continue
        if nota.startswith("un giorno solo"):
            for x in T: x.loc[g, s] /= float(k)
            n += 1; continue
        c = T[0][s]; prima = c[:g - pd.Timedelta(days=1)].dropna()
        if prima.empty or not c[g] > 0: continue
        f = (T[1].at[g, s] if O is not None and T[1].at[g, s] > 0 else c[g] / (1 + (0 if mercato is None else mercato.get(g, 0)))) / prima.iloc[-1]; n += 1
        for x in T: x.loc[x.index < g, s] *= f
    print("giorni con la correzione sbagliata resi neutri:", n); return T[0] if len(T) == 1 else T


if __name__ == "__main__":
    d = trova(); print(len(d), "giorni,", d.simbolo.nunique(), "titoli"); print(d.groupby(d.giorno.str[:4]).size().to_dict())
