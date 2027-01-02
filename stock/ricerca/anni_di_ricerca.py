"""I dati delle azioni per la **ricerca nei dati** (`REGOLE_COMUNI.md` sezione 4, «Trovare, non indovinare», 2 gennaio 2027), **fermati al 31 dicembre 2020**.

Chi cerca è libero di guardare tutto quello che passa di qui. Il 2021-2024 sono gli anni di giudizio: li calcola un altro ricercatore, una volta sola, con le ricette già congelate e salvate
(`stock/ricerca/dati_di_giudizio.py`, stesse funzioni, stesse colonne). Il 2025-2026 è chiuso come sempre.

    from stock.ricerca import anni_di_ricerca as ar
    b = ar.barre()                    # una riga per serie e giorno: col, simbolo, data, o_a, c_a (corretti), c_r (grezzo), dollari
    m = ar.minuti("2018-06-01")       # {simbolo: matrice 390 x 6} delle circa 100 azioni più scambiate del mese prima, con SPY, QQQ e IWM

Chi scrive la ricetta congelata prende il modulo dei dati come argomento (`def conto(dati, da, a)`): così lo stesso programma va da solo sugli anni di giudizio.
"""
from __future__ import annotations

import contextlib
import glob
import io
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
DATI = QUI / "dati"
FINE = "2020-12-31"
CHIUSO = pd.Timestamp("2025-01-01")
TITOLI_DI_PROVA = {"CBX": None, "IGZ": None, "ZBZX": None, "IBO": pd.Timestamp("2018-12-31")}      # stock/README.md: non sono società
SCAMBI_MINIMI, MESI_MINIMI = 0.5e6, 2                                                              # la soglia con cui è fatto barre_tutte.parquet, ricontata solo sul passato


class FuoriDagliAnni(LookupError):
    """Chiesto un dato dopo la fine degli anni ammessi."""


class Dati:
    """Le stesse letture per chi cerca (fine 2020) e per chi giudica (fine 2024). Nessuna riga, nome o serie nata dopo `fine` esce di qui."""

    def __init__(self, fine: str):
        self.fine = pd.Timestamp(fine)
        if self.fine >= CHIUSO:
            raise FuoriDagliAnni("il 2025-2026 è chiuso (stock/VAULT.md)")
        self._serie = lru_cache(maxsize=1)(self._fai_serie)

    # ---- controlli
    def _giorno(self, giorno) -> str:
        g = pd.Timestamp(giorno).normalize()
        if g > self.fine:
            raise FuoriDagliAnni(f"{g.date()} è dopo il {self.fine.date()}")
        return str(g.date())

    def _taglia(self, d: pd.DataFrame, colonna: str) -> pd.DataFrame:
        t = pd.to_datetime(d[colonna], errors="coerce")
        if getattr(t.dt, "tz", None) is not None:
            t = t.dt.tz_localize(None)
        return d[(t < self.fine + pd.Timedelta(days=1)).to_numpy()].reset_index(drop=True)

    # ---- prezzi giornalieri delle azioni
    def _fai_serie(self) -> pd.DataFrame:
        f = DATI / "anni_ricerca" / f"barre_{self.fine.year}.parquet"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            self._costruisci().to_parquet(f, index=False, compression="zstd")
        d = pd.read_parquet(f)
        assert d.data.max() <= self.fine
        return d

    def _costruisci(self) -> pd.DataFrame:
        from stock.ricerca.rettifiche import ELENCO, correggi
        d = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("data", "<=", self.fine)])
        for s, fino in TITOLI_DI_PROVA.items():
            d = d[~((d.simbolo == s) & (True if fino is None else d.data <= fino))]
        d = d[(d.dollari > 0) & (d.c_a > 0) & (d.c_r > 0)].sort_values(["col", "data"], ignore_index=True)
        # una serie entra solo se sul passato aveva già gli scambi per entrare: altrimenti chi è diventato grande dopo si vede da prima
        mese = d.groupby([d.col, d.data.dt.to_period("M")]).dollari.median()
        pieni = (mese >= SCAMBI_MINIMI).groupby(level=0).sum()
        d = d[d.col.isin(pieni.index[pieni >= MESI_MINIMI])].reset_index(drop=True)
        el = pd.read_csv(ELENCO, keep_default_na=False)
        el = el[pd.to_datetime(el.giorno) <= self.fine]
        for col, g in d[d.simbolo.isin(set(el.simbolo))].groupby("col"):
            i = pd.DatetimeIndex(g.data); s = g.simbolo.iloc[0]
            # correggi() legge anche le date dopo `fine`, ma le salta: in queste tavole quei giorni non ci sono
            with contextlib.redirect_stdout(io.StringIO()):
                c, o = correggi(pd.DataFrame({s: g.c_a.to_numpy()}, index=i), pd.DataFrame({s: g.o_a.to_numpy()}, index=i))
            d.loc[g.index, "c_a"], d.loc[g.index, "o_a"] = c[s].to_numpy(), o[s].to_numpy()
        # il livello dei prezzi corretti porta dentro frazionamenti e cedole di dopo: si riaggancia all'ultimo prezzo grezzo che si può vedere
        ultimo = d.groupby("col")[["c_a", "c_r"]].last()
        k = d.col.map(ultimo.c_r / ultimo.c_a).to_numpy()
        d["c_a"], d["o_a"] = d.c_a * k, d.o_a * k
        d["col"], d["simbolo"] = d.col.astype("category"), d.simbolo.astype("category")
        return d[["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"]]

    def barre(self, colonne=None) -> pd.DataFrame:
        """Tutte le serie, comprese le società uscite dalla borsa. `simbolo` è quello di oggi: serve a unire i file, non è un'informazione di quel giorno."""
        d = self._serie()
        return (d if colonne is None else d[list(colonne)]).copy()

    def alti_bassi(self) -> pd.DataFrame:
        """Circa i 4.000 titoli più scambiati: apertura, massimo, minimo e prezzo medio **divisi per la chiusura dello stesso giorno**, e volume del giorno in azioni di quel giorno."""
        d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["col", "data", "o_a", "h_a", "l_a", "vw_a", "c_a", "c_r", "dollari"], filters=[("data", "<=", self.fine)])
        d = d[(d.dollari > 0) & (d.c_a > 0) & (d.c_r > 0) & d.col.isin(set(self._serie().col.cat.categories))]
        r = pd.DataFrame({"col": d.col.astype("category"), "data": d.data})
        for a, b in (("o_a", "o_c"), ("h_a", "h_c"), ("l_a", "l_c"), ("vw_a", "vw_c")):
            r[b] = (d[a] / d.c_a).astype("float32")
        r["volume"] = (d.dollari / d.c_r).astype("float32")
        return r.reset_index(drop=True)

    def numero_scambi(self) -> pd.DataFrame:
        """Quante compravendite al giorno (`n`) per simbolo, circa 3.800 titoli."""
        L = [pd.read_parquet(f, columns=["simbolo", "data", "n"], filters=[("data", "<=", self.fine)]) for f in sorted(glob.glob(str(DATI / "p330" / "barre" / "*.parquet")))]
        return pd.concat([x for x in L if len(x)], ignore_index=True)

    def legame(self) -> pd.DataFrame:
        """Quale società (`cik`) c'è dietro una serie, e da quando a quando: per unire prezzi, bilanci e moduli."""
        d = self._taglia(pd.read_parquet(DATI / "legame_tutte.parquet", columns=["col", "simbolo", "cik", "da", "a", "tipo"]), "da")
        d["a"] = d.a.clip(upper=self.fine)
        return d[d.col.isin(set(self._serie().col.cat.categories))].reset_index(drop=True)

    # ---- dentro la giornata e aste
    def aste(self) -> pd.DataFrame:
        """Asta d'apertura (`ap`) e di chiusura (`ch`), prezzi grezzi, con le quantità: le 1.500 azioni più scambiate e lo SPY, dal 2016."""
        L = [pd.read_parquet(f, filters=[("g", "<=", self.fine)]) for f in sorted(glob.glob(str(DATI / "aste1500" / "*.parquet")))]
        return pd.concat([x for x in L if len(x)], ignore_index=True)

    def minuti(self, giorno) -> dict:
        """Barre da 1 minuto (09:30-15:59) di SPY, QQQ, IWM e delle circa 100 azioni più scambiate del mese prima: {simbolo: 390 x 6}, colonne apertura, massimo, minimo, chiusura, volume, prezzo medio; vuoto = nessuno scambio.
        Il livello dei prezzi è corretto anche per quello che è successo dopo: si usano solo i rapporti dentro il giorno, o si aggancia a `barre()` con la chiusura."""
        g, r = self._giorno(giorno), {}
        for p in ("p19", "p37"):
            f = DATI / f"{p}_min_{g}.npz"
            if f.exists():
                with np.load(f) as z:
                    r.update({str(s): z["barre"][i] for i, s in enumerate(z["simboli"])})
        return r

    def giorni_con_minuti(self) -> list[str]:
        L = sorted(f[-14:-4] for f in glob.glob(str(DATI / "p19_min_*.npz")))
        return [g for g in L if pd.Timestamp(g) <= self.fine]

    def fine_seduta(self, giorno) -> pd.DataFrame:
        """Minuti fra le 15:13 e le 15:29 e fra le 15:40 e le 15:44 (`min` = minuti dalla mezzanotte di New York) delle 1.500 azioni più scambiate, prezzi grezzi."""
        g = self._giorno(giorno)
        L = [pd.read_parquet(f) for c in ("quarti", "quarti_1500", "ore1545_1500") if (f := DATI / c / f"{g}.parquet").exists()]
        return pd.concat(L, ignore_index=True) if L else pd.DataFrame()

    # ---- fondi, indici, tassi
    def elenco_fondi(self) -> list[str]:
        return sorted({Path(f).stem.split("yahoo_")[1] for f in glob.glob(str(DATI / "*yahoo_*.csv")) if "chiuso" not in Path(f).name} | {"SPY", "QQQ"})

    def fondo(self, nome: str) -> pd.DataFrame:
        """Prezzi giornalieri Yahoo già in casa (SPY dal 1993, paesi e settori dagli anni novanta, VIX e VIX3M compresi): Open, High, Low, Close, AdjClose, Volume; la serie più lunga che c'è.
        AdjClose riparte dal prezzo vero dell'ultimo giorno visibile."""
        L = [f for f in glob.glob(str(DATI / f"*yahoo_{glob.escape(nome)}.csv")) if "chiuso" not in Path(f).name]
        if (DATI / f"{nome}.csv").exists():
            L.insert(0, str(DATI / f"{nome}.csv"))
        if not L:
            raise FileNotFoundError(f"{nome}: non c'è (vedi elenco_fondi())")
        T = [pd.read_csv(f).rename(columns={"Adj Close": "AdjClose"}) for f in L]
        T = [self._taglia(t, "Date").assign(Date=lambda x: pd.to_datetime(x.Date)).set_index("Date") for t in T if "Date" in t]
        if not any(len(t) for t in T):
            raise FuoriDagliAnni(f"{nome}: nessun prezzo fino al {self.fine.date()}")
        d = max((t for t in T if len(t)), key=len)
        if "AdjClose" in d:
            d["AdjClose"] = d.AdjClose * (d.Close.dropna().iloc[-1] / d.AdjClose.dropna().iloc[-1])
        return d

    def elenco_serie(self) -> list[str]:
        return sorted({Path(f).stem.split("_", 1)[1] for k in ("fred", "cboe", "cftc") for f in glob.glob(str(DATI / f"p*_{k}_*.csv"))})

    def serie(self, nome: str) -> pd.DataFrame:
        """Tassi e bilancio della Fed (`fred_DTB3`...), indici del Cboe (`cboe_SKEW`, `cboe_VVIX`, `cboe_equitypc`...), posizioni sui futures (`cftc_SP500`...). Attenzione all'ora in cui il numero esce davvero: le posizioni
        della CFTC sono del martedì e si pubblicano il venerdì dopo la chiusura."""
        L = [f for f in glob.glob(str(DATI / f"p*_{nome}.csv")) if "chiuso" not in Path(f).name]
        if not L:
            raise FileNotFoundError(f"{nome}: non c'è (vedi elenco_serie())")
        T = [pd.read_csv(f) for f in L]
        return max((self._taglia(t, t.columns[0]) for t in T), key=len)

    # ---- società: conti, moduli, dirigenti
    def conti(self, voci: bool = False) -> pd.DataFrame:
        """I numeri dei bilanci al giorno in cui la SEC li ha accettati (`accettato`): voci principali, o altre 43 con `voci=True`. Pesa: meglio un trimestre alla volta con `trimestre()`."""
        q = sorted(glob.glob(str(DATI / ("conti_voci" if voci else "conti") / "*.parquet")))
        return self._taglia(pd.concat([pd.read_parquet(f) for f in q if int(Path(f).stem[:4]) <= self.fine.year + 1], ignore_index=True), "accettato")

    def trimestre(self, nome: str, voci: bool = False) -> pd.DataFrame:
        """Un trimestre di deposito, per esempio `trimestre("2018q2")`."""
        return self._taglia(pd.read_parquet(DATI / ("conti_voci" if voci else "conti") / f"{nome}.parquet"), "accettato")

    def depositi(self) -> pd.DataFrame:
        """Tutti i depositi alla SEC delle società: tipo (`form`), voci degli 8-K (`items`), ora di accettazione in tempo universale (`utc`)."""
        return self._taglia(pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"]), "utc")

    def annunci(self) -> pd.DataFrame:
        """I comunicati dei conti (8-K, voce 2.02) con l'ora di New York (`ny`)."""
        return self._taglia(pd.read_parquet(DATI / "p334" / "annunci.parquet"), "utc")

    def dirigenti(self) -> pd.DataFrame:
        """Le operazioni dei dirigenti (moduli 3, 4, 5): giorno del deposito, giorno dell'operazione, codice, prezzo. Si conoscono dal giorno del deposito."""
        L = [pd.read_parquet(f) for f in sorted(glob.glob(str(DATI / "p196" / "ins" / "*.parquet"))) if int(Path(f).stem[:4]) <= self.fine.year]
        return self._taglia(pd.concat(L, ignore_index=True), "deposito")

    def azioni_in_circolazione(self) -> pd.DataFrame:
        """Numero di azioni scritto sul frontespizio dei bilanci, usabile dal giorno `depositato`."""
        return self._taglia(pd.read_parquet(DATI / "azioni_frontespizio.parquet"), "depositato")


_D = Dati(FINE)
barre, alti_bassi, numero_scambi, legame, aste = _D.barre, _D.alti_bassi, _D.numero_scambi, _D.legame, _D.aste
minuti, giorni_con_minuti, fine_seduta = _D.minuti, _D.giorni_con_minuti, _D.fine_seduta
elenco_fondi, fondo, elenco_serie, serie = _D.elenco_fondi, _D.fondo, _D.elenco_serie, _D.serie
conti, trimestre, depositi, annunci, dirigenti, azioni_in_circolazione = _D.conti, _D.trimestre, _D.depositi, _D.annunci, _D.dirigenti, _D.azioni_in_circolazione
