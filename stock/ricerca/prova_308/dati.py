"""Prova 308: eventi, universo e prezzi. Costruisce le matrici sedute x serie (prezzi corretti e veri) e la lista degli eventi con seduta di segnale ed entrata."""
import gzip, io, json, contextlib
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import ELENCO, correggi
from stock.ricerca.prova_308.comune import D, RIC, FINE, NY

RITARDO = 5


def depositi(cik):
    return json.loads(gzip.decompress((D / "sec" / f"{cik}.json.gz").read_bytes()))["depositi"]


class Mercato:
    def __init__(self):
        p = pd.read_parquet(D / "tavola.parquet")
        cand = pd.read_csv(D / "candidati.csv", parse_dates=["g"])
        L = pd.read_parquet(RIC / "legame_tutte.parquet")
        s = pd.read_csv(RIC / "SPY.csv", parse_dates=["Date"]).set_index("Date")
        s = s[(s.index >= "2016-01-01") & (s.index <= FINE)]
        self.K = K = s.index
        self.N = N = len(K)
        self.spy = s["Adj Close"].pct_change().iloc[1:]
        iwm = pd.read_csv(RIC / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date").reindex(K)
        assert iwm.AdjClose.notna().all()
        self.iwm = iwm.AdjClose.to_numpy(float)
        p["uni"] = (p.c_r >= 5) & (p.med >= 1e6) & p.ordinaria
        usate = set(p.col[p.uni])
        p = p[p.col.isin(usate)]
        o = pd.read_parquet(RIC / "barre_tutte.parquet", columns=["col", "data", "o_a", "c_a", "dollari"])
        o = o[o.col.isin(usate) & o.data.isin(K) & (o.dollari > 0)]
        p = p.merge(o[["col", "data", "o_a", "c_a"]], on=["col", "data"], how="inner")
        self.cols = sorted(usate)
        M = len(self.cols)
        self.indice = {c: j for j, c in enumerate(self.cols)}
        j = p.col.map(self.indice).to_numpy()
        i = p.i.to_numpy()
        C, R, O, V = (np.full((N, M), np.nan) for _ in range(4))
        U = np.zeros((N, M), bool)
        C[i, j], R[i, j], O[i, j], V[i, j], U[i, j] = p.c_a, p.c_r, p.o_a, p.med, p.uni
        self.barra = np.isfinite(C)
        simbolo = dict(p[["col", "simbolo"]].drop_duplicates("col").itertuples(index=False))
        self.simbolo = [simbolo[c].split("~")[0] for c in self.cols]
        self.correzioni = self._correggi(C, O)
        self.C = pd.DataFrame(C).ffill().to_numpy()
        self.R = pd.DataFrame(R).ffill().to_numpy()
        self.med, self.uni = V, U
        self.ultima = N - 1 - np.argmax(self.barra[::-1], axis=0)
        t = pd.read_csv(RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
        facili = set(t.simbolo[t.facile_prestito.astype(str) == "True"])
        self.difficile = np.array([x not in facili for x in self.simbolo])
        # quinti di controvalore nell'universo di ogni seduta
        self.quinto = pd.DataFrame(np.where(U, V, np.nan)).rank(axis=1, pct=True).to_numpy()
        self.quinto = np.where(U, np.ceil(np.nan_to_num(self.quinto) * 5 - 1e-9), 0).astype(np.int8)
        self.cik_serie = L[["col", "cik", "da", "a"]]
        self.eventi = self._eventi(cand, L)

    def _correggi(self, C, O):
        """Frazionamenti non corretti (elenco vero di Alpaca) e scorpori (rettifiche.py)."""
        js = json.loads((RIC / "p285" / "splits_tutti.json").read_text())
        split = {}
        for tipo in ("forward_splits", "reverse_splits"):
            for x in js.get(tipo, []):
                split.setdefault(x["symbol"], {})[pd.Timestamp(x["ex_date"])] = x["old_rate"] / x["new_rate"]
        rett = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
        fatte = []
        for j, sim in enumerate(self.simbolo):
            righe = np.flatnonzero(np.isfinite(C[:, j]))
            for giorno, f in sorted(split.get(sim, {}).items()):
                if abs(np.log(f)) < 0.3 or giorno not in self.K:
                    continue
                d = self.K.get_loc(giorno)
                prima = righe[righe < d]
                if not len(prima) or not np.isfinite(C[d, j]):
                    continue
                salto = np.log(C[d, j] / C[prima[-1], j])
                if abs(salto - np.log(f)) < 0.35 and abs(salto - np.log(f)) < abs(salto):
                    C[prima, j] *= f; O[prima, j] *= f; fatte.append((sim, str(giorno.date()), "non corretto", round(float(f), 3)))
                elif abs(salto + np.log(f)) < 0.35 and abs(salto) > 0.5:
                    C[prima, j] /= f; O[prima, j] /= f; fatte.append((sim, str(giorno.date()), "al contrario", round(float(f), 3)))
            if sim in rett:
                c = pd.DataFrame({sim: C[:, j]}, index=self.K)
                o = pd.DataFrame({sim: O[:, j]}, index=self.K)
                with contextlib.redirect_stdout(io.StringIO()):
                    c2, o2 = correggi(c, o)
                if not np.allclose(c2[sim], c[sim], equal_nan=True):
                    fatte.append((sim, "", "scorporo", 0))
                    C[:, j], O[:, j] = c2[sim], o2[sim]
        return fatte

    def _eventi(self, cand, L):
        K, N = self.K, self.N
        ore = {}
        for cik in cand.cik.unique():
            for numero, modulo, data, accettato, voci in depositi(int(cik)):
                ore[numero] = accettato
        serie = {c: g for c, g in L.groupby("cik")}
        R, self.scarti = [], dict(senza_ora=0, fuori_universo=0, oltre_2024=0, senza_barra_entrata=0)
        for x in cand.itertuples():
            ora = ore.get(x.adsh)
            if ora:
                t = pd.Timestamp(ora).tz_convert(NY)
                giorno = t.normalize().tz_localize(None)
                s = K.searchsorted(giorno)
                if s < N and K[s] == giorno and t.hour >= 16:
                    s += 1
            else:
                self.scarti["senza_ora"] += 1
                s = K.searchsorted(x.g, side="right")
            if s >= N:
                self.scarti["oltre_2024"] += 1
                continue
            z = serie[x.cik]
            z = z[(z.da <= x.g + pd.Timedelta(10, "D")) & (z.a >= x.g)]
            J = [self.indice[c] for c in z.col if c in self.indice and self.uni[s, self.indice[c]]]
            if not J:
                self.scarti["fuori_universo"] += 1
                continue
            j = max(J, key=lambda k: self.med[s, k])
            e = s + RITARDO
            if e >= N:
                self.scarti["oltre_2024"] += 1
                continue
            if not self.barra[e, j]:
                self.scarti["senza_barra_entrata"] += 1
                continue
            R.append((int(x.cik), x.adsh, x.g, int(s), int(e), j))
        return pd.DataFrame(R, columns=["cik", "adsh", "deposito", "s", "e", "j"]).sort_values(["e", "cik"]).reset_index(drop=True)

    def motivo(self, cik, fine):
        """Perché la serie finisce: fallimento, acquisto, altro (dai moduli della società)."""
        giorno = self.K[fine]
        D_ = depositi(cik)
        vicino = lambda d, dopo: -365 <= (pd.Timestamp(d) - giorno).days <= dopo
        if any(m.startswith("8-K") and "1.03" in v and vicino(d, 90) for _, m, d, _, v in D_):
            return "fallimento"
        if any(vicino(d, 30) and (m.startswith(("DEFM14", "SC TO", "SC 14D9", "SC 13E3")) or (m.startswith("8-K") and ("5.01" in v or "2.01" in v and "3.01" in v))) for _, m, d, _, v in D_):
            return "acquisto"
        return "altro"
